"""What is painted where on the Kuebelwagen (tools/build_kuebel.py): four paints, canvas, seats, slats, crosses and stars, plates, dials, tyres, dust, snow, wear.

Places are in metres in the game's axes (x right, y up, z ahead), in the car or about a moving part's own frame. Colours are 0 to 255. The game has no light of its own
for gloss or dirt, so all of it is in the texture.
"""
import numpy as np

import kuebel_source as shape
from insignia import africa_corps, artillery, panzer_3, panzer_15, panzer_regiment
from jeep_paint import Look, askew, mix, writing
from opel_paint import cross, softened
from surf import ss
from tiger_paint import shining

GREY = Look(paint=(68, 71, 74), camo=(), under=(96, 74, 58), light=(108, 113, 117), dark=(37, 36, 34), canvas=(150, 144, 124), patch=None, inside=(78, 80, 80),
            dust=(128.0, 113, 87), dusty=0.75, white=0.0, number='WH-317406', cross=('door', 'rear'), emblem='panzer 3', wood=(104, 86, 62), lens=(190, 187, 166), text=(196, 196, 188))
SAND = Look(paint=(164, 139, 96), camo=((118, 78, 50), (98, 95, 60)), under=(78, 77, 74), light=(196, 173, 130), dark=(94, 76, 50), canvas=(168, 154, 124), patch=None,
            inside=(150, 128, 90), dust=(166.0, 143, 104), dusty=1.0, white=0.0, number='WH-582913', cross=(), emblem='palm', wood=(122, 101, 72), lens=(188, 183, 156), text=(46, 42, 36))
WINTER = Look(**{**GREY.__dict__, 'white': 1.0, 'number': 'WH-604127', 'canvas': (146, 141, 122), 'dust': (104.0, 96, 82), 'dusty': 0.45})
RUSSIAN = Look(**{**GREY.__dict__, 'number': 'A 3-58-21', 'cross': ('star',), 'emblem': None, 'dusty': 0.95})
LOOKS = {'e': GREY, 'd': SAND, 'w': WINTER, 'r': RUSSIAN}

BASE = {'Rubber': (43, 41, 39), 'Steel': (64, 64, 63), 'Chassis': (44, 42, 39), 'Chrome': (136, 134, 128), 'Black': (34, 33, 32), 'Seat': (58, 52, 45), 'Red': (112, 20, 15),
        'Plate': (204, 201, 188), 'Leather': (86, 58, 37), 'Dial': (20, 20, 21), 'Window': (48, 52, 55)}
WHEELS = ('WHEEL', 'DRUM', 'SPARE')
SEATS = ('vec252', 'vec04', 'vec325', 'Mesh02', 'Box16', 'Box17', 'nadrz01', 'Rectangle04', 'SWHEEL')
SIDE, LID = shape.beads()


def star(u, v, r):
    """How far inside a five-pointed star of radius r a point is (negative outside)."""
    t = (np.arctan2(u, v) + np.pi / 5) % (2 * np.pi / 5) - np.pi / 5
    e = np.hypot(u, v)
    a, b = e * np.abs(np.sin(t)), e * np.cos(t)
    q = 0.382 * r                                        # the inner corners' radius
    p1, p2 = np.array((0.0, r)), q * np.array((np.sin(np.pi / 5), np.cos(np.pi / 5)))
    way = p2 - p1
    return ((a - p1[0]) * way[1] - (b - p1[1]) * way[0]) / np.hypot(*way)


