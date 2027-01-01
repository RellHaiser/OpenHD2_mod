"""What is painted where on the Sd.Kfz. 251 (tools/build_sdkfz251.py): grey for Europe, sand with green and brown clouds for Africa; crosses, signs, plates, wheels, dust, wear, fire.

Places are in metres in the game's axes (x right, y up, z ahead), in the car or about a moving part's own frame. Colours are 0 to 255. The game has no light of its own
for gloss or dirt, so all of it is in the texture.
"""
import numpy as np

import sdkfz251_source as shape
from insignia import africa_corps, dabbed
from jeep_paint import Look, askew, mix, writing
from opel_paint import cross, softened
from surf import ss
from tiger_paint import shining

GREY = Look(paint=(66, 69, 72), camo=(), under=(96, 74, 58), light=(106, 111, 115), dark=(35, 34, 32), canvas=(132, 122, 96), inside=(92, 89, 80), dust=(124.0, 109, 84), dusty=0.70,
            number='WH-1034827', emblem='helmet', wood=(120, 96, 64), lens=(190, 187, 166), text=(196, 196, 188))
SAND = Look(paint=(166, 141, 97), camo=((98, 97, 62), (116, 77, 52)), under=(80, 79, 76), light=(198, 175, 132), dark=(92, 75, 50), canvas=(150, 134, 100), inside=(152, 130, 92),
            dust=(168.0, 145, 105), dusty=1.0, number='WH-971364', emblem='palm', wood=(132, 107, 72), lens=(188, 183, 156), text=(44, 40, 34))
LOOKS = {'e': GREY, 'd': SAND}

BASE = {'Rubber': (43, 41, 39), 'Steel': (66, 66, 65), 'Chassis': (46, 43, 40), 'Black': (22, 21, 20), 'Seat': (52, 48, 43), 'Red': (112, 20, 15), 'Plate': (204, 201, 188), 'Leather': (92, 62, 39),
        'Dial': (26, 27, 28), 'Can': (74, 78, 66), 'Wool': (92, 86, 72), 'Rope': (150, 128, 88)}
WHEELS = ('FWHEEL', 'WHEELO', 'WHEELI', 'SPROCKET', 'SPARE')


def helmet(u, v, r):
    """A steel helmet seen from the side, about as wide as 2 r."""
    u, v = u / r, v / r
    dome = (np.hypot(u / 0.72, (v - 0.02) / 0.62) < 1) & (v > 0.02)
    skirt = (v <= 0.06) & (v > -0.34 + 0.16 * (u + 0.7)) & (np.abs(u + 0.02) < 0.76 - 0.25 * np.clip(v, -1, 0))
    visor = (u > 0.60) & (u < 1.0) & (np.abs(v + 0.10 + 0.30 * (u - 0.6)) < 0.09)
    return dome | skirt | visor


def tactical(u, v, r):
    """The sign of the armoured infantry: a white bar with arms on a dark square."""
    u, v = np.abs(u) / r, v / r
    return ((u < 0.13) & (np.abs(v) < 0.72)) | ((u < 0.52) & (np.abs(v - 0.60) < 0.12)) | ((u < 0.34) & (np.abs(v - 0.16) < 0.11))


