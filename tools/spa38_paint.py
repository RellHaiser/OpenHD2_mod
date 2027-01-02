"""What is painted where on the FIAT-SPA 38R with its Breda (tools/build_spa38.py): sand over the army's old grey-green, worn boards, leather, numbers, dials, tyres, dust,
wear; the gun's blued steel, its mount in grey-green, and the insignia.

Places are in metres in the game's axes (x right, y up, z ahead), in the lorry or about a moving part's own frame. Colours are 0 to 255. The picture has all its light
and dirt in it and is complete without the other two maps. `keep` gets what those are made of, for every texel: relief in metres (joints, rivets, grain, seams, what is
pressed into the sheet), the highlight's colour and its gloss.

The insignia: on the tailboard the army's star on a white disc, as on a lorry of this type photographed in the Libyan desert in September 1940; on the cab's sides its weight
and load in quintals, as on the one tried in 1938; number plates of the Royal Army, white with a red "RoEto" and black figures, of the numbers that lorries had (50,000 to
99,999). No photograph tells the star's colour: on theirs it is a middle grey.
"""
import numpy as np

import breda20_parts as gunparts
import spa38_source as shape
from jeep_paint import askew, mix, writing
from opel_paint import softened
from surf import near as nearest, ss

PAINT, UNDER, LIGHT, DARK = (151, 129, 95), (84, 85, 66), (192, 170, 134), (56, 47, 36)
INSIDE, WOOD, DUST, GREEN = (104, 104, 84), (146, 126, 96), np.array((176.0, 151, 113)), (88, 91, 68)
BASE = {'Paint': PAINT, 'Inside': INSIDE, 'Wood': WOOD, 'Plank': (128, 108, 80), 'Crate': (112, 104, 74), 'Rubber': (46, 44, 41), 'Steel': (70, 68, 64), 'Chassis': (62, 56, 45),
        'Rust': (84, 56, 40), 'Chrome': (134, 133, 128), 'Black': (36, 35, 34), 'Seat': (110, 78, 52), 'Red': (118, 22, 16), 'Plate': (212, 207, 190), 'Dial': (20, 20, 21),
        'Lens': (190, 186, 162), 'Floor': (66, 62, 54), 'Mesh': (24, 23, 21), 'Gun': (49, 50, 53), 'Mount': GREEN, 'Brass': (168, 128, 62)}
BOARDS = ('Wood', 'Plank', 'Crate')
GUN = ('Box02', 'Cylinder03', 'Tube01', 'Loft23', 'BARREL02_00', 'VIEW02')
RED, INK, STAR = (156, 30, 22), (24, 23, 22), (96, 118, 148)
WHEELS = ('FWHEEL', 'RWHEEL')
CAB = ('palubka', 'Line02', 'Line03', 'sajtr', 'pedals', 'pedals03', 'pedals04', 'Box08', 'SWHEEL')
BED = ('Box06', 'Box46')
NUMBER = '57314'
LOAD = ('TARA', 'Q. 32', 'PORTATA', 'Q. 25')                         # a quintal is 100 kg
ROW = (shape.TOP - shape.FLOOR - 4) / shape.ROWS / 1e3                      # a board of the sides, and where the lowest begins
FOOT = (shape.FLOOR + 4) / 1e3


def edge_of(o, z, y):
    """How far a place on the lorry's side is from an outline (Z, Y)."""
    shape.cs._STATE.setdefault('corner', 5)                # (nothing has been built when only the paint is made again)
    Q = np.array(shape.outline(o), float) / 1e3
    A = np.stack((0 * Q[:, 0], Q[:, 1], Q[:, 0]), 1)
    return nearest(np.stack((0 * z, y, z), 1), A, np.roll(A, -1, 0), 0.04)[0]


