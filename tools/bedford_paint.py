"""What is painted where on the Bedford OYD (tools/build_bedford.py): khaki paint, tilt, boards, numbers and signs, dials, tyres, dust, wear.

Places are in metres in the game's axes (x right, y up, z ahead), in the lorry or about a moving part's own frame. Colours are 0 to 255. The picture has all its light
and dirt in it and is complete without the other two maps. `keep` gets what those are made of, for every texel: relief in metres (joints, rivets, grain, weave, strands,
what is pressed into the sheet), the highlight's colour and its gloss.
"""
import numpy as np

import bedford_source as shape
from jeep_paint import askew, mix, writing
from opel_paint import softened
from surf import near as nearest, ss

PAINT, UNDER, LIGHT, DARK = (93, 86, 62), (92, 62, 42), (136, 128, 98), (45, 40, 30)
CANVAS, INSIDE, WOOD, DUST = (158, 148, 112), (110, 103, 76), (92, 85, 63), np.array((138.0, 121, 92))
BASE = {'Paint': PAINT, 'Canvas': CANVAS, 'Inside': INSIDE, 'Wood': WOOD, 'Rubber': (43, 41, 39), 'Steel': (64, 63, 60), 'Chassis': (47, 45, 40), 'Rust': (88, 58, 40),
        'Chrome': (132, 131, 126), 'Black': (32, 31, 31), 'Seat': (108, 112, 86), 'Red': (116, 22, 16), 'Plate': (196, 150, 34), 'Rope': (150, 132, 96), 'Dial': (20, 20, 21),
        'Lens': (188, 184, 160), 'Floor': (74, 70, 55)}
WHEELS = ('WHEEL', 'DRUM')
CAB = ('Mesh02', 'Mesh0222', 'Mesh04', 'Object01', 'pedals02', 'SWHEEL')
NUMBER = 'L5113847'
BED = ('Box02', 'Box03', 'Loft03', 'Rectangle04', 'Box09')


def shield(u, v, r):
    """A formation's sign: 0 nothing, 1 the red edge, 2 the blue field, 3 the white tower on it."""
    def inside(k):
        a = np.abs(u) / k
        return (v < k) & (a < 0.82) & (v > -k * (1.15 - 0.95 * a ** 2.2))
    tower = (np.abs(u) < 0.26 * r) & (np.abs(v + 0.05 * r) < 0.42 * r) | (np.abs(np.abs(u) - 0.27 * r) < 0.09 * r) & (np.abs(v - 0.43 * r) < 0.12 * r) \
        | (np.abs(u) < 0.08 * r) & (np.abs(v - 0.43 * r) < 0.12 * r)
    tower &= ~((np.abs(u) < 0.09 * r) & (v < -0.12 * r))
    return inside(r).astype(int) + inside(0.80 * r) + (inside(0.8 * r) & tower)