def painted(p, n, ids, names, ao, d, noise, letters, look, keep=None):
    noise = askew(noise)
    part = np.array([x[0] for x in names])[ids].astype(str)
    kind = np.array([x[1] for x in names])[ids]
    level = np.array([x[2] for x in names])[ids]
    frame = np.char.partition(part, '__')[:, 0]
    piece = np.char.partition(part, '__')[:, 2]
    wheel = np.isin(frame, WHEELS)
    fixed = ~wheel
    x, y, z = p.T
    mm = d * 1e3
    big, mid, fine, grit = noise(p, 2.6, 0), noise(p, 18, 1), noise(p, 100, 2), noise(p, 480, 3)
    run = noise(p * (1, 0.07, 1), 52, 4)                       # what rain leaves on standing plates
    c = np.zeros((len(p), 3))
    relief, slot, worn_, metal, soot, wet = (np.zeros(len(p)) for _ in range(6))           # metres; dark openings, rubbed and bare places, soot, grease: 0 to 1
    for k, v in dict(BASE, Paint=look.paint, Wheel=look.paint, Inside=look.inside, Wood=look.wood, Canvas=look.canvas, Lens=look.lens).items():
        c[kind == k] = v
    up = np.clip(n[:, 1], 0, 1)
    P = np.isin(kind, ('Paint', 'Wheel'))
    room = np.isin(kind, ('Inside', 'Seat', 'Dial', 'Can', 'Wool')) | (frame == 'FLOOR') | np.isin(piece, ('extinguisher', 'extfit', 'straps', 'cantops', 'radiofit', 'wallfit')) | (piece == 'bar')

    # ---- the paint and its camouflage
    tint = P | (kind == 'Inside')
    c[tint] = (c * (0.89 + 0.13 * big + 0.10 * mid)[:, None])[tint]
    for i, tone in enumerate(look.camo):                       # sprayed on in broad, soft bands that lean
        lie = np.stack((x * 0.9, y * 0.55 + z * 0.22, z * 0.95 - y * 0.35), 1)
        f = noise(lie + 11.7 * i, 2.1, 40 + i) + 0.10 * (noise(p, 9, 44 + i) - 0.5) + 0.04 * (fine - 0.5)
        k = ss((0.530, 0.590)[i], (0.605, 0.650)[i], f) * np.where(wheel, 0.0, 1.0) * (kind == 'Paint')
        c = mix(c, np.array(tone, float) * (0.92 + 0.16 * mid)[:, None], 0.88 * k)
    # ---- an older coat that shows through on the grey car
    if not look.camo:
        k = ss(0.56, 0.70, noise(np.stack((x, y * 0.5 + z * 0.12, z), 1), 3.6, 61)) * (kind == 'Paint') * fixed
        c = mix(c, np.array(look.light, float) * 0.86, 0.30 * k)
        k = ss(0.56, 0.70, noise(np.stack((x, y * 0.4 - z * 0.1, z), 1), 3.1, 62)) * (kind == 'Paint') * fixed
        c = mix(c, np.array(look.dark, float) * 1.15, 0.34 * k)
    out = P & ~room
    sky = up ** 1.6 * (0.75 + 0.5 * big)
    c[out] = mix(c, look.light, 0.20 * sky)[out]
    steep = ss(0.75, 0.40, np.abs(n[:, 1])) * fixed
    c[out] = mix(c, look.dark, 0.36 * ss(0.54, 0.84, run) * steep)[out]
    c[out] = mix(c, look.light, 0.18 * ss(0.60, 0.85, noise(p * (1, 0.09, 1), 40, 5)) * steep)[out]

    # ---- wood, canvas, rope
    k = kind == 'Wood'
    if k.any():
        grain = noise(p * (1, 1, 0.07) + 3, 220, 8)
        worn = ss(0.62, 0.42, 0.55 * mid + 0.45 * noise(p * (1, 1, 0.1), 40, 9)) * up
        c[k] = mix(c * (0.78 + 0.36 * grain)[:, None], np.array((140.0, 120, 92)) * (0.62 + 0.55 * grain)[:, None], 0.55 * worn)[k]
        relief += k * 0.0006 * grain
    k = kind == 'Canvas'
    if k.any():
        lie = np.stack((x * 0.14, y, z), 1)
        q = c * (0.82 + 0.10 * grit + 0.12 * mid + 0.12 * big)[:, None]
        q = mix(q, np.array(look.canvas) * 0.38, 0.55 * ss(0.045, 0.008, np.abs(noise(lie, 30, 57) - 0.5)))
        q = mix(q, np.minimum(np.array(look.canvas) * 1.18, 235), 0.28 * ss(0.58, 0.72, noise(lie, 30, 57)))
        relief += k * 0.0035 * (noise(lie, 30, 57) - ss(0.045, 0.008, np.abs(noise(lie, 30, 57) - 0.5)) * 0.3)
        end = np.abs(n[:, 0]) > 0.75                            # the roll's ends show its layers
        r_ = np.hypot(y - np.where(end, 1.396, 0), z - 1.128)
        q[end] = (np.array(look.canvas) * (0.55 + 0.45 * ss(0.25, 0.75, 0.5 + 0.5 * np.cos((r_ + 0.004 * np.arctan2(y - 1.396, z - 1.128)) * 2 * np.pi / 0.013)))[:, None])[end]
        c[k] = q[k]
    k = kind == 'Rope'
    c[k] = (c * (0.62 + 0.45 * ss(0.2, 0.8, 0.5 + 0.5 * np.sin((x * 0.5 + y + z) * 2 * np.pi / 0.011)) + 0.12 * mid)[:, None])[k]
    relief += k * 0.0006 * np.sin((x * 0.5 + y + z) * 2 * np.pi / 0.011)

    # ---- crosses, signs, words
    fade = 0.93 - 0.55 * ss(0.58, 0.76, 0.6 * mid + 0.4 * fine)
    white, black = np.array((206, 202, 190.0)), np.array((28, 28, 29.0))

    def put(s, colour, k):
        c[s] = mix(c[s], colour, k)

    def crossed(s, u, v, r):
        q = cross(u, v, r)
        put(s, white, fade[s] * (q == 1))
        put(s, black, fade[s] * (q == 2))
    s = np.flatnonzero(np.isin(part, ('telo__sideR', 'telo__sideL', 'telo__bolts')) & (n[:, 0] * x > 0.3) & (y > 1.2))
    ahead = np.where(x[s] > 0, z[s], -z[s])                    # as the one who looks at the side sees it
    crossed(s, ahead - np.where(x[s] > 0, -0.62, 0.62), (y[s] - 1.425) / 0.806, 0.135)
    if look.emblem == 'palm':                                  # the Africa Corps' behind the visors, on a patch scrubbed down to the old grey
        a, b = ahead - np.where(x[s] > 0, -0.280, 0.280), (y[s] - 1.425) / 0.806
        put(s, look.under, 0.80 * dabbed(a, b, 0.262, 0.325, 0.6 * mid[s] + 0.4 * fine[s]))
        put(s, (214, 210, 197), (0.97 - 0.35 * ss(0.58, 0.78, 0.6 * mid[s] + 0.4 * fine[s])) * africa_corps(a, b, 0.285))
    s = np.flatnonzero((part == 'zaddver1__leaf') & (n[:, 2] < -0.3) & (y > 1.2))
    crossed(s, x[s] + 0.27, (y[s] - 1.405) / 0.928, 0.105)
    for s, u, v in ((np.flatnonzero((part == 'telo__nose') & (n[:, 2] > 0.5) & (y > 0.57)), lambda s: -x[s], 0.935), (np.flatnonzero(np.char.startswith(part, 'zaddver') & (piece == 'leaf') & (n[:, 2] < -0.5) & (y < 1.2)), lambda s: x[s], 0.865)):
        a, b = u(s) + 0.30, (y[s] - v) / 0.93                  # the emblem at the looker's left
        if look.emblem == 'palm':
            put(s, (222, 216, 198), fade[s] * africa_corps(a, b, 0.185))
        else:
            box = np.maximum(np.abs(a) / 0.078, np.abs(b) / 0.066)
            put(s, white, fade[s] * (box < 1))
            put(s, (30, 38, 42), fade[s] * (box < 0.86))
            put(s, white, fade[s] * helmet(a, b + 0.004, 0.046) * (box < 0.86))
        a = u(s) - 0.30
        box = np.maximum(np.abs(a), np.abs(b)) / 0.042
        put(s, black if look.emblem != 'palm' else look.paint, fade[s] * (box < 1))
        put(s, white if look.emblem != 'palm' else black, fade[s] * tactical(a, b, 0.036) * (box < 1))
    # the weights, as the regulations wanted them on the side
    s = np.flatnonzero(np.isin(part, ('telo__bonnetsideR', 'telo__bonnetsideL')) & (n[:, 0] * x > 0.3) & (level < 2))
    if len(s):
        ahead = np.where(x[s] > 0, z[s], -z[s]) - np.where(x[s] > 0, 1.33, -1.33)
        v = (y[s] - 1.160) / 0.76
        for i, words in enumerate(('Leergew. 7,81t', 'Nutzl. 1,19t', 'Verl.Kl. IV')):
            im = softened(letters(words), 0.034, 0.0024)
            wide = 0.034 * im.shape[1] / im.shape[0]
            put(s, look.text, 0.85 * fade[s] * writing(im, ahead + 0.125, v - 0.036 + 0.047 * i, wide, 0.034))
        box = np.maximum(np.abs(ahead - 0.010) / 0.158, np.abs(v - 0.006) / 0.083)
        put(s, look.text, 0.7 * fade[s] * ((box < 1.0) & (box > 0.962)))

    # ---- number plates
    k = np.flatnonzero((part == 'telo__plate') & (n[:, 2] > 0.3))
    if len(k):
        im = softened(letters(look.number), 0.052, 0.0016)
        ww = min(0.052 * im.shape[1] / im.shape[0], 0.36)
        v = (y[k] - 0.704) / 0.916
        c[k] = mix(c[k] * (0.84 + 0.16 * mid[k])[:, None], (24, 24, 24), 0.93 * writing(im, -x[k] + ww / 2, v + 0.026, ww, 0.052))
        rim = np.minimum(0.196 - np.abs(x[k]), 0.0436 - np.abs(v)) * 1e3
        c[k] = mix(c[k], (24, 24, 24), 0.9 * ss(6.0, 5.0, rim) * ss(1.8, 2.8, rim))
    k = np.flatnonzero((part == 'Line03__plate') & (n[:, 1] > 0.3))
    if len(k):
        v = ((0.780 - y[k]) * 260 + (-2.130 - z[k]) * 270) / 374.8 - 0.187          # down the slope, from the board's middle
        first, second = look.number.split('-')
        for words, at in ((first, -0.044), (second, 0.042)):
            im = softened(letters(words), 0.062, 0.0018)
            ww = min(0.062 * im.shape[1] / im.shape[0], 0.205)
            c[k] = mix(c[k], (24, 24, 24), 0.93 * writing(im, x[k] + 0.760 + ww / 2, at - v + 0.031, ww, 0.062))
        rim = np.minimum(0.120 - np.abs(x[k] + 0.760), 0.0975 - np.abs(v)) * 1e3
        c[k] = mix(c[k], (24, 24, 24), 0.9 * ss(6.4, 5.4, rim) * ss(1.8, 2.8, rim))

    # ---- wear: edges rubbed light, chips to the paint below, rust
    use = P | np.isin(kind, ('Inside', 'Can'))
    rub = ss(5.5, 0.7, mm) * ss(0.28, 0.7, 0.6 * mid + 0.4 * fine)
    c[use] = mix(c, look.light, 0.40 * rub)[use]
    chip = ss(0.61, 0.69, 0.40 * mid + 0.35 * fine + 0.25 * grit + 0.13 * ss(4, 0.4, mm)) * ss(5, 1, mm) * (0.15 + 0.85 * ss(0.42, 0.62, big))
    c[use] = mix(c, look.under, 0.60 * chip)[use]
    spot = ss(0.72, 0.78, 0.5 * mid + 0.35 * fine + 0.15 * grit) * (0.35 + 0.65 * up)
    c[use] = mix(c, look.under, 0.42 * spot)[use]
    relief -= use * 0.0008 * np.clip(chip + spot, 0, 1)
    worn_ += use * np.clip(chip + spot, 0, 1)
    rust = ss(0.64, 0.77, 0.5 * mid + 0.5 * fine) * (ss(6, 0.5, mm) * ss(0.45, 0.65, big) + 0.35 * ss(1.0, 0.45, y) * fixed)
    c[use] = mix(c, (92, 58, 37), 0.42 * rust)[use]
    for k_, to, much in (('Steel', (122, 119, 114), 0.55), ('Seat', (106, 97, 84), 0.50), ('Chassis', (84, 62, 45), 0.35), ('Leather', (132, 98, 66), 0.40), ('Wool', (120, 112, 94), 0.30)):
        k = kind == k_
        c[k] = (c * (0.86 + 0.16 * mid + 0.10 * fine)[:, None])[k]
        c[k] = mix(c, to, much * ss(3.6, 0.4, mm) * ss(0.25, 0.6, mid))[k]
        metal += k * (k_ == 'Steel') * 0.6 * ss(3.6, 0.4, mm) * ss(0.25, 0.6, mid)
    k = kind == 'Chassis'
    c[k] = mix(c, (92, 64, 45), 0.40 * ss(0.45, 0.72, 0.6 * mid + 0.4 * fine))[k]
    k = frame == 'Vyfuk01'                                     # the silencer has lost its paint
    c[k] = mix(c, np.stack((98 + 30 * fine, 66 + 18 * fine, 46 + 11 * fine), 1), 0.62 * ss(0.30, 0.62, 0.5 * mid + 0.3 * big + 0.2 * fine) * (kind != 'Black'))[k]
    relief += (k | (kind == 'Chassis')) * 0.0010 * (fine - 0.5)
    rusty = k & (kind != 'Black')
    k = np.isin(piece, ('spade', 'axe', 'hammer', 'crowbar'))
    c[k] = mix(c, (150, 147, 140), 0.50 * ss(0.40, 0.66, 0.5 * mid + 0.5 * run))[k]
    metal += k * 0.7 * ss(0.40, 0.66, 0.5 * mid + 0.5 * run)

    # ---- the crew's room: worn by hands and boots, a tread pattern on the floor, piped seats
    k = kind == 'Inside'
    if k.any():
        q = mix(c, np.array(look.dark, float) * 0.9, 0.42 * ss(0.50, 0.78, 0.6 * mid + 0.4 * big) * ss(1.5, 0.5, y))
        floor = (piece == 'floor') & (n[:, 1] > 0.8)
        a, b = (x + z) / 0.040, (x - z) / 0.040
        i, k_ = np.floor(a), np.floor(b)
        a, b = a - i - 0.5, b - k_ - 0.5
        flip = (i + k_) % 2 == 0
        a, b = np.where(flip, a, b), np.where(flip, b, a)
        e = np.hypot(a / 0.42, b / 0.14)
        q = np.where(floor[:, None], mix(mix(q * 0.80, look.light, 0.42 * ss(1.0, 0.7, e)), np.array(look.dark, float) * 0.7, 0.35 * ss(1.5, 1.05, e) * ss(0.9, 1.05, e)), q)
        relief += k * floor * 0.0014 * ss(1.1, 0.7, e)
        c[k] = q[k]
    k = kind == 'Seat'
    if k.any():
        crack = np.abs(noise(p, 60, 15) - 0.5)
        c[k] = mix(c, (28, 25, 22), 0.42 * ss(0.030, 0.008, crack))[k]
        relief += k * (0.0020 * noise(p, 14, 16) - 0.0006 * ss(0.030, 0.008, crack))
        c[k] = mix(c, (92, 82, 68), 0.36 * ss(0.45, 0.70, big))[k]
        i = np.where(z > -1.14, z + 0.653, z + 1.631)
        rim = np.minimum(np.abs(0.439 - np.abs(i) - 0.022), np.where(piece == 'pad', np.abs(i % 0.2166 - 0.1083), 1))
        c[k] = mix(c, (22, 20, 18), 0.60 * ss(0.0050, 0.0012, rim))[k]
        relief -= k * 0.0025 * ss(0.0090, 0.0012, rim)
    k = kind == 'Dial'
    if k.any():                                                # the radio's face: scale, name plates
        q = c * (0.9 + 0.2 * mid)[:, None]
        scale = (np.abs(x - 0.29) < 0.062) & (np.abs(y - 1.055) < 0.018)
        q[scale] = np.where((np.abs((x[scale] * 1e3) % 9 - 4.5) < 1.2)[:, None], (30, 30, 30), (170, 166, 146))
        label = (np.abs(x - 0.29) < 0.030) & (np.abs(y - 1.092) < 0.007)
        q[label] = (150, 148, 138)
        c[k] = q[k]

    # ---- wheels
    r, t = np.hypot(y, z), np.arctan2(y, z)
    k = (kind == 'Rubber') & wheel
    if k.any():
        c[k] = mix(c, look.dust, (0.10 + 0.32 * look.dusty) * ss(0.30, 0.7, 0.5 * mid + 0.5 * big))[k]
        front = k & (frame == 'FWHEEL')
        for ring in (0.252, 0.278, 0.356):
            c[front] = mix(c, (22, 21, 20), 0.6 * ss(0.0034, 0.0010, np.abs(r - ring)))[front]
            relief -= front * 0.0014 * ss(0.0060, 0.0010, np.abs(r - ring))
        relief += k * 0.0010 * (fine - 0.5)
        tread = front & (r >= 0.371) & (piece != 'lugs')
        w = (t / (2 * np.pi) * 72) % 1
        zig = (np.abs(w - 0.5) - 0.25) * 0.020
        groove = (np.abs(np.abs(x) - 0.026 + zig) < 0.0040) | (np.abs(np.abs(x) + zig * 0.6) < 0.0032)
        w = (t / (2 * np.pi) * 36 + np.where(x < 0, 0.5, 0)) % 1
        groove |= (np.abs(x) > 0.044) & (np.abs(w - 0.5) > 0.27)
        c[tread] = np.where(groove[:, None], c * 0.42, mix(c, (92, 85, 75), 0.50 * ss(0.3, 0.65, 0.5 * mid + 0.5 * fine)))[tread]
        k = piece == 'lugs'
        c[k] = mix(c, (92, 85, 75), 0.50 * ss(0.3, 0.65, 0.5 * mid + 0.5 * fine))[k]
        k = (kind == 'Rubber') & np.isin(frame, ('WHEELO', 'WHEELI', 'SPROCKET')) & (np.abs(n[:, 0]) < 0.4) & (r > 0.2)
        c[k] = mix(c, (96, 88, 78), 0.45 * ss(0.3, 0.6, 0.5 * mid + 0.5 * fine))[k]
    k = (kind == 'Wheel') & (level > 1)                        # far off the holes are paint
    for f_, rm, a, b, many, turn in (('WHEELO', 0.166, 0.041, 0.031, 8, 0.2), ('WHEELI', 0.158, 0.032, 0.032, 6, 0.0)):
        q = k & (frame == f_) & (piece == 'discs')
        w = 2 * np.pi / many
        e = (t - np.pi / 2 - turn + w / 2) % w - w / 2
        c[q & (np.hypot((r - rm) / a, e * rm / b) < 1)] = (16, 15, 14)
    q = (kind == 'Wheel') & (level > 1) & (frame == 'SPROCKET') & (piece == 'discs')
    e = (t + np.pi / 12) % (np.pi / 6) - np.pi / 12
    c[q & (np.abs(r - 0.182) < 0.018) & (np.abs(np.abs(e) - np.pi / 12) * r < 0.032)] = (16, 15, 14)
    grease = (kind == 'Wheel') & (piece == 'hub')
    c[grease] = mix(c, (30, 27, 23), 0.55 * ss(0.45, 0.65, 0.5 * mid + 0.5 * fine))[grease]
    wet += grease * ss(0.45, 0.65, 0.5 * mid + 0.5 * fine)

    # ---- lamps
    k = kind == 'Red'
    c[k] = np.where((piece == 'extinguisher')[:, None], (108, 30, 22) * (0.75 + 0.35 * mid)[:, None], mix(c * (0.8 + 0.3 * np.sin(x * 900))[:, None], (205, 92, 76), 0.35 * ss(0.62, 0.8, mid)))[k]
    k = kind == 'Lens'
    c[k] = (c * (0.85 + 0.15 * np.sin(x * 700))[:, None])[k]
    relief += k * 0.0005 * np.sin(x * 700)

    # ---- dust: thrown up by the wheels, lying on what is flat
    dust = np.array(look.dust, float)
    low = np.where(fixed, ss(1.15, 0.40, y), 0.72)
    sticks = np.where(room, 0.45, 1.0) * np.where(np.isin(kind, ('Plate', 'Lens', 'Red', 'Dial')), 0.4, 1.0) * np.where(np.isin(kind, ('Canvas', 'Black')), 0.45, 1.0)
    amount = (0.05 + 0.46 * low * ss(0.10, 0.75, 0.5 * big + 0.5 * mid) + 0.18 * up * ss(0.30, 0.75, mid)) * sticks * look.dusty
    amount += 0.22 * np.where(fixed & ~room, ss(1.0, 0.55, y) * ss(0.2, 0.7, mid), 0)
    amount += 0.30 * look.dusty * (frame == 'FLOOR') * up * ss(0.35, 0.7, 0.5 * mid + 0.5 * big)
    splash = ss(0.60, 0.74, 0.5 * noise(p, 46, 11) + 0.5 * fine) * low * sticks
    dusty = np.clip(amount + 0.25 * splash, 0, 0.85) * (0.5 + 0.5 * np.clip(ao, 0, 1))
    c = mix(c, dust * (0.86 + 0.25 * fine[:, None]), dusty)
    relief += np.where(wheel, 0.0004, 0.0012) * splash * fine
    under = fixed & (n[:, 1] < -0.5) & ~room & (y < 0.95)
    c = mix(c, (50, 45, 38), 0.45 * under)

    # ---- grime in the corners, light from above
    c = mix(c, np.array(look.dark, float) * 0.45, 0.48 * ss(0.55, 0.10, ao))
    open_ = np.where(room, np.clip(ao * 1.25 + 0.16, 0, 1), ao)
    c *= ((0.34 + 0.66 * open_ ** 1.05) * (0.95 + 0.13 * n[:, 1]))[:, None]
    gloss = np.clip(n @ np.array((-0.3, 0.85, 0.42)), 0, 1) ** 9 * ao
    c += (gloss * np.where(P & ~room, 8, 2))[:, None] * np.array((0.97, 0.99, 1.0))
    if keep is not None:
        shown = kind.copy()                                    # the kinds that `shining` knows
        for k_, like in (('Can', 'Paint'), ('Inside', 'Paint'), ('Plate', 'Paint'), ('Red', 'Lens'), ('Black', 'Dark'), ('Chassis', 'Muffler'), ('Wool', 'Canvas'), ('Rope', 'Canvas')):
            shown[kind == k_] = like
        shown[rusty] = 'Muffler'
        shining(keep, p, shown, ao, noise, mid, fine, relief, np.zeros(len(p)), rub=rub, worn=worn_, metal=metal, soot=soot, there=np.zeros(len(p)), slot=slot, wet=wet, dusty=dusty, under=under,
                skin=np.where(np.isin(piece, ('sideR', 'sideL', 'lowR', 'lowL', 'glacis', 'nose', 'leaf', 'bonnet', 'bonnetsideR', 'bonnetsideL', 'floor', 'plate')), 0.6, np.where(wheel | (kind == 'Can'), 0.35, 1.0)))
    return c