def painted(p, n, ids, names, ao, d, noise, letters, keep=None):
    noise = askew(noise)
    part = np.array([x[0] for x in names])[ids].astype(str)
    kind = np.array([x[1] for x in names])[ids]
    level = np.array([x[2] for x in names])[ids]
    frame = np.char.partition(part, '__')[:, 0]
    piece = np.char.partition(part, '__')[:, 2]
    fixed = ~np.isin(frame, WHEELS + ('SWHEEL',))
    x, y, z = p.T
    mm = d * 1e3
    big, mid, fine, grit = noise(p, 3, 0), noise(p, 18, 1), noise(p, 100, 2), noise(p, 500, 3)
    run = noise(p * (1, 0.08, 1), 55, 4)                       # what rain leaves on standing sheets
    c = np.zeros((len(p), 3))
    for k, v in BASE.items():
        c[kind == k] = v
    ny = n[:, 1]
    up = np.clip(ny, 0, 1)
    side = np.abs(n[:, 0]) > 0.75
    P, W, room = np.isin(kind, ('Paint', 'Mount')), np.isin(kind, BOARDS), np.isin(frame, CAB) | np.isin(kind, ('Inside', 'Floor')) | (part == 'telo__firewall')
    gun = np.isin(frame, GUN)
    step = np.isin(piece, ('step',))
    irons = (kind == 'Steel') & (np.isin(frame, BED) | (part == 'Box25__straps') | step | np.isin(piece, ('catches', 'nuts', 'boss', 'handle', 'cap', 'hinge', 'chestlatch', 'latches', 'tankstraps'))) & ~gun
    out = P | W & (kind == 'Wood') | irons                                        # all of it was sprayed over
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

    # ---- the paint, uneven; boards with their grain, bare where men sit, climb and load
    c[out] = (c * (0.88 + 0.14 * big + 0.12 * mid)[:, None])[out]
    f = noise(p * (0.9, 0.7, 1.1) + 5, 2.1, 40)
    c = np.where((P & ~room & ~gun)[:, None], mix(c, (166, 148, 116), 0.45 * ss(0.48, 0.64, f)), c)      # the sun has bleached some of it
    if W.any():
        lie = np.where((np.abs(n[:, 2]) > 0.6)[:, None] & (kind != 'Plank')[:, None], p * (0.10, 1, 1), p * (1, 1, 0.10))
        grain = noise(lie + 3, 220, 8)
        c[W] = (c * (0.80 + 0.34 * grain)[:, None])[W]
        bare = np.array((142.0, 120, 88)) * (0.60 + 0.58 * grain)[:, None]
        X = shape.WIDE / 1e3 - 0.025
        inner = (np.abs(x) < X) & (z > shape.BED[0] / 1e3 + 0.025) & (z < shape.BED[1] / 1e3 - 0.025)
        boards = np.isin(piece, ('sides', 'front', 'boards'))
        trodden = np.where(piece == 'floor', 0.80, 0.0) * (n[:, 1] > 0.3) + 0.30 * inner * boards
        own = noise(np.stack((np.sign(x) * (np.abs(x) > X), np.floor((y - FOOT) / ROW), np.floor(z / 9)), 1) * 3.7, 1, 60)      # each board its own tone
        c[boards] = (c * (0.88 + 0.26 * own)[:, None])[boards]
        c[boards] = mix(c, UNDER, 0.28 * ss(0.56, 0.72, 0.5 * noise(lie + 9, 30, 41) + 0.5 * mid))[boards]      # the old green shows along the grain
        worn = ss(0.62, 0.42, 0.55 * mid + 0.45 * noise(lie, 40, 9)) * np.clip(trodden + 0.12 + 0.8 * ss(5, 0.5, mm) + 0.3 * boards * ss(0.05, 0.0, shape.TOP / 1e3 - y), 0, 1)
        c[W] = mix(c, bare, 0.85 * worn)[W]
        relief += W * (0.0007 * (grain - 0.5) + 0.0004 * (noise(lie + 7, 70, 10) - 0.5))
        floor = part == 'Box06__floor'
        gap = np.where(floor, 0.0825 - np.abs((x + 0.99) % 0.165 - 0.0825), 9.0)
        row = ROW / 2 - np.abs((y - FOOT) % ROW - ROW / 2)
        gap = np.where(boards & (level > 0), row, gap)
        gap = np.where((kind == 'Crate') & side, np.abs((y - FOOT + 0.002) % 0.236 - 0.168), gap)      # the lid, and the board below it
        groove(W, gap, np.where(level > 0, 0.0070, 0.0030), 0.003, 0.88, 0.45)
        nail = floor & (np.hypot(np.abs((z + 0.02) % 0.46 - 0.23), np.abs(np.abs((x + 0.99) % 0.165 - 0.0825) - 0.050)) < 0.0045)
        c[nail] = (48, 40, 33)
        relief -= 0.0006 * nail
    c = mix(c, (17, 16, 14), 0.9 * (piece == 'joints'))

    # ---- heads of bolts and rivets along the irons; the normal map makes them stand out
    bolts_ = np.abs((y - FOOT) % ROW - ROW / 2)
    posts = np.min([np.abs(z - q / 1e3) for q in shape.POSTS], 0)
    gate = np.min([np.abs(np.abs(x) - q) for q in (0.344, shape.WIDE / 1e3 - 0.044)], 0)
    rivets(np.isin(part, ('Box06__ribs', 'Box06__irons')) & side, np.hypot(bolts_, posts), 0.0095)
    rivets((part == 'Box06__tailframe') & (n[:, 2] < -0.75), np.hypot(np.where(gate < 0.04, bolts_, 9.0), gate), 0.0085)
    rivets((part == 'Box06__tailirons') & (n[:, 2] < -0.75), np.hypot((y % 0.07) - 0.035, gate), 0.0080)
    rivets(np.char.startswith(piece, 'rail') & side & (kind == 'Chassis'), np.hypot((z % 0.30) - 0.15, np.abs(y - 0.760) - 0.045), 0.0085)

    # ---- cab and bonnet: joints, louvres, what is pressed into the sheet
    wall, bonnet = np.char.startswith(part, 'telo__wall'), part == 'telo__bonnet'
    panel = np.isin(part, ('DOORR00__panel', 'DOORL00__panel'))
    if (wall | panel).any():
        groove((wall | panel) & side, edge_of(shape.DOOR, z, y), np.where(level > 0, 0.0070, 0.0045), 0.002, 0.8)
        groove(wall & side & (z < 0.78), np.abs(z - 0.632), 0.0030, 0.0015, 0.5, 0.8)                   # where the corner's sheet ends
        rivets(wall & side & (y < 1.47), np.hypot((y % 0.11) - 0.055, z - 0.612), 0.0050)
    k = np.isin(part, ('telo__rearwall',)) & (n[:, 2] < -0.5)
    groove(k, np.abs(np.abs(x) - 0.43) - 0.018, 0.0030, 0.0, 0.4, 0.9)
    rivets(k, np.hypot((y % 0.13) - 0.065, np.abs(x) - 0.655), 0.0050)
    k = part == 'telo__roof'
    groove(k & (up > 0.4), np.abs(np.abs(x) - 0.40), 0.0030, 0.0015, 0.5, 0.8)                             # the seams of its three sheets
    rivets(k & (level < 2) & (up > 0.1), np.hypot((z % 0.12) - 0.06, np.abs(x) - 0.728), 0.0050)
    groove((part == 'telo__cowl') & (level > 0), np.abs(z - shape.JOINT / 1e3), 0.0050, 0.002, 0.7)
    if bonnet.any():
        groove(bonnet & (level > 0), np.abs(z - shape.JOINT / 1e3), 0.0050, 0.002, 0.7)
        fold = 1.304 + (2.600 - z) * 0.03
        groove(bonnet & (level > 1), np.abs(y - fold), 0.0070, 0.002, 0.6)
        groove(bonnet & (level > 0) & (np.abs(x) < 0.1), np.abs(x), 0.0045, 0.002, 0.6)
        # the field of upright slots, each with a lifted edge, and the row of short ones above it
        q, y0, y1 = (shape.LOUVRES[1] - shape.LOUVRES[0]) / 1e3, shape.SLOT_Y[0] / 1e3, shape.SLOT_Y[1] / 1e3
        v = y - (2.470 - z) * 0.03
        there = bonnet & side & (z > shape.LOUVRES[0] / 1e3 - 0.004) & (z < shape.LOUVRES[-1] / 1e3 + q * 0.7) & (v > y0) & (v < y1)
        t = (z - shape.LOUVRES[0] / 1e3) % q
        groove(there, np.abs(t - 0.0150), np.where(level > 0, 0.0090, 0.0065), 0.003, 0.92, 0.30)
        c = mix(c, LIGHT, 0.35 * (there & (level > 0) & (t > 0.022)))
        q = (shape.UPPER[1] - shape.UPPER[0]) / 1e3
        there = bonnet & side & (z > shape.UPPER[0] / 1e3) & (z < shape.UPPER[-1] / 1e3) & (y > fold + 0.014) & (y < fold + 0.046)
        groove(there, np.abs((z - shape.UPPER[0] / 1e3) % q - q / 2), np.where(level > 0, 0.0075, 0.0060), 0.003, 0.92, 0.30)
    for name in ('DOORR00__panel', 'DOORL00__panel'):
        k = part == name
        if k.any():                                             # a bead pressed in under the edge
            relief += k * 0.0016 * ss(0.011, 0.003, np.abs(y - 1.445)) * (np.abs(z - 1.16) < 0.27)
            c[k] = mix(c, DARK, 0.25 * ss(0.016, 0.009, np.abs(y - 1.445)) * ss(0.005, 0.010, np.abs(y - 1.445)) * (np.abs(z - 1.16) < 0.27))[k]
    k = np.char.endswith(part, '__wing')
    rivets(k & np.isin(frame, ('Loft16', 'Loft17')) & (level < 2) & (n[:, 1] > 0.2), np.hypot((z % 0.13) - 0.065, np.abs(x) - 0.600), 0.0060)
    k = np.isin(part, ('Box07__boxL', 'Box53__boxR', 'Box07__lid', 'Box53__lid'))      # the chests under the bed have a flap, held by two latches
    groove(k & (level < 3) & side, np.abs(y - 0.860), 0.0035, 0.002, 0.55)
    rivets(k & side & (level < 2), np.hypot(np.abs(z - 0.03) - 0.335, (y % 0.09) - 0.045), 0.0050)
    k = (piece == 'chest') & (level < 3)
    groove(k & side, np.abs(y - 0.566), 0.0035, 0.002, 0.55)
    k = part == 'telo__shell'                                   # a row of holes above the grille and one below it
    there = k & (n[:, 2] > 0.7) & (np.abs(x) < 0.27) & (level < 2)
    groove(there, np.minimum(np.hypot((x % 0.06) - 0.03, y - 1.346), np.hypot((x % 0.045) - 0.0225, y - 0.690)), 0.0080, 0.002, 0.9)
    groove(k & (n[:, 2] > 0.7), np.abs(y - 0.664), 0.0025, 0.001, 0.5, 0.7)
    if step.any():                                              # chequered plate
        u, v = (x + z) / 0.026, (x - z) / 0.026
        lug = ((np.floor(u) + np.floor(v)) % 2 == 0) & (np.abs(u % 1 - 0.5) < 0.42) & (np.abs(v % 1 - 0.5) < 0.24)
        c[step] = mix(c * 0.80, (126, 125, 120), 0.62 * lug * ss(0.25, 0.6, mid))[step]
        relief += step * 0.0012 * lug

    # ---- the radiator behind its slats: fine fins, and far off the slats themselves
    k = part == 'telo__grille'
    if k.any():
        pitch = (shape.OPEN[2] - shape.OPEN[1]) / 16e3
        t = np.abs((y - shape.OPEN[1] / 1e3 + pitch / 2) % pitch - pitch / 2)
        slat = ss(0.0100, 0.0060, t) * (level > 0)
        fin = 0.5 + 0.5 * np.cos(x * 2 * np.pi / 0.011)
        q = np.array((30.0, 28, 25)) * (0.55 + 0.5 * mid + 0.45 * fin * (level < 2))[:, None]
        c[k] = mix(q, np.array(PAINT) * 0.85, slat)[k]
        relief += k * 0.0012 * fin
        slot = np.maximum(slot, k * (0.5 - 0.5 * fin) * (1 - slat))

    # ---- light and rain on the paint
    sky = up ** 1.6 * (0.75 + 0.5 * big)
    o = out & ~room
    c[o] = mix(c, LIGHT, 0.20 * sky)[o]
    steep = ss(0.60, 0.30, np.abs(n[:, 1])) * fixed * np.where(W, 0.35, 1.0)
    c[o] = mix(c, DARK, 0.17 * ss(0.56, 0.86, run) * steep)[o]
    c[o] = mix(c, LIGHT, 0.14 * ss(0.60, 0.85, noise(p * (1, 0.10, 1), 40, 5)) * steep)[o]

    # ---- the insignia
    fade = 0.93 - 0.55 * ss(0.58, 0.78, 0.6 * mid + 0.4 * fine)

    def words(s, what, u, v, tall, tone, wide=None):
        """`what` with its middle at u, v = 0, `tall` metres high."""
        im = softened(letters(what), tall, 0.0018)
        wide = wide or tall * im.shape[1] / im.shape[0]
        c[s] = mix(c[s], tone, fade[s] * writing(im, u + wide / 2, v + tall / 2, wide, tall))

    def army(s, u, v, tall):
        """The Royal Army's letters, R and E with a small o and to raised above a line; u = 0 is where they begin. They are 2.1 times as long as high."""
        for what, at, high, rise in (('R', 0.32, 1.0, 0.0), ('o', 0.80, 0.52, 0.24), ('E', 1.24, 1.0, 0.0), ('to', 1.80, 0.52, 0.24)):
            words(s, what, u - at * tall, v - rise * tall, high * tall, RED, {'R': 0.56, 'o': 0.26, 'E': 0.50, 'to': 0.46}[what] * tall)
            if what in ('o', 'to'):
                line = (np.abs(u - at * tall) < (0.13 if what == 'o' else 0.23) * tall) & (np.abs(v + 0.12 * tall) < 0.045 * tall)
                c[s] = mix(c[s], RED, 0.9 * fade[s] * line)
    for name, sign, X, Y, w, h_ in (('SPZtka00__plate', 1, shape.PLATE[0] / 1e3, shape.PLATE[1] / 1e3, 0.215, 0.050), ('SPZtka01__plate', -1, -0.808, 0.881, 0.092, 0.071)):
        s = np.flatnonzero((part == name) & (n[:, 2] * sign > 0.6))
        if len(s):
            u, v = (X - x[s]) * sign, y[s] - Y                    # to the reader's right
            if sign > 0:
                army(s, u + 0.198, v, 0.070)
                words(s, NUMBER, u - 0.084, v, 0.070, INK, 0.215)
            else:
                army(s, u + 0.080, v - 0.033, 0.054)
                words(s, NUMBER[0], u - 0.060, v - 0.033, 0.056, INK)
                words(s, NUMBER[1:], u, v + 0.033, 0.056, INK, 0.150)
            edge = np.minimum(w - np.abs(u), h_ - np.abs(v))
            c[s] = mix(c[s], INK, 0.45 * fade[s] * (edge < 0.0022))
    white = (208, 202, 184)
    s = np.flatnonzero(wall & side & (y < 1.10) & (y > 0.80) & (z < 0.86) & (level < 2))
    if len(s):
        u = (0.722 - z[s]) * np.sign(x[s])                        # the reader looks at it from outside: ahead is on the right on the right hand side
        for i, what in enumerate(LOAD):
            words(s, what, -u, y[s] - (1.020 - 0.058 * i), 0.042, white, (0.118, 0.110, 0.196, 0.110)[i])
    s = np.flatnonzero(np.isin(part, ('Box06__boards', 'Box06__joints')) & (n[:, 2] < -0.5) & (z < -2.8))
    if len(s):
        u, v = x[s] - 0.762, y[s] - 1.462
        e = np.hypot(u, v)
        c[s] = mix(c[s], white, 0.95 * fade[s] * ss(0.0965, 0.0945, e))
        t = np.abs((np.degrees(np.arctan2(u, v)) + 36) % 72 - 36)   # from the nearest point of the star
        far_ = 0.056 * np.sin(np.radians(18)) / np.sin(np.radians(180 - 18) - np.radians(t))      # how far its edge is in this direction
        c[s] = mix(c[s], STAR, 0.95 * fade[s] * ss(0.0012, -0.0012, e - far_))
    s = np.flatnonzero((kind == 'Crate') & (np.abs(n[:, 2]) > 0.7) & (level < 2))
    if len(s):
        X = np.where(x[s] < -0.56, np.where(y[s] > FOOT + 0.236, -0.780, -0.790), -0.330)
        u, v = (x[s] - X) * -np.sign(n[s, 2]), y[s] - FOOT - np.where(y[s] > FOOT + 0.236, 0.236, 0.0)
        words(s, 'BREDA 20/65', u, v - 0.118, 0.030, INK)
        words(s, '5 CARICATORI DA 12', u, v - 0.070, 0.021, INK)
    k = part == 'telo__badge'
    if k.any():
        e = np.hypot(x, y - 1.398)
        c[k] = mix(np.full((len(p), 3), 150.0), (40, 60, 104), ss(0.031, 0.029, e))[k]
        s = np.flatnonzero(k & (n[:, 2] > 0.6))
        words(s, 'SPA', -x[s], y[s] - 1.398, 0.022, (206, 202, 190), 0.046)
    # ---- wear: edges rubbed light, chips to the primer and to steel, rust that runs
    use = (P | irons) & ~room
    wild = np.where(gun, 0.55, 1.0)
    rub = ss(6.0, 0.8, mm) * ss(0.28, 0.7, 0.6 * mid + 0.4 * fine)
    c[use] = mix(c, np.where(gun[:, None], (126, 126, 100), LIGHT), 0.40 * rub)[use]
    chip = ss(0.60, 0.68, 0.40 * mid + 0.35 * fine + 0.25 * grit + 0.13 * ss(4, 0.4, mm)) * ss(6, 1, mm) * (0.15 + 0.85 * ss(0.42, 0.62, big))
    c[use] = mix(c, np.where(gun[:, None], (58, 54, 46), UNDER), 0.72 * chip)[use]
    spot = ss(0.70, 0.77, 0.5 * mid + 0.35 * fine + 0.15 * grit) * (0.35 + 0.65 * up)
    c[use] = mix(c, np.where(gun[:, None], (58, 54, 46), UNDER), 0.55 * spot)[use]
    rust = ss(0.62, 0.76, 0.5 * mid + 0.5 * fine) * (ss(5, 0.5, mm) * ss(0.45, 0.65, big) + 0.45 * ss(1.15, 0.60, y) * fixed)
    rust = np.maximum(rust, 0.18 * ss(0.62, 0.80, noise(p * (1, 0.10, 1), 34, 12)) * ss(0.50, 0.68, big) * steep)
    c[use] = mix(c, (112, 72, 46), 0.42 * rust * wild)[use]
    relief -= use * 0.00025 * np.clip(chip + spot, 0, 1)
    metal = use * ss(0.74, 0.84, 0.40 * mid + 0.35 * fine + 0.25 * grit + 0.22 * ss(2.5, 0.3, mm)) * ss(3.0, 0.4, mm)        # bare steel, on the sharpest edges only
    c = mix(c, (126, 125, 120), 0.60 * metal)
    for k_, to, much in (('Steel', (118, 116, 110), 0.50), ('Black', (92, 89, 84), 0.40), ('Seat', (150, 112, 78), 0.45), ('Chassis', (84, 62, 45), 0.35)):
        k = (kind == k_) & ~irons
        c[k] = (c * (0.86 + 0.16 * mid + 0.10 * fine)[:, None])[k]
        c[k] = mix(c, to, much * ss(3.6, 0.4, mm) * ss(0.25, 0.6, mid))[k]
    k = kind == 'Chrome'
    c[k] = mix(c, (92, 66, 46), 0.45 * ss(0.58, 0.72, 0.5 * mid + 0.5 * fine))[k]
    # ---- the gun: blued steel, rubbed bright where hands and cases pass; brass cases; the shells' dark tips
    k = kind == 'Gun'
    if k.any():
        c[k] = (c * (0.86 + 0.16 * mid + 0.12 * fine)[:, None])[k]
        c[k] = mix(c, (74, 63, 52), 0.30 * ss(0.50, 0.75, 0.5 * big + 0.5 * mid))[k]
        c[k] = mix(c, (132, 132, 130), 0.55 * ss(3.2, 0.3, mm) * ss(0.25, 0.62, 0.6 * mid + 0.4 * fine))[k]
        body = part == 'BARREL02_00__body'
        Z = z - gunparts.PIN[2] / 1e3
        groove(body & side, np.abs(y - 1.990), 0.0025, 0.0015, 0.7, 0.6)
        groove(body, np.minimum(np.abs(Z + 0.455), np.abs(Z + 0.150)), 0.0025, 0.0015, 0.7, 0.6)
        rivets(body & side, np.hypot((Z % 0.095) - 0.0475, np.minimum(np.abs(y - 2.060), np.abs(y - 1.925))), 0.0050)
        ringed = np.isin(part, ('BARREL02_00__barrel',)) & (Z > 0.115) & (Z < 0.345)
        groove(ringed, np.abs(Z % 0.046 - 0.023), 0.0030, 0.001, 0.45, 0.8)
    k = kind == 'Brass'
    c[k] = (c * (0.80 + 0.30 * mid + 0.10 * fine)[:, None])[k]
    c[k] = mix(c, (92, 64, 34), 0.40 * ss(0.5, 0.75, 0.6 * mid + 0.4 * fine))[k]
    k = (kind == 'Mesh') & gun
    c[k] = (58, 52, 44)
    k = np.isin(part, ('Cylinder03__plateR', 'Cylinder03__plateL')) & side
    rivets(k & (level < 2), np.hypot((y % 0.10) - 0.05, z + 1.318), 0.0055)
    k = (part == 'Box02__ring') & (level < 3) & (np.abs(n[:, 1]) < 0.5) & (y > 1.175) & (y < 1.220)            # the toothed ring it turns on
    groove(k, np.abs((np.arctan2(x, z + 1.400) * 110 / (2 * np.pi)) % 1 - 0.5) * 0.017, 0.0045, 0.002, 0.8)
    k = np.isin(kind, ('Chassis', 'Rust'))
    c[k] = mix(c, (96, 62, 42), 0.42 * ss(0.45, 0.72, 0.6 * mid + 0.4 * fine))[k]
    relief += k * 0.0005 * (fine - 0.5)

    # ---- inside the cab: painted sheet, worn by hands and boots; brown leather with pipes; the floor of ribbed rubber
    k = kind == 'Inside'
    if k.any():
        c[k] = (c * (0.88 + 0.12 * mid + 0.08 * big)[:, None])[k]
        c[k] = mix(c, (58, 53, 45), 0.45 * ss(0.50, 0.78, 0.6 * mid + 0.4 * big) * ss(1.6, 0.9, y))[k]
        c[k] = mix(c, UNDER, 0.55 * ss(0.60, 0.70, 0.45 * mid + 0.35 * fine + 0.2 * ss(5, 0.5, mm)))[k]
        dash = part == 'palubka__panel'
        r = np.maximum(np.abs(x - 0.315) - 0.215, np.abs(y - 1.400) - 0.072)     # the panel with the dials is let in
        groove(dash, np.abs(r), 0.0028, 0.0015, 0.7)
        rivets((piece == 'card') & side, np.hypot((z % 0.17) - 0.085, np.minimum(np.abs(y - 0.860), np.abs(y - 1.442))), 0.0060)
    k = part == 'telo__floor'
    if k.any():
        rib = 0.5 + 0.5 * np.cos(x * 2 * np.pi / 0.026)
        there = ss(0.35, 0.75, rib) * (np.abs(np.abs(x) - 0.44) < 0.28) * (z > 0.98) * (z < 1.44)
        c[k] = mix(c * (0.74 + 0.25 * mid + 0.30 * there)[:, None], (92, 82, 65), 0.45 * ss(0.30, 0.8, 0.5 * mid + 0.5 * big))[k]
        relief += k * 0.0018 * there
    k = kind == 'Seat'
    if k.any():
        c[k] = mix(c, (56, 38, 27), 0.45 * ss(0.45, 0.72, 0.5 * big + 0.5 * mid))[k]
        crease = np.abs(noise(p, 60, 16) - 0.5)
        c[k] = (c * (0.92 + 0.14 * noise(p, 500, 17) - 0.20 * ss(0.05, 0.0, crease))[:, None])[k]
        relief += k * (0.0004 * (noise(p, 500, 17) - 0.5) - 0.0005 * ss(0.05, 0.0, crease))
        pitch = 0.65 / 6
        t = pitch / 2 - np.abs((np.abs(x) - 0.040) % pitch - pitch / 2)      # pipes sewn side by side
        flat_ = np.abs(n[:, 0]) < 0.6
        groove(k & flat_, t, 0.0050, 0.0, 0.66, 0.9)
        relief += k * flat_ * 0.0070 * np.sqrt(np.clip(t / pitch * 2, 0, 1))
        c[k] = mix(c, (172, 130, 92), 0.25 * flat_ * ss(0.25, 0.5, t / pitch) * ss(0.35, 0.7, mid))[k]
    s = np.flatnonzero((part == 'palubka__cluster') & (n[:, 2] < -0.6))
    if len(s):
        q = np.full((len(s), 3), 19.0)
        for (X, Y, r), first, last, marks, hand in zip(((0.300, 1.400, 0.052), (0.440, 1.400, 0.052), (0.190, 1.400, 0.030)), (-130, -130, -60), (130, 130, 60), (9, 7, 5), (-130, -130, -20)):
            u, v = X - x[s], y[s] - Y                              # as the driver sees it, u to the left there
            u = -u
            e, t = np.hypot(u, v), np.degrees(np.arctan2(u, v))
            on = e < r * 1.05
            q[on & (e > r * 0.94)] = (112, 111, 106)
            step = (last - first) / (marks - 1)
            near = np.abs((t - first + step / 2) % step - step / 2) * np.radians(1) * e
            q[on & (t > first - 4) & (t < last + 4) & (e < r * 0.84) & (e > r * 0.58) & (near < r * 0.032)] = (208, 204, 186)
            half = step / 2
            near = np.abs((t - first + half / 2) % half - half / 2) * np.radians(1) * e
            q[on & (t > first - 2) & (t < last + 2) & (e < r * 0.84) & (e > r * 0.72) & (near < r * 0.020)] = (180, 176, 160)
            w = np.radians(hand)
            q[on & (np.abs(u * np.cos(w) - v * np.sin(w)) < r * 0.034) & (u * np.sin(w) + v * np.cos(w) > -r * 0.15) & (e < r * 0.76)] = (214, 206, 182)
            q[e < r * 0.09] = (84, 82, 76)
            q[on] = mix(q[on], (150, 154, 152), 0.13 * ss(0.0, r, (v - u)[on]))
        c[s] = q

    # ---- wheels: the tyre's sides and tread, rims with the white ring of the blackout, the nuts of the far discs
    r, a = np.hypot(y, z), np.arctan2(y, z)
    wheel = np.isin(frame, WHEELS)
    tyre = (kind == 'Rubber') & wheel
    off = np.where(frame == 'RWHEEL', np.where(x < 0, -0.135, 0.135), 0.0)
    if tyre.any():
        for ring in (0.290, 0.322, 0.428):
            groove(tyre, np.abs(r - ring), 0.0030, 0.0015, 0.6, 0.6)
        wall = tyre & (r < 0.445)
        c[wall] = mix(c, DUST, 0.20 * ss(0.32, 0.7, 0.5 * mid + 0.5 * big))[wall]
        words = softened(letters('PIRELLI  210-20'), 0.032, 0.0022)
        for turn in (0, np.pi):
            t = (a - turn - np.pi / 2 + np.pi) % (2 * np.pi) - np.pi
            t = np.where(x - off < 0, t, -t)                      # read from outside: ahead is on the left there
            w_ = 0.032 * words.shape[1] / words.shape[0]
            ink = writing(words, t * 0.390 + w_ / 2, r - 0.373, w_, 0.032) * wall * (level == 0)
            relief += 0.0012 * ink
            c = mix(c, (74, 71, 66), 0.55 * ink)
        tread = tyre & (level > 0) & (r >= 0.444)
        w = (a / (2 * np.pi) * 24 + np.where(x - off < 0, 0, 0.5) + np.abs(x - off) * 2.4) % 1
        c[tread] = np.where((np.abs(w - 0.5) > 0.20)[:, None], c * 0.40, mix(c, (92, 85, 75), 0.50 * ss(0.3, 0.65, 0.5 * mid + 0.5 * fine)))[tread]
        k = piece == 'lugs'
        c[k] = mix(c, (96, 88, 76), 0.55 * ss(0.3, 0.65, 0.5 * mid + 0.5 * fine))[k]
        c[tyre & (piece != 'lugs') & (level == 0) & (r > 0.444)] *= 0.60
    k = P & wheel
    if k.any():
        disc = k & (np.char.find(piece, 'disc') >= 0)
        far = disc & (level > 0)
        turn = np.abs((np.degrees(a) - 22.5 + 22.5) % 45 - 22.5) * np.radians(1) * r      # eight nuts
        c[far & (np.hypot(turn, r - 0.130) < 0.016)] = np.array(LIGHT) * 0.95
        turn = np.abs((np.degrees(a) + 54) % 72 - 36) * np.radians(1) * r                 # far off the five openings are painted
        c[far & (np.hypot(turn, r - 0.202) < np.where(frame == 'RWHEEL', 0.030, 0.020))] = (17, 16, 15)
        groove(disc, np.abs(r - 0.160), 0.0030, 0.002, 0.5)

    # ---- lamps, mirrors, glass
    k = kind == 'Lens'
    c[k] = mix(c * (0.85 + 0.2 * mid)[:, None], (70, 66, 56), 0.5 * ss(0.5, 0.8, 0.5 * mid + 0.5 * fine))[k]
    k = kind == 'Red'
    c[k] = mix(c * (0.8 + 0.3 * mid)[:, None], (190, 82, 66), 0.30 * ss(0.62, 0.8, fine))[k]

    # ---- dust: thrown up by the wheels, lying on what is flat
    low = np.where(fixed, ss(1.15, 0.45, y), 0.62)
    much = np.where(room, 0.28, 1.0) * np.where(gun, 0.55, 1.0) * np.where(np.isin(kind, ('Gun', 'Brass')), 0.7, 1.0) * np.where(np.isin(kind, ('Plate', 'Lens', 'Red', 'Dial')), 0.4, 1.0)
    amount = (0.05 + 0.44 * low * ss(0.10, 0.75, 0.5 * big + 0.5 * mid) + 0.16 * up * ss(0.30, 0.75, mid)) * much
    amount += 0.20 * np.where(fixed & ~room, ss(0.55, 0.0, np.abs(z - 2.100)) + ss(0.85, 0.2, np.abs(z + 1.400)), 0) * ss(1.1, 0.5, y) * ss(0.2, 0.7, mid)
    splash = ss(0.60, 0.74, 0.5 * noise(p, 45, 11) + 0.5 * fine) * low * much
    dust = np.clip(amount + 0.25 * splash, 0, 0.85) * (0.5 + 0.5 * np.clip(ao, 0, 1))
    c = mix(c, DUST * (0.86 + 0.25 * fine[:, None]), dust)
    c = mix(c, (74, 62, 46), 0.45 * (fixed & (n[:, 1] < -0.5) & ~room & (y < 1.05)))

    # ---- grime in the corners, light from above; the cab is deep: lift its light
    c = mix(c, np.array(DARK, float) * 0.45, 0.48 * ss(0.55, 0.10, ao))
    open_ = np.where(room, np.clip(ao * 1.2 + 0.18, 0, 1), ao)
    c *= ((0.34 + 0.66 * open_ ** 1.05) * (0.95 + 0.13 * ny))[:, None]
    gloss = np.clip(n @ np.array((-0.3, 0.85, 0.42)), 0, 1) ** 9 * ao
    c += (gloss * np.where(P & ~room, 9, 2))[:, None] * np.array((0.97, 0.99, 1.0))

    if keep is not None:
        # The highlight, dark as the picture has one of its own: strength and roughness by what the texel is of
        light, rough = np.full(len(p), 0.10), np.full(len(p), 0.75)
        for k_, l, r in (('Paint', 0.15, 0.62), ('Inside', 0.17, 0.55), ('Mount', 0.17, 0.55), ('Wood', 0.07, 0.80), ('Plank', 0.06, 0.82), ('Crate', 0.07, 0.80), ('Mesh', 0.20, 0.50), ('Gun', 0.42, 0.34), ('Brass', 0.50, 0.32), ('Rubber', 0.07, 0.72), ('Chassis', 0.10, 0.75), ('Rust', 0.06, 0.85),
                         ('Steel', 0.34, 0.45), ('Chrome', 0.55, 0.30), ('Black', 0.24, 0.42), ('Seat', 0.20, 0.55), ('Red', 0.40, 0.28), ('Lens', 0.60, 0.20), ('Dial', 0.45, 0.22),
                         ('Plate', 0.16, 0.55), ('Floor', 0.12, 0.65)):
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
        keep['light'] = np.repeat(light[:, None], 3, 1)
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
    metal = ~np.isin(kind, ('Rubber', 'Seat') + BOARDS)
    c = mix(c, rust * 0.80, np.where(metal, 0.72 * ss(0.42, 0.64, soft), 0.10))
    k = np.isin(kind, BOARDS)
    c[k] = mix(c * 0.95, (30, 28, 26), 0.6 * ss(0.35, 0.6, soft))[k]
    c = mix(c, (15, 14, 13), np.where(k, 0.4, 0.75) * ss(0.50, 0.68, 0.6 * noise(p, 6, 23) + 0.4 * mid))
    c = mix(c, (96, 92, 86), 0.34 * np.clip(n[:, 1], 0, 1) * ss(0.52, 0.75, 0.5 * mid + 0.5 * fine) * ao)
    return c