def painted(p, n, ids, names, ao, d, noise, letters, keep=None):
    noise = askew(noise)
    part = np.array([x[0] for x in names])[ids].astype(str)
    kind = np.array([x[1] for x in names])[ids]
    level = np.array([x[2] for x in names])[ids]
    frame = np.char.partition(part, '__')[:, 0]
    piece = np.char.partition(part, '__')[:, 2]
    fixed = ~np.isin(frame, WHEELS + ('SWHEEL',))
    x, y, z = p.T
    ao = np.where(part == 'Rectangle06__mesh', np.maximum(ao, 0.80), ao)
    mm = d * 1e3
    big, mid, fine, grit = noise(p, 3, 0), noise(p, 18, 1), noise(p, 100, 2), noise(p, 500, 3)
    run = noise(p * (1, 0.08, 1), 55, 4)                       # what rain leaves on standing sheets
    c = np.zeros((len(p), 3))
    for k, v in BASE.items():
        c[kind == k] = v
    ny = np.where((kind == 'Canvas') & (n[:, 1] > -0.05), ss(2.50, 2.92, y), n[:, 1])       # the tilt's normals change from facet to facet: there by the height
    up = np.clip(ny, 0, 1)
    side = np.abs(n[:, 0]) > 0.75
    P, W, cloth, room = kind == 'Paint', kind == 'Wood', kind == 'Canvas', np.isin(frame, CAB) | (piece == 'card') | (piece == 'inside')
    irons = (kind == 'Steel') & np.isin(frame, BED + ('Box08', 'Box10', 'Box15', 'ChamferBox01', 'ChamferBox04', 'Rectangle06', 'Mesh01')) & ~np.isin(piece, ('eyes', 'fronteyes', 'chain'))
    out = P | W | irons                                        # all of it was sprayed over
    c[irons] = np.array(PAINT) * 0.93
    relief = np.zeros(len(p))
    slot = np.zeros(len(p))                                    # how much of a texel is a dark gap: no highlight there

    def groove(on, dist, wide, deep, much=0.85, tone=0.35):
        """A joint in the sheet, `dist` metres away: dark, and a groove in the relief."""
        k = on * ss(wide, wide * 0.45, dist) * np.where(level > 0, 0.8, 1.0)
        c[:] = mix(c, np.array(DARK) * tone, much * k)
        relief[:] -= deep * k
        slot[:] = np.maximum(slot, k)

    def rivets(on, dist, r=0.0062):
        """Heads of rivets whose middles are `dist` away: a light top, a dark ring."""
        on = on & (level < 2)
        c[:] = mix(c, LIGHT, 0.30 * on * ss(r, r * 0.6, dist))
        c[:] = mix(c, DARK, 0.55 * on * ss(r * 1.6, r * 1.15, dist) * (dist > r))
        relief[:] += 0.0022 * on * np.sqrt(np.clip(1 - (dist / r) ** 2, 0, 1))

    # ---- the paint, uneven; boards with their grain, bare where things are loaded
    c[out] = (c * (0.88 + 0.14 * big + 0.12 * mid)[:, None])[out]
    f = noise(p * (0.9, 0.7, 1.1) + 5, 2.1, 40)
    c = np.where((P & ~room)[:, None], mix(c, (80, 77, 50), 0.45 * ss(0.48, 0.62, f)), c)      # fresher green in places
    if W.any():
        far = np.isin(piece, ('sides', 'front', 'boards')) & (level > 0)
        lie = np.where((np.abs(n[:, 2]) > 0.6)[:, None], p * (0.10, 1, 1), p * (1, 1, 0.10))
        grain = noise(lie + 3, 220, 8)
        c[W] = (c * (0.80 + 0.34 * grain)[:, None])[W]
        bare = np.array((132.0, 113, 88)) * (0.60 + 0.58 * grain)[:, None]
        trodden = np.where(np.isin(piece, ('floor',)), 0.80, 0.0) + 0.25 * (np.isin(piece, ('sides', 'front', 'boards')) & (np.abs(x) < 1.044) & (z > -2.982)) + 0.6 * np.char.startswith(piece, 'step')
        worn = ss(0.62, 0.42, 0.55 * mid + 0.45 * noise(lie, 40, 9)) * np.clip(trodden + 0.10 + 0.8 * ss(5, 0.5, mm), 0, 1)
        c[W] = mix(c, bare, 0.85 * worn)[W]
        relief += W * (0.0007 * (grain - 0.5) + 0.0004 * (noise(lie + 7, 70, 10) - 0.5))
        floor = part == 'Box02__floor'
        gap = np.where(floor, 0.0745 - np.abs((x + 1.043) % 0.149 - 0.0745), 9.0)
        high = (shape.TOP - shape.FLOOR - 4) / 5e3
        gap = np.where(far, high / 2 - np.abs((y - (shape.FLOOR + 4) / 1e3) % high - high / 2), gap)
        groove(W, gap, np.where(far, 0.0060, 0.0030), 0.003, 0.88, 0.45)
        c = mix(c, (20, 18, 15), 0.9 * (piece == 'joints'))
        nail = floor & (np.hypot(np.abs((z + 0.02) % 0.60 - 0.30), np.abs(np.abs((x + 1.043) % 0.149 - 0.0745) - 0.045)) < 0.0045)
        c[nail] = (48, 40, 33)
        relief -= 0.0006 * nail
    # ---- the tilt: weave, seams, folds between the hoops, stains below; its inside is dim
    if cloth.any():
        inner = cloth & ((n[:, 0] * x + n[:, 1] * (y - 1.9)) < 0) & (piece != 'roll') & (np.abs(n[:, 2]) < 0.8) | (piece == 'front') & cloth & (n[:, 2] < 0)
        tone = np.array(CANVAS, float)
        q = c * (0.86 + 0.08 * grit + 0.10 * mid + 0.12 * big)[:, None]
        fold = noise(np.stack((x * 0.5, y * 0.22, z), 1), 9, 54)
        q = q * (0.85 + 0.30 * fold)[:, None]
        q = mix(q, (112, 100, 62), 0.55 * ss(0.42, 0.66, noise(p * (1, 0.6, 1), 2.2, 56)))                         # bleached and darker cloth, as the game's
        top = ss(2.50, 2.92, y)                                # by the height: the cloth's normals change from facet to facet
        stain = ss(0.50, 0.80, noise(p * (1, 0.16, 1), 24, 55))
        q = mix(q, tone * 0.45, 0.32 * stain * (1 - top))
        q = mix(q, (62, 52, 32), (0.46 - 0.24 * top) * ss(0.52 - 0.08 * top, 0.72 + 0.12 * top, 0.55 * noise(p * (1, 0.45, 1), 3.0, 57) + 0.45 * noise(p * (1, 0.25, 1), 11, 58)))
        q = mix(q, tone * 0.36, 0.62 * ss(2.05, 1.64, y) * ss(0.25, 0.75, 0.5 * mid + 0.5 * big))
        for at in (shape.BED[1] / 1e3 - 0.04, float(shape.POSTS[2]) / 1e3, shape.BED[0] / 1e3 + 0.04):               # rubbed pale over the hoops
            q = mix(q, np.minimum(tone * 1.12, 235), 0.22 * ss(0.050, 0.010, np.abs(z - at)) * ss(2.6, 2.85, y) * ss(0.3, 0.6, mid))
        seam = np.abs((z + 2.95) % 0.838 - 0.419)
        on = (piece == 'canvas')
        q = mix(q, tone * 0.32, on * (0.60 * ss(0.0045, 0.0015, np.abs(seam - 0.02)) + 0.16 * (seam < 0.02)))
        across = np.where(on, z, x)
        wave = noise(np.stack((x * 0.55, y * 0.16, z * 1.0), 1), 13, 59) + 0.45 * noise(np.stack((x * 0.8, y * 0.30, z), 1), 31, 60)
        weave = 0.5 + 0.25 * (np.sin(across * 2 * np.pi / 0.0052) + np.sin(y * 2 * np.pi / 0.0052))
        r_ = 0.0040 * wave + 0.00035 * weave * (level == 0) + 0.0012 * on * ss(0.024, 0.018, seam) - 0.0012 * on * ss(0.0045, 0.0010, np.abs(seam - 0.018))
        # the hem: its seam, the eyelets (painted far off, near they are parts), and the creases that the rope draws into the cloth
        low = np.where(on, np.where(level > 0, shape.HEM + 9, shape.hem(z * 1e3)), shape.HEM) / 1e3
        hem = (on | (piece == 'front')) & (y < low + 0.30)
        q = mix(q, tone * 0.38, 0.62 * hem * ss(0.0095, 0.0010, np.abs(y - low - shape.STITCH / 1e3)) * np.where(level > 0, 0.8, 0.62 + 0.38 * np.cos(across * 2 * np.pi / 0.032)))
        gap = np.where(on, *[np.min([np.abs(q_ - v / 1e3) for v in k], 0) for q_, k in ((z, shape.EYES), (x, shape.FRONT_EYES))])
        r, turn = np.hypot(gap, y - low - shape.EYE / 1e3), np.arctan2(gap, y - low - shape.EYE / 1e3)
        star = 0.5 + 0.5 * np.cos(9 * turn + 2.5 * (mid - 0.5))
        reach = np.exp(-r / 0.10) * (turn < 2.0) * hem
        q = mix(q, tone * 0.32, hem * (0.45 * star ** 2 * reach * (r > 0.017) + 0.40 * ss(0.030, 0.018, r)))
        q = mix(q, np.minimum(tone * 1.12, 235), 0.18 * (1 - star) ** 2 * reach)
        r_ += 0.0045 * (0.5 - star) * reach - 0.0010 * hem * ss(0.008, 0.001, np.abs(y - low - shape.STITCH / 1e3))
        hole = hem & (r < 0.010)
        q[hole] = 20
        ring = hem & (level > 0) & (r < 0.018) & ~hole
        q[ring] = (112, 98, 66)
        q[inner] = (q * np.array((0.60, 0.57, 0.50)))[inner]
        c[cloth] = q[cloth]
        relief += np.where(cloth, np.where(inner, -r_, r_), 0)

    # ---- cab and bonnet: joints, slots, what is pressed into the sheet
    bonnet, skin = part == 'Mesh01__bonnet', part == 'Mesh01__skin'
    waist = np.interp(z * 1e3, shape._B[:, 0], shape._B[:, 2]) / 1e3
    s = np.flatnonzero(bonnet | skin)
    if len(s):
        # the joint runs along a cross-section, which is bowed ahead in the middle; the slots
        G = np.array([shape.section(shape.JOINT + e) for e in (0, 8)]) / 1e3
        G = np.concatenate((G, G * (-1, 1, 1)), 1)
        A, B = G[0][:-1], G[0][1:]
        dist = np.full(len(p), 9.0)
        dist[s] = nearest(np.stack((x[s], y[s], z[s]), 1), A, B, 0.03)[0]
        groove(bonnet | skin, dist, 0.0040, 0.003)
        dark = np.zeros(len(p))
        for za, zb, h_ in shape.SLOTS:
            t = np.clip(z, za / 1e3 + 0.008, zb / 1e3 - 0.008)
            r = np.hypot(z - t, y - (h_ / 1e3 - 0.002 + (za / 1e3 - z) * 0.17))
            dark = np.maximum(dark, bonnet * side * ss(0.0110, 0.0080, r))
        c = mix(c, np.array(DARK) * 0.22, np.where(level == 0, 0.92, 0.80) * dark)
        relief -= 0.004 * dark
        slot = np.maximum(slot, dark)
        # the ventilator's flap in the cowl, between door and bonnet
        r = np.maximum(np.abs(z - 1.886) - 0.022, np.abs(y - 1.230) - 0.095)
        groove(skin & side, np.abs(r), 0.0075, 0.002, 0.70)       # (wide: a texel has 4 mm here, and the layout stands askew)
        # sheet over the wheel is bolted to the wing; the fold along the bonnet's edge
        relief += bonnet * 0.0025 * ss(0.020, 0.004, np.abs(y - waist - 0.02)) * side
        rivets(bonnet & (np.abs(n[:, 0]) < 0.4), np.hypot(np.abs(x) - 0.018, (z % 0.145) - 0.0725), 0.0045)
    wall = part == 'Mesh01__rearwall'
    if wall.any():
        rivets(wall & (n[:, 2] < 0), np.hypot((x % 0.12) - 0.06, y - 1.40))
        groove(wall, np.abs(y - 1.43), 0.0026, 0.0015)
    k = np.char.endswith(part, '__panel')
    if k.any():
        groove(k & side, np.abs(y - 1.445) + 0 * z, 0.0022, 0.0012, 0.45)
    # boxes, tanks, flaps
    k = np.isin(part, ('Box08__door', 'Box10__lid', 'Box15__lid'))
    if k.any():
        relief += k * 0.0035 * ss(0.0, 0.012, np.where(frame == 'Box08', 0.090 - np.maximum(np.abs(z - 0.655) - 0.04, np.abs(y - 1.11) - 0.10), 0.05 - np.maximum(np.abs(z + 2.415) - 0.07, np.abs(y - 0.91) - 0.07)))
    k = np.char.endswith(part, '__tank')
    groove(k, np.abs(np.abs(z + 0.06) - 0.425), 0.0030, 0.002, 0.6)
    relief += k * 0.0022 * (np.cos((z + 0.06) * 2 * np.pi / 0.19) > 0.80) * (np.abs(z + 0.06) < 0.40)
    rivets(np.isin(frame, ('Rectangle04',)) & (piece == 'sill') & (n[:, 2] < 0), np.hypot((x % 0.21) - 0.105, np.abs(y - 1.03) - 0.065), 0.0075)
    rivets(np.char.startswith(piece, 'rail') & (frame == 'Box05') & side, np.hypot((z % 0.30) - 0.15, np.abs(y - 0.70) - 0.045), 0.0085)
    if (level > 0).any():                                      # what is a part near by and paint far off
        k = (level > 0) & (part == 'Box02__posts') & side
        rivets(k, np.abs((y - 1.15) % 0.1386 - 0.0693), 0.009)
        k = (level > 0) & (part == 'Rectangle06__plate') & (n[:, 2] > 0.6)
        q = np.min([np.hypot(x - u / 1e3, y - v / 1e3) for u, v in shape.FRONT_BOLTS], 0)
        c = mix(c, LIGHT, 0.45 * k * ss(0.013, 0.007, q))

    # ---- light and rain on the paint
    sky = up ** 1.6 * (0.75 + 0.5 * big)
    o = out & ~room
    c[o] = mix(c, LIGHT, 0.20 * sky)[o]
    steep = np.where(cloth, ss(2.92, 2.50, y), ss(0.60, 0.30, np.abs(n[:, 1]))) * fixed
    c[o] = mix(c, DARK, 0.36 * ss(0.56, 0.86, run) * steep)[o]
    c[o] = mix(c, LIGHT, 0.14 * ss(0.60, 0.85, noise(p * (1, 0.10, 1), 40, 5)) * steep)[o]

    # ---- the War Department's number, signs, the bridge plate
    fade = 0.92 - 0.55 * ss(0.55, 0.75, 0.6 * mid + 0.4 * fine)
    white = np.array((206, 202, 188.0))
    im = softened(letters(NUMBER), 0.088, 0.0022)
    s = np.flatnonzero(np.isin(part, ('DOOR00__panel', 'DOOR01__panel')) & side & (n[:, 0] * x > 0))
    if len(s):
        wide = 0.088 * im.shape[1] / im.shape[0]
        u = np.where(x[s] > 0, z[s] - 1.395, 1.395 - z[s])      # seen from the right side the lorry's front is on the right
        c[s] = mix(c[s], white, fade[s] * writing(im, u + wide / 2, y[s] - 1.185, wide, 0.088))
    s = np.flatnonzero((part == 'Rectangle04__sill') & (n[:, 2] < -0.6))
    if len(s):
        wide = 0.078 * im.shape[1] / im.shape[0]
        c[s] = mix(c[s], white, fade[s] * writing(im, x[s] + 0.42 + wide / 2, y[s] - 0.985, wide, 0.078))
        u, v = x[s] - 0.42, y[s] - 1.018                        # the Army Service Corps: red over green, the unit's number
        square = np.maximum(np.abs(u), np.abs(v)) < 0.072
        c[s] = mix(c[s], np.where((v > u)[:, None], (128, 34, 26), (44, 78, 48)), 0.9 * fade[s] * square)
        q = softened(letters('72'), 0.075, 0.002)
        w_ = 0.075 * q.shape[1] / q.shape[0]
        c[s] = mix(c[s], white, fade[s] * square * writing(q, u + w_ / 2, v + 0.0375, w_, 0.075))
    s = np.flatnonzero((part == 'Rectangle06__plate') & (n[:, 2] > 0.6))
    if len(s):
        q = shield(-(x[s] + 0.600), y[s] - 0.905, 0.098)
        for i, tone in ((1, (134, 34, 28)), (2, (72, 94, 128)), (3, (200, 196, 182))):
            c[s] = mix(c[s], tone, fade[s] * (q == i))
    k = part == 'Box07__bridge'
    if k.any():
        X, Y = shape.DISC[0] / 1e3, shape.DISC[1] / 1e3
        q = c * (0.80 + 0.25 * mid)[:, None]
        five = softened(letters('5'), 0.125, 0.0018)
        w_ = 0.125 * five.shape[1] / five.shape[0]
        ink = writing(five, -(x - X) + w_ / 2, y - Y + 0.0625, w_, 0.125) * (n[:, 2] > 0.5)
        ink = np.maximum(ink, ss(0.0985, 0.1010, np.hypot(x - X, y - Y)) * 0.0)
        q = mix(q, (30, 28, 25), 0.93 * ink)
        q = mix(q, (92, 58, 36), 0.6 * ss(0.60, 0.72, 0.5 * mid + 0.5 * fine))
        c[k] = q[k]

    # ---- wear: edges rubbed light, chips to the primer and to steel, rust that runs
    use = (P | irons) & ~room
    rub = ss(6.0, 0.8, mm) * ss(0.28, 0.7, 0.6 * mid + 0.4 * fine)
    c[use] = mix(c, LIGHT, 0.40 * rub)[use]
    chip = ss(0.60, 0.68, 0.40 * mid + 0.35 * fine + 0.25 * grit + 0.13 * ss(4, 0.4, mm)) * ss(6, 1, mm) * (0.15 + 0.85 * ss(0.42, 0.62, big))
    c[use] = mix(c, UNDER, 0.66 * chip)[use]
    spot = ss(0.70, 0.77, 0.5 * mid + 0.35 * fine + 0.15 * grit) * (0.35 + 0.65 * up)
    c[use] = mix(c, UNDER, 0.55 * spot)[use]
    rust = ss(0.62, 0.76, 0.5 * mid + 0.5 * fine) * (ss(5, 0.5, mm) * ss(0.45, 0.65, big) + 0.45 * ss(1.15, 0.60, y) * fixed)
    rust = np.maximum(rust, 0.55 * ss(0.62, 0.80, noise(p * (1, 0.10, 1), 34, 12)) * ss(0.50, 0.68, big) * steep)
    c[use] = mix(c, (112, 64, 37), 0.50 * rust)[use]
    relief -= use * 0.00025 * np.clip(chip + spot, 0, 1)
    metal = use * ss(0.74, 0.84, 0.40 * mid + 0.35 * fine + 0.25 * grit + 0.22 * ss(2.5, 0.3, mm)) * ss(3.0, 0.4, mm)        # bare steel, on the sharpest edges only
    c = mix(c, (128, 124, 114), 0.60 * metal)
    for k_, to, much in (('Steel', (118, 116, 110), 0.50), ('Black', (92, 89, 84), 0.40), ('Seat', (146, 148, 118), 0.40), ('Chassis', (84, 62, 45), 0.35)):
        k = (kind == k_) & ~irons
        c[k] = (c * (0.86 + 0.16 * mid + 0.10 * fine)[:, None])[k]
        c[k] = mix(c, to, much * ss(3.6, 0.4, mm) * ss(0.25, 0.6, mid))[k]
    k = kind == 'Chrome'
    c[k] = mix(c, (92, 66, 46), 0.45 * ss(0.58, 0.72, 0.5 * mid + 0.5 * fine))[k]
    k = np.isin(kind, ('Chassis', 'Rust'))
    c[k] = mix(c, (96, 62, 42), 0.42 * ss(0.45, 0.72, 0.6 * mid + 0.4 * fine))[k]
    relief += k * 0.0005 * (fine - 0.5)

    # ---- inside the cab: painted sheet, worn by hands and boots, with pressed ribs; canvas seats; the ribbed floor
    k = kind == 'Inside'
    if k.any():
        def pressed(on, dist, wide=0.016, high=0.0035):
            """A swage: light above, dark below."""
            on = on & k
            q = on * ss(wide, wide * 0.35, np.abs(dist))
            c[:] = mix(c, LIGHT, 0.22 * q * (dist > 0))
            c[:] = mix(c, DARK, 0.42 * on * ss(wide * 0.5, 0, np.abs(dist + wide * 0.75)))
            relief[:] += high * q
        c[k] = (c * (0.88 + 0.12 * mid + 0.08 * big)[:, None])[k]
        c[k] = mix(c, (72, 63, 47), 0.45 * ss(0.50, 0.78, 0.6 * mid + 0.4 * big) * ss(1.7, 0.9, y))[k]
        c[k] = mix(c, (76, 60, 44), 0.55 * ss(0.60, 0.70, 0.45 * mid + 0.35 * fine + 0.2 * ss(5, 0.5, mm)))[k]
        card = piece == 'card'
        pressed(card, y - 1.425, 0.014)
        pressed(card, y - 1.375, 0.014)
        inset = (y > 0.94) & (y < 1.33)
        for at in (1.300, 1.345, 1.390):
            pressed(card & inset, z - at, 0.013)
        pressed(card & (z > 1.08) & (z < 1.68), y - 0.93, 0.014)
        pressed(np.isin(part, ('Mesh02__back',)), np.abs(np.abs(x) - 0.42) - 0.02, 0.014)
        pressed(part == 'Mesh02__dash', y - 1.395, 0.010, 0.002)
        wall = part == 'Mesh02__cover'
        groove(wall & side, np.abs(np.maximum(np.abs(z - 1.70) - 0.115, np.abs(y - 0.95) - 0.105)), 0.0025, 0.0015)
        groove(wall & ~side, np.abs(x), 0.0025, 0.0015)
    k = part == 'Mesh02__floor'
    if k.any():
        rib = 0.5 + 0.5 * np.cos(x * 2 * np.pi / 0.058)
        there = ss(0.70, 0.92, rib) * (np.abs((z * 1.0) % 0.42 - 0.21) < 0.175)
        c[k] = mix(c * (0.80 + 0.25 * mid + 0.22 * there)[:, None], (98, 86, 66), 0.45 * ss(0.30, 0.8, 0.5 * mid + 0.5 * big))[k]
        relief += k * 0.003 * there
    k = kind == 'Seat'
    if k.any():
        c[k] = mix(c, (66, 64, 46), 0.45 * ss(0.45, 0.72, 0.5 * big + 0.5 * mid))[k]
        c[k] = (c * (0.90 + 0.18 * noise(p * (1, 1, 1), 700, 16))[:, None])[k]
        w_ = np.abs(np.abs(x) - 0.344)
        groove(k, np.abs(w_ - 0.200), 0.0028, 0.0014, 0.55, 0.9)
        relief += k * 0.0030 * noise(p * (0.5, 1, 1), 16, 17)
    s = np.flatnonzero((part == 'Mesh02__dials') & (n[:, 2] < -0.6))
    if len(s):
        q = np.full((len(s), 3), 19.0)
        for X, r, first, last, marks, hand in zip([v / 1e3 for v in shape.DIALS], (0.044,) * 3, (-60, -130, -60), (60, 130, 60), (5, 9, 5), (-20, -130, 30)):
            u, v = x[s] - X, y[s] - 1.450                      # as the driver sees it, u to the right
            e, t = np.hypot(u, v), np.degrees(np.arctan2(u, v))
            on = e < r * 1.05
            q[on & (e > r * 0.94)] = (128, 126, 118)
            step = (last - first) / (marks - 1)
            near = np.abs((t - first + step / 2) % step - step / 2) * np.radians(1) * e
            q[on & (t > first - 4) & (t < last + 4) & (e < r * 0.86) & (e > r * 0.60) & (near < r * 0.030)] = (208, 204, 186)
            half = step / 2
            near = np.abs((t - first + half / 2) % half - half / 2) * np.radians(1) * e
            q[on & (t > first - 2) & (t < last + 2) & (e < r * 0.86) & (e > r * 0.74) & (near < r * 0.020)] = (180, 176, 160)
            w = np.radians(hand)
            q[on & (np.abs(u * np.cos(w) - v * np.sin(w)) < r * 0.032) & (u * np.sin(w) + v * np.cos(w) > -r * 0.15) & (e < r * 0.78)] = (214, 206, 182)
            q[e < r * 0.09] = (84, 82, 76)
            q[on] = mix(q[on], (150, 154, 152), 0.13 * ss(0.0, r, (v - u)[on]))
        c[s] = q

    # ---- wheels: the tyre's sides and tread, rims, the studs of the far discs
    r, a = np.hypot(y, z), np.arctan2(y, z)
    k = (kind == 'Rubber') & (frame == 'WHEEL')
    if k.any():
        for ring in (0.250, 0.285, 0.402):
            groove(k, np.abs(r - ring), 0.0030, 0.0015, 0.6, 0.6)
        wall = k & (r < 0.430)
        c[wall] = mix(c, DUST, 0.20 * ss(0.32, 0.7, 0.5 * mid + 0.5 * big))[wall]
        words = softened(letters('DUNLOP  10.50-16'), 0.030, 0.0022)
        for turn in (0, np.pi):
            t = (a - turn - np.pi / 2 + np.pi) % (2 * np.pi) - np.pi
            t = np.where(x < 0, t, -t)                            # read from outside: ahead is on the left there
            w_ = 0.030 * words.shape[1] / words.shape[0]
            ink = writing(words, t * 0.342 + w_ / 2, r - 0.327, w_, 0.030) * wall * (level == 0)
            relief += 0.0012 * ink
            c = mix(c, (74, 71, 66), 0.55 * ink)
        tread = k & (level > 0) & (r >= 0.428)
        w = (a / (2 * np.pi) * 24 + np.where(x < 0, 0, 0.5) + np.abs(x) * 2.4) % 1
        c[tread] = np.where((np.abs(w - 0.5) > 0.20)[:, None], c * 0.40, mix(c, (92, 85, 75), 0.50 * ss(0.3, 0.65, 0.5 * mid + 0.5 * fine)))[tread]
        k = piece == 'lugs'
        c[k] = mix(c, (96, 88, 76), 0.55 * ss(0.3, 0.65, 0.5 * mid + 0.5 * fine))[k]
        c[(part == 'WHEEL__tire') & (level == 0) & (r > 0.440)] *= 0.60
    k = P & (frame == 'WHEEL')
    if k.any():
        far = k & (level > 0) & (piece == 'disc')
        turn = np.abs((np.degrees(a) + 18) % 36 - 18) * np.radians(1) * r
        c[far & (np.hypot(turn, r - 0.134) < 0.015)] = np.array(LIGHT) * 0.95
        c[far & (level > 1) & (r < 0.080)] = np.array(LIGHT) * 0.75
        groove(k & (piece == 'disc'), np.abs(r - 0.166), 0.0030, 0.002, 0.5)

    # ---- the grille's woven wire, lamps, mirrors, glass
    k = part == 'Rectangle06__mesh'
    if k.any():
        t = 0.0190                                             # (finer, and the texels make bands of it)
        u, v = (x / t) % 1 - 0.5, (y / t) % 1 - 0.5
        over = ((np.floor(x / t) + np.floor(y / t)) % 2) * 2 - 1
        wu, wv = ss(0.23, 0.13, np.abs(u)), ss(0.23, 0.13, np.abs(v))            # upright and lying wires
        hu, hv = wu * (0.6 + 0.4 * over * np.cos(np.pi * v)), wv * (0.6 - 0.4 * over * np.cos(np.pi * u))
        wire = np.maximum(hu, hv)
        q = np.array(PAINT, float) * (0.80 + 0.2 * mid)[:, None]
        q = mix(np.full((len(p), 3), 10.0), q, np.where(level > 1, 0.42, np.where(level > 0, 0.38 + 0.35 * wire, 0.95 * wire)))
        c[k] = mix(q, (92, 62, 42), 0.35 * ss(0.55, 0.75, 0.5 * mid + 0.5 * big))[k]
        relief += k * (level == 0) * 0.0020 * wire
        slot = np.maximum(slot, k * (1 - np.clip(wire * 1.5, 0, 1)))
    k = kind == 'Lens'
    c[k] = mix(c * (0.85 + 0.2 * mid)[:, None], (70, 66, 56), 0.5 * ss(0.5, 0.8, 0.5 * mid + 0.5 * fine))[k]
    k = k & np.char.startswith(piece, 'glass') & (frame == 'Mesh01')
    c[k] = np.stack((112 + 260 * (y[k] - 1.76), 120 + 280 * (y[k] - 1.76), 126 + 300 * (y[k] - 1.76)), 1)
    k = kind == 'Red'
    c[k] = mix(c * (0.8 + 0.3 * mid)[:, None], (190, 82, 66), 0.30 * ss(0.62, 0.8, fine))[k]

    # ---- the lacing: three strands of hemp laid round each other, greasy where hooks and hands rub it; brass eyelets
    k = np.flatnonzero(np.isin(part, ('Box04__rope', 'Box04__knots')))
    if len(k):
        ways = [np.array(q) / 1e3 * (s_, 1, 1) for s_ in (1, -1) for q in shape.lacing(20.0)] + [np.array(q) / 1e3 for q in shape.front_lacing(shape.BED[1] + 29)]
        A, B = np.concatenate([q[:-1] for q in ways]), np.concatenate([q[1:] for q in ways])
        far = np.cumsum(np.concatenate([[0]] + [np.linalg.norm(np.diff(q, axis=0), axis=1) for q in ways]))[:-1]
        i = np.maximum(nearest(p[k], A, B, 0.12)[1], 0)
        ax = (B - A)[i] / np.linalg.norm((B - A)[i], axis=1)[:, None]
        away = p[k] - A[i]
        along = far[i] + (away * ax).sum(1)
        e = np.stack((np.sign(x[k]), 0 * x[k], 0 * x[k] + 0.5), 1)
        e = e - ax * (e * ax).sum(1)[:, None]
        e /= np.maximum(np.linalg.norm(e, axis=1), 1e-6)[:, None]
        turn = np.arctan2((away * np.cross(ax, e)).sum(1), (away * e).sum(1))
        lay = np.abs(np.cos(1.5 * turn + np.pi * along / 0.0165))                 # a strand every 16.5 mm along, three of them round
        q = np.array((214, 188, 138.0)) * (0.84 + 0.20 * noise(p[k], 260, 81) + 0.14 * mid[k])[:, None]
        q = mix(q, (52, 42, 28), np.where(level[k] == 0, 0.85, 0.5) * ss(0.62, 0.15, lay))
        q = mix(q, (232, 210, 164), 0.30 * ss(0.85, 1.0, lay))
        q = mix(q, (92, 76, 54), 0.45 * ss(1.38, 1.33, y[k]) + 0.25 * ss(0.5, 0.75, big[k]))
        c[k] = q
        relief[k] += 0.0024 * np.sqrt(lay)
    k = np.isin(piece, ('eyes', 'fronteyes'))
    c[k] = mix(np.array((170, 138, 78)) * (0.80 + 0.30 * mid)[:, None], (84, 78, 52), 0.50 * ss(0.50, 0.72, fine))[k]

    # ---- dust: thrown up by the wheels, lying on what is flat
    low = np.where(fixed, ss(1.15, 0.45, y), 0.62)
    much = np.where(room, 0.28, 1.0) * np.where(np.isin(kind, ('Plate', 'Lens', 'Red', 'Dial')), 0.4, 1.0) * np.where(cloth, 0.35, 1.0) * np.where(part == 'Rectangle06__mesh', 0.4, 1.0)
    amount = (0.05 + 0.44 * low * ss(0.10, 0.75, 0.5 * big + 0.5 * mid) + 0.16 * up * ss(0.30, 0.75, mid)) * much
    amount += 0.20 * np.where(fixed & ~room & ~cloth, ss(0.55, 0.0, np.abs(z - 1.70)) + ss(0.55, 0, np.abs(z + 2.15)), 0) * ss(1.1, 0.5, y) * ss(0.2, 0.7, mid)
    splash = ss(0.60, 0.74, 0.5 * noise(p, 45, 11) + 0.5 * fine) * low * much
    dust = np.clip(amount + 0.25 * splash, 0, 0.85) * (0.5 + 0.5 * np.clip(ao, 0, 1))
    c = mix(c, DUST * (0.86 + 0.25 * fine[:, None]), dust)
    c = mix(c, (50, 45, 38), 0.45 * (fixed & (n[:, 1] < -0.5) & ~room & (y < 1.25)))

    # ---- grime in the corners, light from above; the cab is closed: lift its light
    c = mix(c, np.array(DARK, float) * 0.45, 0.48 * ss(0.55, 0.10, ao))
    open_ = np.where(room, np.clip(ao * 1.3 + 0.28, 0, 1), np.where(cloth, np.clip(0.35 + 0.75 * ao, 0, 1), ao))
    c *= ((0.34 + 0.66 * open_ ** 1.05) * (0.95 + 0.13 * ny))[:, None]
    gloss = np.clip(n @ np.array((-0.3, 0.85, 0.42)), 0, 1) ** 9 * ao
    c += (gloss * np.where(P & ~room, 9, 2))[:, None] * np.array((0.97, 0.99, 1.0))

    if keep is not None:
        # The highlight, dark as the picture has one of its own: strength and roughness by what the texel is of
        light, rough = np.full(len(p), 0.10), np.full(len(p), 0.75)
        for k_, l, r in (('Paint', 0.15, 0.62), ('Inside', 0.17, 0.55), ('Wood', 0.07, 0.80), ('Canvas', 0.045, 0.90), ('Rubber', 0.07, 0.72), ('Chassis', 0.10, 0.75), ('Rust', 0.06, 0.85),
                         ('Steel', 0.34, 0.45), ('Chrome', 0.55, 0.30), ('Black', 0.24, 0.42), ('Seat', 0.05, 0.88), ('Red', 0.40, 0.28), ('Lens', 0.60, 0.20), ('Dial', 0.45, 0.22),
                         ('Plate', 0.14, 0.62), ('Rope', 0.05, 0.88), ('Floor', 0.12, 0.65)):
            k = kind == k_
            light[k], rough[k] = l, r
        light[irons], rough[irons] = 0.15, 0.62
        o = P | irons
        light = np.where(o, light * (0.75 + 0.5 * mid) + 0.10 * rub * use, light * (0.80 + 0.4 * mid))
        light = light * (1 - 0.65 * np.clip(chip + spot + rust, 0, 1) * use)
        light += (0.58 - light) * 0.85 * metal
        rough = rough - 0.12 * rub * use + 0.18 * np.clip(rust + chip, 0, 1) * use - 0.18 * metal + 0.14 * (fine - 0.5)
        light *= (1 - 0.85 * np.clip(dust * 1.3, 0, 1)) * (1 - 0.95 * slot) * np.clip(ao, 0, 1) ** 0.8
        rough += 0.25 * dust
        keep['light'] = np.repeat(light[:, None], 3, 1) * np.where(np.isin(piece, ('eyes', 'fronteyes'))[:, None], (1.0, 0.82, 0.50), 1.0)
        keep['gloss'] = np.clip(-0.4 * np.log2(np.clip(rough, 0.16, 1)), 0, 1)      # docs/Weapon_Pipeline.md: the gloss for a roughness
        keep['relief'] = relief + P * 0.00012 * (grit - 0.5)
    return c


