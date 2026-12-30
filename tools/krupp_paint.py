"""What is painted where on the Krupp Protze (tools/build_krupp.py): dark grey paint, worn boards, leather, numbers and signs, dials, tyres, dust, wear.

Places are in metres in the game's axes (x right, y up, z ahead), in the lorry or about a moving part's own frame. Colours are 0 to 255. The picture has all its light
and dirt in it and is complete without the other two maps. `keep` gets what those are made of, for every texel: relief in metres (joints, rivets, grain, seams, what is
pressed into the sheet), the highlight's colour and its gloss.
"""
import numpy as np

import krupp_source as shape
from jeep_paint import askew, mix, writing
from opel_paint import softened
from surf import ss

PAINT, UNDER, LIGHT, DARK = (66, 69, 73), (96, 74, 58), (106, 111, 116), (36, 35, 33)
CANVAS, INSIDE, WOOD, DUST = (112, 108, 88), (84, 87, 86), (76, 76, 74), np.array((128.0, 113, 87))
BASE = {'Paint': PAINT, 'Canvas': CANVAS, 'Inside': INSIDE, 'Wood': WOOD, 'Rubber': (43, 41, 39), 'Steel': (62, 62, 62), 'Chassis': (45, 43, 40), 'Rust': (84, 56, 40),
        'Chrome': (134, 133, 128), 'Black': (33, 32, 32), 'Seat': (78, 55, 40), 'Leather': (92, 62, 40), 'Red': (112, 20, 15), 'Plate': (204, 201, 188), 'Dial': (20, 20, 21),
        'Lens': (188, 184, 160), 'Floor': (62, 61, 57)}
WHEELS = ('WHEEL', 'DRUM')
CAB = ('Line13', 'Loft02', 'Loft03', 'pedals', 'pedals1', 'pedals2', 'SWHEEL')
BED = ('Box01', 'Box03', 'Mesh01')
NUMBER = 'WH-306 452'