def burnt(p, n, ids, names, ao, d, noise, letters, look):
    """The same after the fire: soot, bare rust, ash on top."""
    c = painted(p, n, ids, names, ao, d, noise, letters, look)
    noise = askew(noise)
    kind = np.array([x[1] for x in names])[ids]
    big, mid, fine = noise(p, 3.6, 20), noise(p, 16, 21), noise(p, 90, 22)
    soft = 0.5 * big + 0.3 * mid + 0.2 * fine
    c = c * 0.42
    rust = np.stack((92 + 30 * fine, 52 + 18 * fine, 30 + 8 * fine), 1) * (0.35 + 0.65 * ao)[:, None]
    metal = ~np.isin(kind, ('Canvas', 'Rubber', 'Seat', 'Wood', 'Leather', 'Wool', 'Rope'))
    c = mix(c, rust * 0.80, np.where(metal, 0.72 * ss(0.42, 0.64, soft), 0.10))
    k = kind == 'Wood'
    c[k] = mix(c * 0.6, (12, 11, 10), 0.8 * ss(0.35, 0.6, soft))[k]
    c = mix(c, (15, 14, 13), 0.75 * ss(0.50, 0.68, 0.6 * noise(p, 5, 23) + 0.4 * mid))
    return mix(c, (96, 92, 86), 0.34 * np.clip(n[:, 1], 0, 1) * ss(0.52, 0.75, 0.5 * mid + 0.5 * fine) * ao)