def painted(p, n, ids, names, ao, d, noise, letters, look, keep=None):
    noise = askew(noise)
    part = np.array([x[0] for x in names])[ids].astype(str)
    kind = np.array([x[1] for x in names])[ids]
    level = np.array([x[2] for x in names])[ids]
    frame = np.char.partition(part, '__')[:, 0]
    piece = np.char.partition(part, '__')[:, 2]
    fixed = ~np.isin(frame, WHEELS + ('SWHEEL',))
    x, y, z = p.T
    mm = d * 1e3
    big, mid, fine, grit = noise(p, 3.4, 0), noise(p, 20, 1), noise(p, 110, 2), noise(p, 520, 3)
    run = noise(p * (1, 0.08, 1), 60, 4)                       # what rain leaves on standing sheets
    c = np.zeros((len(p), 3))
    relief, worn_, metal, white_, snow = (np.zeros(len(p)) for _ in range(5))      # for the maps only: metres; primer and rust, bare steel, whitewash, snow, 0 to 1
    for k, v in dict(BASE, Paint=look.paint, Inside=look.inside, Wood=look.wood, Canvas=look.canvas, Lens=look.lens).items():
        c[kind == k] = v
    up = np.clip(n[:, 1], 0, 1)
    P = kind == 'Paint'
    W = kind == 'Wood'
    room = np.isin(kind, ('Inside', 'Seat', 'Dial')) | np.isin(frame, SEATS) | np.isin(piece, ('slats', 'battens', 'mats', 'column', 'pedals', 'fuses', 'switches', 'knobs'))
    cloth = kind == 'Canvas'
    inner = np.isin(piece, ('canvas',)) & ((n[:, 0] * x + n[:, 1] * (y - 1.15) + n[:, 2] * (z - np.clip(z, -1.0, 0.45))) < 0) | (piece == 'back') & cloth & (n[:, 2] > 0) | (
        np.char.endswith(frame, 'W') & (n[:, 0] * x < 0))

    # ---- the paint and its camouflage
    tint = P | (kind == 'Inside')
    c[tint] = (c * (0.90 + 0.12 * big + 0.10 * mid)[:, None])[tint]
    shift = np.where(frame == 'WHEEL', 3.0, 0.0)[:, None]
    for i, tone in enumerate(look.camo):
        f = noise(p * (0.9, 0.75, 1.1) + shift + 13.1 * i, 2.3, 40 + i) + 0.12 * (noise(p, 9, 44 + i) - 0.5) + 0.05 * (fine - 0.5)
        k = ss(0.545, 0.605, f) * np.where(np.isin(frame, WHEELS), 0.35, 1.0)
        c = np.where(P[:, None], mix(c, np.array(tone, float) * (0.92 + 0.16 * mid)[:, None], 0.86 * k), c)
    # ---- the pressed ribs, painted where they are not modelled any more
    far = np.flatnonzero(P & (level > 1) & (np.abs(n[:, 0]) > 0.8) & np.isin(piece, ('panel', 'cowlL', 'cowlR', 'quarterL', 'quarterR', 'sillL', 'sillR')))
    if len(far):
        q, zz = y[far, None] * 1e3 - SIDE[:, 0], z[far, None] * 1e3
        on = (zz > SIDE[:, 1]) & (zz < SIDE[:, 2])
        light, dark = (ss(9, 2, np.abs(q - 6)) * on).max(1), (ss(12, 3, np.abs(q + 15)) * on).max(1)
        c[far] = mix(mix(c[far], look.light, 0.45 * light), np.array(look.dark, float) * 0.8, 0.55 * dark)
    far = np.flatnonzero((part == 'Mesh01__lid') & (level > 1))
    if len(far):
        v = (p[far] * 1e3 - shape.rear(0, 0)) @ shape.DOWN
        q = x[far, None] * 1e3 - LID[:, 0]
        on = (v[:, None] > LID[:, 1]) & (v[:, None] < LID[:, 2])
        c[far] = mix(mix(c[far], look.light, 0.40 * (ss(9, 2, np.abs(q - 5)) * on).max(1)), np.array(look.dark, float) * 0.8, 0.50 * (ss(12, 3, np.abs(q + 15)) * on).max(1))

    # ---- wood: the slats on the floor and the shovel's handle
    if W.any():
        lie = np.where((piece == 'shaft')[:, None], p * (1, 1, 0.08), p * (1, 1, 0.08))
        grain = noise(lie + 3, 240, 8)
        c[W] = (c * (0.80 + 0.34 * grain)[:, None])[W]
        worn = ss(0.62, 0.42, 0.55 * mid + 0.45 * noise(lie, 40, 9)) * up
        c[W] = mix(c, np.array((132.0, 114, 88)) * (0.62 + 0.55 * grain)[:, None], 0.65 * worn)[W]
        k = piece == 'mats'                                     # far off the gaps between the slats are paint
        c[k & (np.abs((np.abs(x) - 0.094) % 0.056 - 0.028) > 0.0195)] = (24, 22, 19)
        relief += W * 0.0005 * grain

    # ---- canvas: weave, seams, folds between the bows, stains below; its inside is dim
    if cloth.any():
        q = c * (0.86 + 0.08 * grit + 0.10 * mid + 0.12 * big)[:, None]
        fold = noise(np.stack((x * 0.5, y * 0.25, z), 1), 11, 54)
        q = q * (0.86 + 0.28 * fold)[:, None]
        q = mix(q, np.array(look.canvas) * 0.50, 0.24 * ss(0.50, 0.85, noise(p * (1, 0.16, 1), 26, 55)) * (np.abs(n[:, 1]) < 0.6))
        q = mix(q, np.array(look.canvas) * 0.45, 0.45 * ss(1.22, 0.98, y) * ss(0.25, 0.75, 0.5 * mid + 0.5 * big))
        top = np.isin(piece, ('canvas', 'back'))
        seam = np.min([np.abs(z - b / 1e3) for b in shape.BOWS], 0)
        stitch = 0.62 + 0.38 * np.cos((np.abs(x) + y) * 2 * np.pi / 0.026)
        q = mix(q, np.array(look.canvas) * 0.36, top * (z > -0.90) * (0.50 * ss(0.0050, 0.0010, np.abs(seam - 0.017)) * np.where(level > 0, 0.8, stitch) + 0.10 * (seam < 0.017)))
        low = np.where(z > -0.73, np.interp(z * 1e3, (-726, -556, -540, 400, 600), (984, 1396, 1400, 1398, 1376)), 984) / 1e3
        q = mix(q, np.array(look.canvas) * 0.38, 0.55 * top * ss(0.0085, 0.0010, np.abs(y - low - 0.026)) * np.where(level > 0, 0.8, 0.62 + 0.38 * np.cos((x + z) * 2 * np.pi / 0.026)))
        bundle = piece == 'bundle'                              # the folds of the lowered top run round the car's rear
        a, b = np.maximum(np.abs(x) - 0.47, 0), np.maximum(-(z + 1.42), 0)
        off = np.where(z > -1.42, np.abs(x) - 0.47, np.where(np.abs(x) < 0.47, b, np.hypot(a, b)))
        along = np.where(np.abs(x) < 0.47, np.abs(x), 0.47 + 0.09 * np.arctan2(a, np.maximum(b, 1e-6)) + np.maximum(z + 1.42, 0)) * np.sign(x)
        lie = np.stack((along * 0.10, y, off), 1)
        q = mix(q, np.array(look.canvas) * 0.36, bundle * 0.50 * ss(0.050, 0.010, np.abs(noise(lie, 26, 57) - 0.5)))
        q = mix(q, np.minimum(np.array(look.canvas) * 1.15, 235), bundle * 0.25 * ss(0.58, 0.72, noise(lie, 26, 57)))
        q[inner] = (q * np.array((0.62, 0.59, 0.52)))[inner]
        if keep is not None:
            relief += cloth * (0.0100 * fold + 0.0028 * noise(p * (1, 0.6, 1), 34, 58) + 0.0008 * (fine - 0.5))
        relief -= cloth * top * (0.0020 * (z > -0.90) * ss(0.0060, 0.0010, np.abs(seam - 0.017)) + 0.0020 * ss(0.0085, 0.0010, np.abs(y - low - 0.026)))
        relief += cloth * bundle * (0.0100 * noise(lie, 26, 57) - 0.0025 * ss(0.050, 0.010, np.abs(noise(lie, 26, 57) - 0.5)))
        c[cloth] = q[cloth]

    # ---- whitewash: thin, brushed on, washed off again by boots, hands and rain
    out = P & ~room
    if look.white:
        there = ss(0.70, 0.50, 0.45 * noise(p, 2.6, 62) + 0.3 * mid + 0.25 * fine + 0.10 * ss(14, 0, mm) + 0.16 * (run - 0.5) * (up < 0.5))
        there *= np.where(np.isin(frame, WHEELS), 0.7, 0.93)
        c = np.where(out[:, None], mix(c, np.array((190.0, 191, 185)) * (0.88 + 0.12 * mid + 0.10 * fine)[:, None], 0.88 * there), c)
        white_ = out * there
    sky = up ** 1.6 * (0.75 + 0.5 * big)
    c[out] = mix(c, look.light, 0.20 * sky)[out]
    steep = ss(0.60, 0.30, np.abs(n[:, 1])) * fixed
    c[out] = mix(c, look.dark, 0.34 * ss(0.56, 0.86, run) * steep)[out]
    c[out] = mix(c, look.light, 0.16 * ss(0.60, 0.85, noise(p * (1, 0.10, 1), 44, 5)) * steep)[out]

    # ---- crosses, palms, stars
    fade = 0.92 - 0.55 * ss(0.56, 0.76, 0.6 * mid + 0.4 * fine)
    white, black = np.array((206, 202, 190.0)), np.array((28, 28, 29.0))
    door = np.flatnonzero(np.isin(part, ('DOOR00__panel', 'DOOR01__panel', 'DOOR00__ribs', 'DOOR01__ribs')) & (n[:, 0] * x > 0.25))
    lid = np.flatnonzero(np.isin(part, ('Mesh01__lid', 'Mesh01__ribs')) & (n[:, 2] < -0.3))
    ahead = np.where(x[door] > 0, 1, -1) * (z[door] - 0.43)       # as the one who looks at the door sees it
    v = (p[lid] * 1e3 - shape.rear(0, 0)) @ shape.DOWN / 1e3
    for name, s, u, w, r in (('door', door, ahead, y[door] - 0.665, 0.115), ('rear', lid, x[lid] - 0.285, 0.275 - v, 0.082)):
        if name in look.cross:
            q = cross(u, w, r)
            c[s] = mix(mix(c[s], white, fade[s] * (q == 1)), black, fade[s] * (q == 2))
        if 'star' in look.cross:
            e, q = np.hypot(u, w), star(u, w, r * 1.0)
            c[s] = mix(c[s], (62, 70, 48), 0.75 * fade[s] * (e < r * 1.22))
            c[s] = mix(c[s], white, fade[s] * ss(-0.0095, -0.0075, q))
            c[s] = mix(c[s], (150, 26, 20), np.maximum(fade[s], 0.75) * ss(-0.0010, 0.0010, q))
    # unit signs, where surviving cars have them: the desert one as the car from Bardia in the Australian War Memorial, the others as one of 1944 with the 3rd Panzer Division's.
    # The wings' front slopes as the one who stands before the car sees them: u to the right, w up along the curve
    front = np.flatnonzero(np.isin(part, ('predniblatnik04__wing', 'predniblatnik05__wing')) & (n[:, 2] > 0.1) & (z > 1.45))
    u, w = 0.735 * np.sign(x[front]) - x[front], 0.46 * (np.arctan2(y[front] - 0.35, z[front] - 1.337) - np.arctan2(0.26, 0.363))
    right = x[front] > 0
    yellow, red = (184, 155, 64), (140, 34, 26)
    if look.emblem == 'palm':
        white = (216, 212, 200)
        c[door] = mix(c[door], white, fade[door] * africa_corps(ahead, y[door] - 0.690, 0.300))
        c[lid] = mix(c[lid], white, fade[lid] * africa_corps(x[lid] + 0.165, 0.268 - v, 0.235))
        four = softened(letters('4'), 0.046, 0.0014)
        wide = 0.046 * four.shape[1] / four.shape[0]
        for s, a, b_, on in ((lid, x[lid] - 0.385, 0.290 - v, 1.0), (front, u, w + 0.030, ~right)):
            c[s] = mix(c[s], white, on * fade[s] * np.maximum(artillery(a, b_, 0.125), writing(four, a - 0.026, b_ + 0.070, wide, 0.046)))
        for s, a, b_, on in ((lid, x[lid] + 0.272, 0.425 - v, 1.0), (front, u, w - 0.088, ~right)):
            c[s] = mix(c[s], red, on * fade[s] * panzer_15(a, b_, 0.088))
    if look.emblem == 'panzer 3':
        c[front] = mix(c[front], yellow, fade[front] * np.where(right, panzer_3(u, w, 0.130), panzer_regiment(u, w, 0.135)))
        c[lid] = mix(c[lid], yellow, fade[lid] * panzer_3(x[lid] + 0.175, 0.275 - v, 0.130))
    s = np.flatnonzero(np.isin(part, ('DOOR02__panel', 'DOOR03__panel')) & (n[:, 0] * x > 0.25) & (level < 2))
    if len(s) and look is not RUSSIAN:                         # the tyres' pressure over the wheel, as the regulations wanted it
        im = softened(letters('2,0 atu'), 0.030, 0.0018)
        wide = 0.030 * im.shape[1] / im.shape[0]
        ink = writing(im, np.where(x[s] > 0, z[s] + 0.70, -0.70 - z[s] + wide), y[s] - 0.432, wide, 0.030)
        c[s] = mix(c[s], look.text, 0.9 * ink * np.maximum(fade[s], 0.75))

    # ---- number plates
    k = np.flatnonzero(part == 'telo__plate')
    if len(k):
        im = softened(letters(look.number), 0.056, 0.0014)
        ww = min(0.056 * im.shape[1] / im.shape[0], 0.37)
        ink = writing(im, -x[k] + ww / 2, y[k] - 0.643 + 0.028, ww, 0.056)
        c[k] = mix(c[k] * (0.84 + 0.16 * mid[k])[:, None], (24, 24, 24), 0.93 * ink)
        rim = np.minimum(0.205 - np.abs(x[k]), 0.039 - np.abs(y[k] - 0.643)) * 1e3
        c[k] = mix(c[k], (24, 24, 24), 0.9 * ss(5.6, 4.8, rim) * ss(1.8, 2.6, rim))
    k = np.flatnonzero(part == 'telo__rearplate')
    if len(k):
        v = (p[k] * 1e3 - shape.rear(0, 0)) @ shape.DOWN / 1e3
        first, second = look.number.replace('-', ' ', 1).split(' ', 1)
        for words, mid_v in ((first, 0.2985), (second, 0.3605)):
            im = softened(letters(words), 0.050, 0.0014)
            ww = min(0.050 * im.shape[1] / im.shape[0], 0.19)
            ink = writing(im, x[k] + 0.436 + ww / 2, mid_v - v + 0.025, ww, 0.050)
            c[k] = mix(c[k], (24, 24, 24), 0.93 * ink)
        rim = np.minimum(0.110 - np.abs(x[k] + 0.436), 0.067 - np.abs(v - 0.329)) * 1e3
        c[k] = mix(c[k], (24, 24, 24), 0.9 * ss(5.6, 4.8, rim) * ss(1.8, 2.6, rim))

    # ---- wear: edges rubbed light, chips to the paint below, rust
    use = P | (kind == 'Inside')
    rub = ss(5.0, 0.7, mm) * ss(0.28, 0.7, 0.6 * mid + 0.4 * fine)
    c[use] = mix(c, look.light, 0.42 * rub)[use]
    chip = ss(0.61, 0.69, 0.40 * mid + 0.35 * fine + 0.25 * grit + 0.13 * ss(4, 0.4, mm)) * ss(5, 1, mm) * (0.15 + 0.85 * ss(0.42, 0.62, big))
    c[use] = mix(c, look.under, 0.60 * chip)[use]
    spot = ss(0.73, 0.79, 0.5 * mid + 0.35 * fine + 0.15 * grit) * (0.35 + 0.65 * up)
    c[use] = mix(c, look.under, 0.40 * spot)[use]
    relief -= use * (0.0005 * np.clip(chip + spot, 0, 1) + 0.0006 * ss(3.5, 0.3, mm))
    relief += P * fixed * 0.0010 * (noise(p, 7, 81) - 0.5)               # sheet is never quite flat
    worn_ += use * np.clip(chip + spot, 0, 1)
    rust = ss(0.66, 0.78, 0.5 * mid + 0.5 * fine) * (ss(5, 0.5, mm) * ss(0.45, 0.65, big) + 0.35 * ss(0.62, 0.30, y) * fixed)
    c[use] = mix(c, (92, 58, 37), 0.40 * rust)[use]
    for k_, to, much in (('Steel', (116, 114, 110), 0.50), ('Black', (92, 89, 84), 0.40), ('Seat', (112, 101, 86), 0.45), ('Chassis', (84, 62, 45), 0.35), ('Leather', (128, 94, 64), 0.40)):
        k = kind == k_
        c[k] = (c * (0.86 + 0.16 * mid + 0.10 * fine)[:, None])[k]
        c[k] = mix(c, to, much * ss(3.6, 0.4, mm) * ss(0.25, 0.6, mid))[k]
        metal += k * (k_ == 'Steel') * 0.6 * ss(3.6, 0.4, mm) * ss(0.25, 0.6, mid)
    k = kind == 'Chrome'
    c[k] = mix(c, (92, 66, 46), 0.45 * ss(0.58, 0.72, 0.5 * mid + 0.5 * fine))[k]
    metal += k * 0.9 * ss(0.72, 0.58, 0.5 * mid + 0.5 * fine)
    k = kind == 'Chassis'
    c[k] = mix(c, (92, 64, 45), 0.40 * ss(0.45, 0.72, 0.6 * mid + 0.4 * fine))[k]
    relief += k * 0.0010 * (fine - 0.5)
    k = (piece == 'blade') | (piece == 'grip') & (frame == 'telo')
    c[k] = mix(c, (150, 147, 140), 0.55 * ss(0.40, 0.66, 0.5 * mid + 0.5 * run))[k]
    metal += k * 0.7 * ss(0.40, 0.66, 0.5 * mid + 0.5 * run)

    # ---- inside: paint worn by hands and boots; the seats' leather with its piping
    k = kind == 'Inside'
    if k.any():
        q = mix(c, np.array(look.dark, float) * 0.9, 0.42 * ss(0.50, 0.78, 0.6 * mid + 0.4 * big) * ss(0.95, 0.30, y))
        rib = np.isin(piece, ('floor',)) & (np.abs(n[:, 1]) > 0.8) & ((x * 1e3 % 60) < 5)
        q[rib] *= 0.72
        relief -= k * rib * 0.0012
        c[k] = q[k]
    k = kind == 'Seat'
    if k.any():
        crack = np.abs(noise(p, 66, 15) - 0.5)
        c[k] = mix(c, (32, 28, 24), 0.42 * ss(0.030, 0.008, crack))[k]
        c[k] = mix(c, (98, 86, 70), 0.36 * ss(0.45, 0.70, big))[k]
        mid_x = np.where(frame == 'vec252', -0.284, np.where(frame == 'vec04', 0.284, np.sign(x) * 0.2845))
        half = np.where(frame == 'vec325', 0.2815, np.where(piece == 'back', 0.172, 0.186))
        rim = np.abs(half - np.abs(x - mid_x) - 0.024)
        c[k] = mix(c, (26, 23, 20), 0.55 * ss(0.0045, 0.0012, rim))[k]
        relief += k * (0.0020 * noise(p, 14, 16) - 0.0006 * ss(0.030, 0.008, crack) - 0.0025 * ss(0.0090, 0.0012, rim))
    # ---- the speedometer, as the driver sees it
    s = np.flatnonzero((part == 'telo__cluster') & (n[:, 2] < -0.6))
    if len(s):
        q = np.full((len(s), 3), 19.0)
        X, Y, r = -0.170, 0.876, 0.046
        u, v = x[s] - X, (y[s] - Y) / 0.959
        u = u                                                   # (he looks ahead: the car's right is his right)
        e, t = np.hypot(u, v), np.degrees(np.arctan2(u, v))
        q[e > r * 0.89] = (124, 122, 114)
        for step, inside, wide_, tone in ((26.0, 0.58, 0.026, (210, 206, 188)), (13.0, 0.70, 0.015, (178, 174, 158))):
            near = np.abs((t + 130 + step / 2) % step - step / 2) * np.radians(1) * e
            q[(np.abs(t) < 131 + 2) & (e < r * 0.84) & (e > r * inside) & (near < r * wide_)] = tone
        w = np.radians(-130)
        q[(np.abs(u * np.cos(w) - v * np.sin(w)) < r * 0.03) & (u * np.sin(w) + v * np.cos(w) > -r * 0.15) & (e < r * 0.74)] = (206, 120, 66)
        q[(np.abs(u) < r * 0.30) & (np.abs(v + r * 0.40) < r * 0.10)] = (150, 146, 134)
        q[e < r * 0.09] = (84, 82, 76)
        c[s] = mix(q, (150, 154, 152), 0.13 * ss(0.0, r, v + u))

    # ---- wheels: grooves and blocks of the tread, the holes and bolts of the far discs
    r, t = np.hypot(y, z), np.arctan2(y, z)
    wheel = np.isin(frame, WHEELS)
    k = (kind == 'Rubber') & wheel
    if k.any():
        for ring in (0.240, 0.262, 0.338):
            c[k] = mix(c, (22, 21, 20), 0.6 * ss(0.0028, 0.0009, np.abs(r - ring)))[k]
            relief -= k * 0.0013 * ss(0.0050, 0.0010, np.abs(r - ring))
        relief += k * 0.0008 * (fine - 0.5)
        side = k & (r < 0.352)
        c[side] = mix(c, look.dust, 0.20 * ss(0.32, 0.7, 0.5 * mid + 0.5 * big))[side]
        tread = k & (r >= 0.352) & (piece != 'lugs')
        across = np.abs(x)
        w = (t / (2 * np.pi) * 76) % 1
        zig = (np.abs(w - 0.5) - 0.25) * 0.018
        groove = (np.abs(across - 0.024 + zig) < 0.0036) | (np.abs(across + zig * 0.6) < 0.0030)
        w = (t / (2 * np.pi) * 38 + np.where(x < 0, 0.5, 0)) % 1
        groove |= (across > 0.041) & (np.abs(w - 0.5) > 0.27)
        c[tread] = np.where(groove[:, None], c * 0.42, mix(c, (92, 85, 75), 0.50 * ss(0.3, 0.65, 0.5 * mid + 0.5 * fine)))[tread]
        relief -= tread * groove * 0.0035
        k = piece == 'lugs'
        c[k] = mix(c, (92, 85, 75), 0.50 * ss(0.3, 0.65, 0.5 * mid + 0.5 * fine))[k]
    k = P & wheel
    if k.any():
        far = k & (level > 1) & (piece == 'disc')
        c[far & (r < 0.075 - 0.017 * np.cos(5 * t))] = (15, 14, 13)
        c[far & (r < 0.040)] = np.array(look.light) * 0.8
        far = k & (level > 0) & (piece == 'disc')
        turn = np.abs((np.degrees(t) + 36) % 72 - 36) * np.radians(1) * r
        c[far & (np.hypot(turn, r - 0.102) < 0.015)] = np.array(look.light) * 0.75
    # ---- lamps, mirror, the canvas's windows
    k = kind == 'Lens'
    relief += k * np.isin(frame, ('Cylinder57', 'Cylinder61')) * 0.0005 * np.sin((np.abs(x) - 0.712) * 470)
    if k.any():
        lamp = np.isin(frame, ('Cylinder57', 'Cylinder61'))
        u, v = np.abs(x) - 0.712, y - 0.806
        q = np.array(look.lens, float) * (0.82 + 0.13 * np.sin(u * 470))[:, None]
        q = mix(q, (232, 232, 220), 0.7 * ss(0.5, 0.05, np.hypot(u + 0.020, v - 0.026) / 0.084))
        q = mix(q, (62, 60, 52), 0.75 * ss(0.62, 1.0, np.hypot(u, v) / 0.084))
        glass = np.stack((112 + 420 * (y - 1.15), 120 + 440 * (y - 1.15), 128 + 460 * (y - 1.15)), 1)
        c[k] = np.where(lamp[:, None], q, np.where((frame == 'Box02')[:, None], glass, c * 0.9))[k]
    k = kind == 'Window'
    c[k] = (np.array((48, 52, 55.0)) + 34 * ss(1.24, 1.35, y)[:, None] + 26 * ss(0.03, 0.0, np.abs((np.abs(x) - 0.105) * 0.7 + (y - 1.29)))[:, None])[k]
    k = kind == 'Red'
    c[k] = mix(c * (0.8 + 0.3 * np.sin(x * 900))[:, None], (205, 92, 76), 0.35 * ss(0.62, 0.8, mid))[k]

    # ---- snow or dust: thrown up by the wheels, lying on what is flat
    dust = np.array(look.dust, float)
    low = np.where(fixed, ss(0.85, 0.28, y), 0.45)
    sticks = np.where(room, 0.45, 1.0) * np.where(np.isin(kind, ('Plate', 'Lens', 'Red', 'Dial')), 0.4, 1.0) * np.where(cloth, 0.40, 1.0)
    amount = (0.05 + 0.46 * low * ss(0.10, 0.75, 0.5 * big + 0.5 * mid) + 0.17 * up * ss(0.30, 0.75, mid)) * sticks * look.dusty
    amount += 0.20 * np.where(fixed & ~room & ~cloth, ss(0.62, 0.0, np.abs(z - 1.30)) + ss(0.62, 0, np.abs(z + 1.30)), 0) * ss(0.85, 0.35, y) * ss(0.2, 0.7, mid)
    splash = ss(0.60, 0.74, 0.5 * noise(p, 50, 11) + 0.5 * fine) * low * sticks
    dusty = np.clip(amount + 0.25 * splash, 0, 0.85) * (0.5 + 0.5 * np.clip(ao, 0, 1))
    c = mix(c, dust * (0.86 + 0.25 * fine[:, None]), dusty)
    relief += np.where(wheel, 0.0004, 0.0009) * splash * fine
    if look.white:
        lies = ss(0.55, 0.85, n[:, 1]) * ss(0.42, 0.64, 0.5 * noise(p, 5, 71) + 0.3 * mid + 0.2 * np.clip(ao, 0, 1)) * (fixed | (frame == 'SPARE')) * ~room * ~inner
        lies = np.maximum(lies, 0.75 * np.isin(piece, ('canvas', 'back')) * ~inner * ss(0.56, 0.72, 0.22 * big + 0.28 * noise(p * (1, 0.35, 1), 9, 72) + 0.38 * mid + 0.28 * up))
        c = mix(c, np.array((212.0, 216, 220)) * (0.90 + 0.12 * fine)[:, None], 0.88 * lies)
        snow = lies
        relief += 0.0040 * lies * (0.5 + 0.5 * mid)
        thrown = wheel & (frame != 'DRUM') | fixed & (y < 0.55) & ~room
        c = mix(c, (186, 190, 194), 0.34 * thrown * ss(0.46, 0.66, 0.35 * noise(p, 9, 73) + 0.35 * mid + 0.3 * fine))
    under = fixed & (n[:, 1] < -0.5) & ~room & (y < 0.80)
    c = mix(c, (50, 45, 38), 0.45 * under)

    # ---- grime in the corners, light from above
    c = mix(c, np.array(look.dark, float) * 0.45, 0.48 * ss(0.55, 0.10, ao))
    open_ = np.where(room, np.clip(ao * 1.15 + 0.14, 0, 1), np.where(cloth, np.clip(0.35 + 0.75 * ao, 0, 1), ao))
    c *= ((0.34 + 0.66 * open_ ** 1.05) * (0.95 + 0.13 * n[:, 1]))[:, None]
    gloss = np.clip(n @ np.array((-0.3, 0.85, 0.42)), 0, 1) ** 9 * ao
    c += (gloss * np.where(P & ~room, 9, 2))[:, None] * np.array((0.97, 0.99, 1.0))
    if keep is not None:
        shown = kind.copy()                                    # the kinds that `shining` knows
        for k_, like in (('Inside', 'Paint'), ('Plate', 'Paint'), ('Red', 'Lens'), ('Window', 'Lens'), ('Dial', 'Lens'), ('Black', 'Dark'), ('Chassis', 'Muffler'), ('Chrome', 'Steel'), ('Seat', 'Wood'), ('Leather', 'Wood')):
            shown[kind == k_] = like
        zero = np.zeros(len(p))
        shining(keep, p, shown, ao, noise, mid, fine, relief, zero, rub=rub, worn=worn_, metal=metal, soot=zero, there=white_, slot=zero, wet=zero, dusty=np.maximum(dusty, 0.7 * snow), under=under,
                skin=np.where(wheel, 0.30, 0.45))
    return c