def company(u, v, r):
    """The sign of a motorised company of riflemen: a frame on two wheels, a stroke through it."""
    frame = np.abs(np.maximum(np.abs(u) / 1.25, np.abs(v - 0.15 * r) / 0.72) - 0.72 * r) < 0.085 * r
    wheels = np.abs(np.hypot(np.abs(u) - 0.55 * r, v + 0.62 * r) - 0.16 * r) < 0.07 * r
    return frame | wheels | (np.abs(v - 0.15 * r - 0.55 * u) < 0.06 * r) & (np.abs(u) < 0.86 * r)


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
    P, W, cloth, room = kind == 'Paint', kind == 'Wood', kind == 'Canvas', np.isin(frame, CAB) | np.isin(kind, ('Inside', 'Floor')) | (piece == 'cushions') | (piece == 'rests')
    irons = (kind == 'Steel') & (np.isin(frame, BED) & ~np.isin(piece, ('spade', 'axe')) | np.isin(piece, ('stepR', 'stepL', 'steprimR', 'steprimL', 'straps', 'bows')))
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

    # ---- the paint, uneven; boards with their grain, bare where men sit, climb and load
    c[out] = (c * (0.88 + 0.14 * big + 0.12 * mid)[:, None])[out]
    f = noise(p * (0.9, 0.7, 1.1) + 5, 2.1, 40)
    c = np.where((P & ~room)[:, None], mix(c, (78, 79, 78), 0.40 * ss(0.48, 0.64, f)), c)      # greyer and bluer in places
    row = (shape.TOP - 6 - shape.SEAM) / 5e3
    seam = shape.SEAM / 1e3
    if W.any():
        far = np.isin(piece, ('sides', 'front', 'cornerR', 'cornerL')) & (level > 0) & (y > seam - 0.002)
        lie = np.where((np.abs(n[:, 2]) > 0.6)[:, None], p * (0.10, 1, 1), p * (1, 1, 0.10))
        grain = noise(lie + 3, 220, 8)
        c[W] = (c * (0.80 + 0.34 * grain)[:, None])[W]
        bare = np.array((124.0, 108, 86)) * (0.60 + 0.58 * grain)[:, None]
        inner = (np.abs(x) < 1.044) & (z > -2.805) & (z < -0.022)
        trodden = np.where(np.isin(piece, ('floor', 'helve')), 0.80, 0.0) + 0.30 * inner * np.isin(piece, ('sides', 'front', 'boards', 'cornerR', 'cornerL', 'locker'))
        worn = ss(0.62, 0.42, 0.55 * mid + 0.45 * noise(lie, 40, 9)) * np.clip(trodden + 0.12 + 0.8 * ss(5, 0.5, mm) + 0.3 * ss(0.05, 0.0, shape.TOP / 1e3 - y), 0, 1)
        c[W] = mix(c, bare, 0.85 * worn)[W]
        relief += W * (0.0007 * (grain - 0.5) + 0.0004 * (noise(lie + 7, 70, 10) - 0.5))
        floor = part == 'Box01__floor'
        gap = np.where(floor, 0.0825 - np.abs((x + 0.66) % 0.165 - 0.0825), 9.0)
        gap = np.where(far, row / 2 - np.abs((y - seam) % row - row / 2), gap)
        third = (shape.GATE_Y[1] - shape.GATE_Y[0] - 10) / 3e3
        gap = np.where((piece == 'boards') & (level > 0), third / 2 - np.abs((y - shape.GATE_Y[0] / 1e3 - 0.005) % third - third / 2), gap)
        low = np.isin(piece, ('lower',)) | np.isin(piece, ('cornerR', 'cornerL', 'front')) & (y < seam)
        gap = np.where(low, np.minimum(np.abs(y - 0.968), 9), gap)
        gap = np.where(piece == 'locker', 0.225 - np.abs((z + 0.04) % 0.45 - 0.225) + 0 * y, gap)
        groove(W, gap, np.where(far | (level > 0), 0.0060, 0.0030), 0.003, 0.88, 0.45)
        nail = floor & (np.hypot(np.abs((z + 0.02) % 0.46 - 0.23), np.abs(np.abs((x + 0.66) % 0.165 - 0.0825) - 0.050)) < 0.0045)
        c[nail] = (48, 40, 33)
        relief -= 0.0006 * nail
    c = mix(c, (17, 16, 14), 0.9 * (np.char.find(piece, 'joints') >= 0) * (kind == 'Black'))

    # ---- heads of bolts and rivets along the irons; the normal map makes them stand out
    k = part == 'Box01__posts'
    rowed = np.abs((y - seam) % row - row / 2)
    ends = np.min([np.abs(z - q / 1e3) for q in shape.POSTS], 0)
    rivets(k & side & (y > seam), np.hypot(rowed, ends), 0.0095)
    rivets(k & side & (y < seam), np.hypot(np.minimum(np.abs(y - 0.800), np.abs(y - 1.020)), ends), 0.0095)
    rivets(k & (np.abs(n[:, 2]) > 0.75) & (np.abs(x) > 1.0), np.hypot(rowed, np.abs(x) - 1.042), 0.0095)
    rivets(k & (n[:, 2] > 0.75) & (np.abs(x) < 0.6), np.hypot(rowed, np.min([np.abs(x - q) for q in (-0.52, 0, 0.52)], 0)), 0.0095)
    rivets((piece == 'sill') & (n[:, 2] < -0.7), np.hypot((x % 0.30) - 0.15, y - 0.773), 0.0095)
    rivets(np.char.startswith(piece, 'arch') & (n[:, 1] > 0.6), np.hypot((z % 0.24) - 0.12, np.abs(x) - 1.076), 0.007)
    rivets(np.char.startswith(piece, 'rail') & side, np.hypot((z % 0.30) - 0.15, np.abs(y - 0.60) - 0.034), 0.0085)

    # ---- canvas and straps
    cloth = kind == 'Canvas'
    if cloth.any():
        q = c * (0.84 + 0.08 * grit + 0.12 * mid + 0.14 * big)[:, None]
        turn = np.arctan2(y - np.where(frame == 'telo', 1.52, 1.636), z - np.where(frame == 'telo', 0.088, -0.092))
        # rolled up tight: short creases running round the roll, drawn together at the straps, and the last lap's edge along it
        round_ = np.stack((np.cos(turn), np.sin(turn)), 1)
        wind = noise(np.stack((x + 0.05 * round_[:, 0], round_[:, 0] * 0.09, round_[:, 1] * 0.09), 1), 21, 52)
        ties = np.where(part == 'Box01__roll', 0.620, 0.460)
        to = np.minimum(np.abs(x), np.abs(np.abs(x) - ties))
        pinch = ss(0.13, 0.03, to) * (0.5 + 0.5 * np.sin(turn * 11 + 5 * noise(p, 9, 56)))
        lap = np.abs((turn - 0.9 + 0.25 * noise(np.stack((x, x * 0, x * 0), 1), 5, 57) + np.pi) % (2 * np.pi) - np.pi) * 0.057
        q = np.array(CANVAS, float) * (0.84 + 0.14 * grit + 0.14 * noise(p, 60, 58))[:, None]
        q = mix(q, (84, 88, 70), 0.35 * ss(0.45, 0.65, noise(p, 5, 55)))          # greener where the sun has not bleached it
        q = mix(q, (52, 48, 37), 0.50 * ss(0.46, 0.30, wind) + 0.45 * pinch + 0.20 * ss(0.5, 0.75, noise(p, 9, 53)))
        q = mix(q, (30, 28, 22), 0.80 * ss(0.011, 0.003, lap))
        c[cloth] = q[cloth]
        relief += cloth * (0.0035 * wind - 0.0040 * pinch + 0.0004 * (grit - 0.5) + 0.0030 * ss(0.004, 0.010, lap))

    # ---- cowl and bonnet: joints, screws, what is pressed into the sheet
    skin, bonnet = part == 'telo__skin', part == 'telo__bonnet'
    if (skin | bonnet).any():
        groove((skin | bonnet) & (level > 0), np.abs(z - 1.400), 0.0050, 0.002, 0.7)
        rivets(skin & (level < 2), np.hypot(np.where(side, (y % 0.085) - 0.0425, (x % 0.085) - 0.0425), z - 1.112), 0.0050)
        groove(bonnet & (level > 0) & ~side, np.abs(x), 0.0040, 0.002, 0.6)
        line = np.interp(z, (1.406, 2.290), (1.000, 0.772))
        groove(bonnet & side, np.abs(y - line + 0.008), np.where(level > 0, 0.0060, 0.0040), 0.002, 0.75)
        cap = skin & (n[:, 1] > 0.3)                             # the filler's lid in front of the windscreen
        r = np.hypot((x - 0.0) * 0.85, (z - 1.240) * 1.05)
        groove(cap, np.abs(r - 0.085), 0.0032, 0.002, 0.65)
        relief += cap * 0.003 * ss(0.085, 0.078, r)
    for fr in ('sideR', 'sideL'):
        k = part == 'telo__' + fr
        rivets(k & (n[:, 0] * x > 0), np.hypot((z % 0.11) - 0.055, y - 0.590), 0.0055)
    k = np.char.endswith(part, '__wing')
    if k.any():                                                 # the rolled edge, the fold where skirt meets crown
        relief += k * 0.0020 * ss(0.020, 0.006, np.abs(np.abs(x) - 1.085)) * (np.abs(n[:, 0]) < 0.75)
        rivets(k & (level < 2) & (n[:, 1] > 0.2), np.hypot((z % 0.13) - 0.065, np.abs(x) - 0.748), 0.0060)
    k = np.char.startswith(part, 'Line05__guard')
    rivets(k & (level < 2), np.hypot(np.degrees(np.arctan2(y - 0.715, z - 0.363)) % 15 * 0.0086 - 0.0645, np.abs(x) - 0.785), 0.0060)
    k = part == 'telo__tank'
    groove(k, np.abs(np.abs(z + 0.11) - 0.205), 0.0030, 0.002, 0.6)
    k = part == 'telo__toolbox'
    groove(k & side, np.abs(y - 0.665), 0.0030, 0.002, 0.7)
    k = np.char.startswith(part, 'Line05__step') & ~np.char.startswith(piece, 'steprim')
    if k.any():                                                 # chequered plate
        u, v = (x + z) / 0.021, (x - z) / 0.021
        lug = ((np.floor(u) + np.floor(v)) % 2 == 0) & (np.abs(u % 1 - 0.5) < 0.42) & (np.abs(v % 1 - 0.5) < 0.24)
        c[k] = mix(c * 0.80, (112, 112, 110), 0.62 * lug * ss(0.25, 0.6, mid))[k]
        relief += k * 0.0012 * lug

    # ---- the grille: far off its slats are painted
    face = np.isin(part, ('Object01__face', 'Object01__dark')) & (n[:, 2] > 0.6) & (level > 0)
    if face.any():
        on = np.zeros(len(p), bool)
        shape.cs._STATE.setdefault('corner', 3)             # (nothing has been built when only the paint is made again)
        F = shape.outline(shape.SLOTS)
        F = np.array(F) / 1e3
        k = np.flatnonzero(face)
        u, v = np.abs(x[k]), y[k]
        hit = np.zeros(len(k), bool)
        for (x0, y0), (x1, y1) in zip(F, np.roll(F, -1, 0)):
            hit ^= ((y0 > v) != (y1 > v)) & (u < (x1 - x0) * (v - y0) / (y1 - y0 + 1e-12) + x0)
        on[k] = hit
        step = (shape.SLOT_YS[1] - shape.SLOT_YS[0]) / 1e3
        t = ((y - shape.SLOT_YS[0] / 1e3 + 0.012) / step) % 1
        q = mix(np.array(PAINT, float) * (0.75 + 0.45 * t + 0.1 * mid)[:, None], (14, 13, 13), 0.95 * np.maximum(ss(0.24, 0.10, t), ss(0.88, 0.98, t)))
        c[on] = q[on]
    k = part == 'Object01__boss'
    groove(k, np.abs(np.hypot(x, y - shape.BOSS_Y / 1e3) - 0.055), 0.0030, 0.0015, 0.6)

    # ---- light and rain on the paint
    sky = up ** 1.6 * (0.75 + 0.5 * big)
    o = out & ~room
    c[o] = mix(c, LIGHT, 0.20 * sky)[o]
    steep = ss(0.60, 0.30, np.abs(n[:, 1])) * fixed
    c[o] = mix(c, DARK, 0.36 * ss(0.56, 0.86, run) * steep)[o]
    c[o] = mix(c, LIGHT, 0.14 * ss(0.60, 0.85, noise(p * (1, 0.10, 1), 40, 5)) * steep)[o]

    # ---- the army's number, black on white, in front and behind; the company's sign
    fade = 0.93 - 0.55 * ss(0.58, 0.78, 0.6 * mid + 0.4 * fine)

    def words(s, what, u, v, tall, tone, wide=None):
        """`what` with its middle at u, v = 0, `tall` metres high."""
        im = softened(letters(what), tall, 0.0018)
        wide = wide or tall * im.shape[1] / im.shape[0]
        c[s] = mix(c[s], tone, fade[s] * writing(im, u + wide / 2, v + tall / 2, wide, tall))
    ink = (24, 23, 22)
    for name, sign, X, Y, w, h_ in (('Mesh03__plate', 1, 0.0, 0.618, 0.262, 0.058), ('Box01__plate', -1, shape.PLATE[0] / 1e3, shape.PLATE[1] / 1e3, 0.160, 0.104)):
        s = np.flatnonzero((part == name) & (n[:, 2] * sign > 0.6))
        if len(s):
            u, v = (X - x[s]) * sign, y[s] - Y                    # to the reader's right
            if sign > 0:
                words(s, NUMBER, u, v, 0.070, ink, 0.462)
            else:
                words(s, NUMBER[:2], u, v - 0.047, 0.072, ink)
                words(s, NUMBER[3:], u, v + 0.047, 0.072, ink, 0.270)
            edge = np.minimum(w - np.abs(u), h_ - np.abs(v))
            c[s] = mix(c[s], ink, 0.85 * fade[s] * (np.abs(edge - 0.007) < 0.0022))
    white = np.array((196, 196, 188.0))
    s = np.flatnonzero((part == 'Box01__cornerR') & (n[:, 2] < -0.6))
    if len(s):
        c[s] = mix(c[s], white, fade[s] * company(x[s] - 0.84, y[s] - 1.235, 0.075))
        words(s, '6', x[s] - 0.96, y[s] - 1.235, 0.072, white)
    s = np.flatnonzero((part == 'Blatnik01__wing') & (n[:, 2] > 0.25))
    if len(s):
        c[s] = mix(c[s], white, fade[s] * company(-(x[s] - 0.935), (y[s] - 0.830) * 1.05, 0.060))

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
    c[use] = mix(c, (98, 60, 40), 0.50 * rust)[use]
    relief -= use * 0.00025 * np.clip(chip + spot, 0, 1)
    metal = use * ss(0.74, 0.84, 0.40 * mid + 0.35 * fine + 0.25 * grit + 0.22 * ss(2.5, 0.3, mm)) * ss(3.0, 0.4, mm)        # bare steel, on the sharpest edges only
    c = mix(c, (126, 125, 120), 0.60 * metal)
    for k_, to, much in (('Steel', (118, 116, 110), 0.50), ('Black', (92, 89, 84), 0.40), ('Seat', (132, 98, 72), 0.45), ('Leather', (138, 100, 68), 0.45), ('Chassis', (84, 62, 45), 0.35)):
        k = (kind == k_) & ~irons
        c[k] = (c * (0.86 + 0.16 * mid + 0.10 * fine)[:, None])[k]
        c[k] = mix(c, to, much * ss(3.6, 0.4, mm) * ss(0.25, 0.6, mid))[k]
    k = kind == 'Chrome'
    c[k] = mix(c, (92, 66, 46), 0.45 * ss(0.58, 0.72, 0.5 * mid + 0.5 * fine))[k]
    k = np.isin(kind, ('Chassis', 'Rust'))
    c[k] = mix(c, (96, 62, 42), 0.42 * ss(0.45, 0.72, 0.6 * mid + 0.4 * fine))[k]
    relief += k * 0.0005 * (fine - 0.5)

    # ---- inside the cab: painted sheet, worn by hands and boots; leather; the floor of ribbed rubber
    k = kind == 'Inside'
    if k.any():
        c[k] = (c * (0.88 + 0.12 * mid + 0.08 * big)[:, None])[k]
        c[k] = mix(c, (58, 53, 45), 0.45 * ss(0.50, 0.78, 0.6 * mid + 0.4 * big) * ss(1.5, 0.7, y))[k]
        c[k] = mix(c, UNDER, 0.55 * ss(0.60, 0.70, 0.45 * mid + 0.35 * fine + 0.2 * ss(5, 0.5, mm)))[k]
        dash = part == 'Line13__dash'
        rivets(dash & (n[:, 2] < -0.6), np.hypot(np.abs(x) - 0.715, np.abs(y - 1.292) - 0.095), 0.0060)
        r = np.maximum(np.abs(x + 0.01) - 0.245, np.abs(y - 1.288) - 0.094)      # the panel with the dials is let in
        groove(dash, np.abs(r), 0.0028, 0.0015, 0.7)
        r = np.maximum(np.abs(x - 0.515) - 0.165, np.abs(y - 1.262) - 0.068)     # the box in front of the passenger
        groove(dash, np.abs(r), 0.0028, 0.0015, 0.7)
        rivets((part == 'telo__firewall') & (n[:, 2] < 0), np.hypot((x % 0.16) - 0.08, y - 0.86), 0.0070)
    k = part == 'telo__floor'
    if k.any():
        rib = 0.5 + 0.5 * np.cos(x * 2 * np.pi / 0.026)
        there = ss(0.35, 0.75, rib) * (np.abs(np.abs(x) - 0.45) < 0.27) * (z > 0.66)
        c[k] = mix(c * (0.74 + 0.25 * mid + 0.30 * there)[:, None], (92, 82, 65), 0.45 * ss(0.30, 0.8, 0.5 * mid + 0.5 * big))[k]
        relief += k * 0.0018 * there
    k = np.isin(kind, ('Seat', 'Leather'))
    if k.any():
        c[k] = mix(c, (44, 31, 24), 0.45 * ss(0.45, 0.72, 0.5 * big + 0.5 * mid))[k]
        crease = np.abs(noise(p, 60, 16) - 0.5)
        c[k] = (c * (0.92 + 0.14 * noise(p, 500, 17) - 0.20 * ss(0.05, 0.0, crease))[:, None])[k]
        relief += k * (0.0004 * (noise(p, 500, 17) - 0.5) - 0.0005 * ss(0.05, 0.0, crease))
        k = kind == 'Seat'
        cab_ = frame == 'telo'
        along = np.where(cab_, x, z)
        pitch = np.where(cab_, 0.098, 0.170)
        t = pitch / 2 - np.abs(along % pitch - pitch / 2)          # pipes sewn side by side
        flat_ = np.where(cab_, np.abs(n[:, 0]) < 0.6, np.abs(n[:, 2]) < 0.6)
        groove(k & flat_, t, 0.0042, 0.0, 0.62, 0.9)
        relief += k * flat_ * 0.0060 * np.sqrt(np.clip(t / pitch * 2, 0, 1))
        c[k] = mix(c, (146, 112, 84), 0.22 * flat_ * ss(0.25, 0.5, t / pitch) * ss(0.35, 0.7, mid))[k]
    s = np.flatnonzero((part == 'Line13__dials') & (n[:, 2] < -0.6))
    if len(s):
        q = np.full((len(s), 3), 19.0)
        for (X, Y, r), first, last, marks, hand in zip([[v / 1e3 for v in d_] for d_ in shape.DIALS], (-130, -60, -60, -130), (130, 60, 60, 130), (9, 5, 5, 7), (-130, -38, 24, -80)):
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
    k = part == 'Line13__data'
    if k.any():
        lines = (np.abs((y - 1.225) % 0.011 - 0.0055) < 0.0018) & (noise(np.stack((x, np.floor((y - 1.225) / 0.011), 0 * x), 1) * (1, 3.7, 1), 90, 71) > 0.42) & (np.abs(y - 1.26) < 0.033)
        c[k] = mix(np.array((150, 148, 138.0)) * (0.80 + 0.25 * mid)[:, None], (30, 30, 30), 0.85 * lines)[k]

    # ---- wheels: the tyre's sides and tread, rims, the studs of the far discs
    r, a = np.hypot(y, z), np.arctan2(y, z)
    k = (kind == 'Rubber') & (frame == 'WHEEL')
    if k.any():
        for ring in (0.252, 0.285, 0.398):
            groove(k, np.abs(r - ring), 0.0030, 0.0015, 0.6, 0.6)
        wall = k & (r < 0.425)
        c[wall] = mix(c, DUST, 0.20 * ss(0.32, 0.7, 0.5 * mid + 0.5 * big))[wall]
        words = softened(letters('CONTINENTAL  210-18'), 0.030, 0.0022)
        for turn in (0, np.pi):
            t = (a - turn - np.pi / 2 + np.pi) % (2 * np.pi) - np.pi
            t = np.where(x < 0, t, -t)                            # read from outside: ahead is on the left there
            w_ = 0.030 * words.shape[1] / words.shape[0]
            ink = writing(words, t * 0.355 + w_ / 2, r - 0.340, w_, 0.030) * wall * (level == 0)
            relief += 0.0012 * ink
            c = mix(c, (74, 71, 66), 0.55 * ink)
        tread = k & (level > 0) & (r >= 0.424)
        w = (a / (2 * np.pi) * 22 + np.where(x < 0, 0, 0.5) + np.abs(x) * 2.4) % 1
        c[tread] = np.where((np.abs(w - 0.5) > 0.20)[:, None], c * 0.40, mix(c, (92, 85, 75), 0.50 * ss(0.3, 0.65, 0.5 * mid + 0.5 * fine)))[tread]
        k = piece == 'lugs'
        c[k] = mix(c, (96, 88, 76), 0.55 * ss(0.3, 0.65, 0.5 * mid + 0.5 * fine))[k]
        c[(part == 'WHEEL__tire') & (level == 0) & (r > 0.438)] *= 0.60
    k = P & (frame == 'WHEEL')
    if k.any():
        far = k & (level > 0) & (piece == 'disc')
        turn = np.abs((np.degrees(a) - 15 + 30) % 60 - 30) * np.radians(1) * r      # six nuts
        c[far & (np.hypot(turn, r - 0.124) < 0.016)] = np.array(LIGHT) * 0.95
        c[far & (level > 1) & (r < 0.075)] = np.array(LIGHT) * 0.75
        groove(k & (piece == 'disc'), np.abs(r - 0.171), 0.0030, 0.002, 0.5)
        groove(k & (piece == 'disc') & (level > 0), np.abs(r - 0.212), 0.0060, 0.002, 0.6)

    # ---- lamps, mirrors, glass
    k = kind == 'Lens'
    c[k] = mix(c * (0.85 + 0.2 * mid)[:, None], (70, 66, 56), 0.5 * ss(0.5, 0.8, 0.5 * mid + 0.5 * fine))[k]
    k = np.char.startswith(part, 'Object01__lens')
    if k.any():                                                 # pressed glass with ribs, the bulb's shade in its middle
        u, v = np.abs(x) - shape.LAMP[0] / 1e3, y - shape.LAMP[1] / 1e3
        r, rib = np.hypot(u, v), 0.5 + 0.5 * np.cos(u * 2 * np.pi / 0.0105)
        q = c * (0.70 + 0.38 * rib + 0.10 * ss(-0.1, 0.1, v))[:, None]
        q = mix(q, (92, 94, 92), 0.55 * ss(0.030, 0.016, np.abs(r - 0.030)) + 0.60 * ss(0.088, 0.108, r))
        c[k] = q[k]
        relief += k * 0.0010 * rib
    k = np.char.startswith(part, 'Box07__glass')
    c[k] = np.stack((92 + 330 * (y[k] - 1.51), 98 + 350 * (y[k] - 1.51), 104 + 370 * (y[k] - 1.51)), 1)
    k = kind == 'Red'
    c[k] = mix(c * (0.8 + 0.3 * mid)[:, None], (190, 82, 66), 0.30 * ss(0.62, 0.8, fine))[k]

    # ---- dust: thrown up by the wheels, lying on what is flat
    low = np.where(fixed, ss(1.15, 0.45, y), 0.62)
    much = np.where(room, 0.28, 1.0) * np.where(np.isin(kind, ('Plate', 'Lens', 'Red', 'Dial')), 0.4, 1.0) * np.where(cloth, 0.5, 1.0)
    amount = (0.05 + 0.44 * low * ss(0.10, 0.75, 0.5 * big + 0.5 * mid) + 0.16 * up * ss(0.30, 0.75, mid)) * much
    amount += 0.20 * np.where(fixed & ~room & ~cloth, ss(0.55, 0.0, np.abs(z - 1.775)) + ss(0.85, 0.2, np.abs(z + 1.39)), 0) * ss(1.1, 0.5, y) * ss(0.2, 0.7, mid)
    splash = ss(0.60, 0.74, 0.5 * noise(p, 45, 11) + 0.5 * fine) * low * much
    dust = np.clip(amount + 0.25 * splash, 0, 0.85) * (0.5 + 0.5 * np.clip(ao, 0, 1))
    c = mix(c, DUST * (0.86 + 0.25 * fine[:, None]), dust)
    c = mix(c, (50, 45, 38), 0.45 * (fixed & (n[:, 1] < -0.5) & ~room & (y < 1.05)))

    # ---- grime in the corners, light from above; the cab is deep: lift its light
    c = mix(c, np.array(DARK, float) * 0.45, 0.48 * ss(0.55, 0.10, ao))
    open_ = np.where(room, np.clip(ao * 1.2 + 0.18, 0, 1), ao)
    c *= ((0.34 + 0.66 * open_ ** 1.05) * (0.95 + 0.13 * ny))[:, None]
    gloss = np.clip(n @ np.array((-0.3, 0.85, 0.42)), 0, 1) ** 9 * ao
    c += (gloss * np.where(P & ~room, 9, 2))[:, None] * np.array((0.97, 0.99, 1.0))

    if keep is not None:
        # The highlight, dark as the picture has one of its own: strength and roughness by what the texel is of
        light, rough = np.full(len(p), 0.10), np.full(len(p), 0.75)
        for k_, l, r in (('Paint', 0.15, 0.62), ('Inside', 0.17, 0.55), ('Wood', 0.07, 0.80), ('Canvas', 0.045, 0.90), ('Rubber', 0.07, 0.72), ('Chassis', 0.10, 0.75), ('Rust', 0.06, 0.85),
                         ('Steel', 0.34, 0.45), ('Chrome', 0.55, 0.30), ('Black', 0.24, 0.42), ('Seat', 0.20, 0.55), ('Leather', 0.18, 0.55), ('Red', 0.40, 0.28), ('Lens', 0.60, 0.20), ('Dial', 0.45, 0.22),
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
    metal = ~np.isin(kind, ('Canvas', 'Rubber', 'Seat', 'Wood', 'Leather'))
    c = mix(c, rust * 0.80, np.where(metal, 0.72 * ss(0.42, 0.64, soft), 0.10))
    k = kind == 'Wood'
    c[k] = mix(c * 0.95, (30, 28, 26), 0.6 * ss(0.35, 0.6, soft))[k]
    c = mix(c, (15, 14, 13), np.where(k, 0.4, 0.75) * ss(0.50, 0.68, 0.6 * noise(p, 6, 23) + 0.4 * mid))
    c = mix(c, (96, 92, 86), 0.34 * np.clip(n[:, 1], 0, 1) * ss(0.52, 0.75, 0.5 * mid + 0.5 * fine) * ao)
    return c