def burnt(p, n, ids, names, ao, d, noise, letters, keep=None):
    """The same after the fire: soot, bare rust, ash on top."""
    c = painted(p, n, ids, names, ao, d, noise, letters)
    noise = askew(noise)
    kind = np.array([x[1] for x in names])[ids]
    big, mid, fine = noise(p, 4, 20), noise(p, 17, 21), noise(p, 95, 22)
    soft = 0.5 * big + 0.3 * mid + 0.2 * fine
    c = c * 0.42
    rust = np.stack((92 + 30 * fine, 52 + 18 * fine, 30 + 8 * fine), 1) * (0.35 + 0.65 * ao)[:, None]
    metal = ~np.isin(kind, ('Canvas', 'Rubber', 'Seat', 'Wood'))
    c = mix(c, rust * 0.80, np.where(metal, 0.72 * ss(0.42, 0.64, soft), 0.10))
    k = kind == 'Wood'
    c[k] = mix(c * 0.6, (12, 11, 10), 0.8 * ss(0.35, 0.6, soft))[k]
    c = mix(c, (15, 14, 13), 0.75 * ss(0.50, 0.68, 0.6 * noise(p, 6, 23) + 0.4 * mid))
    c = mix(c, (96, 92, 86), 0.34 * np.clip(n[:, 1], 0, 1) * ss(0.52, 0.75, 0.5 * mid + 0.5 * fine) * ao)
    return c