def burnt(p, n, ids, names, ao, d, noise, letters, look):
    """The same after the fire: soot, bare rust, ash on top."""
    c = painted(p, n, ids, names, ao, d, noise, letters, look)
    noise = askew(noise)
    kind = np.array([x[1] for x in names])[ids]
    big, mid, fine = noise(p, 4.4, 20), noise(p, 18, 21), noise(p, 95, 22)
    soft = 0.5 * big + 0.3 * mid + 0.2 * fine
    c = c * 0.42
    rust = np.stack((92 + 30 * fine, 52 + 18 * fine, 30 + 8 * fine), 1) * (0.35 + 0.65 * ao)[:, None]
    metal = ~np.isin(kind, ('Canvas', 'Rubber', 'Seat', 'Wood', 'Leather'))
    c = mix(c, rust * 0.80, np.where(metal, 0.72 * ss(0.42, 0.64, soft), 0.10))
    k = kind == 'Wood'
    c[k] = mix(c * 0.6, (12, 11, 10), 0.8 * ss(0.35, 0.6, soft))[k]
    c = mix(c, (15, 14, 13), 0.75 * ss(0.50, 0.68, 0.6 * noise(p, 6, 23) + 0.4 * mid))
    c = mix(c, (96, 92, 86), 0.34 * np.clip(n[:, 1], 0, 1) * ss(0.52, 0.75, 0.5 * mid + 0.5 * fine) * ao)
    return c
