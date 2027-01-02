"""What is painted where on the BMW R 75 (tools/build_bmw.py): dark grey or sand paint, insignia, bare engine, seats, slats, plates, dial, tyres, dust, wear; and what its maps show.

Places are in metres in the game's axes (x right, y up, z ahead), in the vehicle at rest or about a wheel's own middle. Colours are 0 to 255. The game has no light of its
own for gloss or dirt, so all of it is in the texture.
"""
import numpy as np

import bmw_source as shape
from insignia import africa_corps, panzer_15, panzer_3, strokes
from jeep_paint import Look, askew, mix, writing
from opel_paint import softened
from surf import ss
from tiger_paint import shining

GREY = Look(paint=(72, 72, 64), camo=(), under=(94, 73, 57), light=(116, 117, 106), dark=(37, 36, 31), canvas=(150, 144, 124), patch=None, inside=(66, 65, 58),
            dust=(126.0, 112, 87), dusty=0.80, white=0.0, number='WH-306 452', cross=(), emblem='panzer 3', thin=0.0, wood=(112, 95, 70), lens=(194, 191, 170), text=(188, 188, 178))
# sprayed sand over the grey, as the motorcycles for Africa came or were painted there; `thin`: how much of the grey shows where hands, knees and boots rub
SAND = Look(paint=(164, 139, 96), camo=(), under=(78, 77, 74), light=(196, 173, 130), dark=(94, 76, 50), canvas=(168, 154, 124), patch=None, inside=(150, 128, 90),
            dust=(168.0, 145, 106), dusty=0.95, white=0.0, number='WH-584 317', cross=(), emblem='palm', thin=0.62, wood=(122, 101, 72), lens=(188, 183, 156), text=(46, 42, 36))
LOOKS = {'e': GREY, 'd': SAND}
BASE = {'Rubber': (43, 41, 39), 'Steel': (70, 70, 69), 'Chassis': (44, 42, 39), 'Chrome': (140, 138, 132), 'Black': (33, 32, 31), 'Seat': (37, 35, 33), 'Red': (112, 20, 15),
        'Plate': (204, 201, 188), 'Dial': (20, 20, 21), 'Engine': (116, 115, 110), 'Rust': (74, 56, 46)}
BX, CX = shape.BX / 1e3, shape.CX / 1e3
FRONT, REAR, SIDE = shape.FRONT / 1e3, shape.REAR / 1e3, shape.SIDE / 1e3
NOSE = np.array(shape.NOSE[:9], float) / 1e3                 # (z, y) down over the sidecar's nose


def roundel(c, k, u, v, r):
    """The maker's badge: black ring with its letters, the quarters blue and white."""
    e = np.hypot(u, v)
    on = e < r
    q = np.where((u * v < 0)[:, None], np.array((52.0, 96, 158)), np.array((206.0, 206, 200)))
    ring = e > r * 0.60
    q[ring] = (24, 24, 25)
    q[np.abs(e - r * 0.60) < r * 0.045] = (150, 150, 146)
    q[e > r * 0.94] = (150, 150, 146)
    t = np.degrees(np.arctan2(u, v))
    for at in (-46, 0, 46):                                     # (the letters are only specks at this size)
        q[(np.abs(t - at) < 12) & (np.abs(e - r * 0.78) < r * 0.10)] = (172, 172, 166)
    c[k[on]] = q[on]


def along(z, y):
    """How far down over the sidecar's nose a place is, in metres from the cowl's edge."""
    a, way = NOSE[:-1], np.diff(NOSE, axis=0)
    long_ = np.linalg.norm(way, axis=1)
    q = np.stack((z, y), 1)[:, None] - a
    t = np.clip((q * way).sum(2) / long_ ** 2, 0, 1)
    i = np.linalg.norm(q - t[..., None] * way, axis=2).argmin(1)
    return (np.concatenate(([0], np.cumsum(long_[:-1]))) + t * long_)[np.arange(len(z)), i]


def painted(p, n, ids, names, ao, d, noise, letters, look, keep=None):
    """The colours; with a dict `keep` also what the normal and the specular map need (tiger_paint.shining)."""
    noise = askew(noise)
    part = np.array([x[0] for x in names])[ids].astype(str)
    kind = np.array([x[1] for x in names])[ids]
    level = np.array([x[2] for x in names])[ids]
    frame = np.char.partition(part, '__')[:, 0]
    piece = np.char.partition(part, '__')[:, 2]
    wheel, sidecar = frame == 'WHEEL', frame == 'telo'
    fixed = ~np.isin(frame, ('WHEEL', 'GAITER'))
    x, y, z = p.T
    mm = d * 1e3
    big, mid, fine, grit = noise(p, 3.6, 0), noise(p, 21, 1), noise(p, 115, 2), noise(p, 540, 3)
    run = noise(p * (1, 0.08, 1), 60, 4)                       # what rain leaves on standing sheets
    c = np.zeros((len(p), 3))
    relief, worn_, metal, slot, wet = (np.zeros(len(p)) for _ in range(5))       # for the maps only: metres; bare places, bare steel, openings, oil, 0 to 1
    for k, v in dict(BASE, Paint=look.paint, Inside=look.inside, Wood=look.wood, Lens=look.lens).items():
        c[kind == k] = v
    up = np.clip(n[:, 1], 0, 1)
    P, W, E = kind == 'Paint', kind == 'Wood', kind == 'Engine'
    room = np.isin(kind, ('Inside', 'Wood')) | sidecar & (kind == 'Seat')

    # ---- paint: uneven, lighter above, streaks from the rain
    tint = P | (kind == 'Inside')
    c[tint] = (c * (0.88 + 0.14 * big + 0.12 * mid)[:, None])[tint]
    sky = up ** 1.6 * (0.75 + 0.5 * big)
    c[P] = mix(c, look.light, 0.24 * sky)[P]
    steep = ss(0.60, 0.30, np.abs(n[:, 1])) * fixed
    c[P] = mix(c, look.dark, 0.34 * ss(0.56, 0.86, run) * steep)[P]
    c[P] = mix(c, look.light, 0.16 * ss(0.60, 0.85, noise(p * (1, 0.10, 1), 44, 5)) * steep)[P]

    # ---- wood of the slats
    if W.any():
        lie = p * (0.08, 1, 1)
        grain = noise(lie + 3, 240, 8)
        c[W] = (c * (0.80 + 0.34 * grain)[:, None])[W]
        c[W] = mix(c, np.array((136.0, 118, 90)) * (0.62 + 0.55 * grain)[:, None], 0.65 * ss(0.62, 0.42, 0.55 * mid + 0.45 * noise(lie, 40, 9)) * up)[W]
        c[(piece == 'boards') & (np.abs((z + 0.030) % 0.062 - 0.031) < 0.007)] = (26, 24, 21)
        relief += W * 0.0005 * grain

    # ---- the engine: cast metal, dull, oil and dirt in its corners, burnt brown at the pipes
    if E.any():
        c[E] = (c * (0.80 + 0.20 * mid + 0.12 * fine + 0.10 * grit)[:, None])[E]
        oil = ss(0.46, 0.72, 0.5 * mid + 0.3 * big + 0.2 * run) * (0.35 + 0.65 * ss(0.42, 0.20, y))
        c[E] = mix(c, (44, 38, 31), 0.62 * oil)[E]
        wet += E * oil * 0.7
        metal += E * 0.35 * (1 - oil)
        fin = E & np.char.startswith(piece, 'fins')
        c[fin] = mix(c, (52, 45, 39), 0.40 + 0.25 * ss(0.4, 0.7, mid))[fin]
        lids = E & np.char.startswith(piece, 'lids')
        c[lids] = mix(c, (158, 156, 150), 0.45 * ss(0.3, 0.7, mid))[lids]
        far = E & (level > 0) & (np.abs(x - BX) > 0.105) & (np.abs(x - BX) < 0.215) & np.char.startswith(piece, 'fins')
        c[far] = (c * np.where(((np.abs(x - BX) - 0.112) % 0.013) > 0.0055, 0.42, 1.12)[:, None])[far]
    k = kind == 'Rust'
    c[k] = mix(c * (0.75 + 0.3 * mid + 0.2 * fine)[:, None], (112, 74, 48), 0.55 * ss(0.45, 0.70, 0.6 * mid + 0.4 * fine))[k]
    c[k] = mix(c, (52, 49, 47), 0.55 * ss(0.50, 0.70, big))[k]

    # ---- the shield over the silencer: rows of slots
    k = np.flatnonzero(part == 'Loft10__shield')
    if len(k):
        t = np.arctan2(y[k] - 0.446, x[k] - BX - 0.154)
        for i, at in enumerate(np.radians((-35, 5, 45, 85, 125))):
            u = (z[k] + 0.47 + 0.026 * (i % 2)) % 0.052 - 0.026
            hole = np.hypot(np.maximum(np.abs(u) - 0.010, 0), (t - at) * 0.068) < 0.0062
            hole = k[hole & (z[k] < -0.475) & (z[k] > -0.795)]
            c[hole] = (19, 16, 14)
            slot[hole] = 1
            relief[hole] -= 0.0025

    # ---- lettering: load and tyre pressure, as the regulations wanted them; the number
    fade = 0.92 - 0.5 * ss(0.56, 0.76, 0.6 * mid + 0.4 * fine)

    def words(k, text, u, v, tall, tone, much=1.0, dot=0.0012, most=9.0):
        """`text` centred on u = v = 0, u to the reader's right (that is up x look in these axes), no wider than `most`."""
        im = softened(letters(text), tall, dot)
        wide = min(tall * im.shape[1] / im.shape[0], most)
        ink = writing(im, u + wide / 2, v + tall / 2, wide, tall)
        c[k] = mix(c[k], tone, much * ink)
    white = np.array((198.0, 196, 184))
    for name, axle, angle, text in (('Cylinder07__wing', FRONT, 121, '1,75 atü'), ('Loft08__wing', REAR, 45, '2,75 atü'), ('Loft09__wing', SIDE, 112, '1,75 atü')):
        k = np.flatnonzero((part == name) & (level < 2) & (n[:, 1] * (y - axle[1]) + n[:, 2] * (z - axle[2]) > 0))
        if len(k):
            t = np.degrees(np.arctan2(y[k] - axle[1], z[k] - axle[2])) - angle
            s = 1 if axle is SIDE else -1                      # the outer side
            words(k, text, -s * np.radians(t) * 0.40, 0.048 - (x[k] - axle[0]) * s, 0.022, white, 0.85 * fade[k])
    for s, name in ((1, 'telo__sideR'), (-1, 'telo__sideL')):
        k = np.flatnonzero((part == name) & (level < 3) & (n[:, 0] * s > 0.3))
        if len(k):
            words(k, look.number, s * (z[k] + 0.760), y[k] - 0.470, 0.052, look.text, 0.62 * fade[k])
    k = np.flatnonzero((part == 'telo__nose') & ((n[:, 1] > 0) | (n[:, 2] > 0.3)) & (y > 0.33))
    if len(k):                                                 # on the nose, as the one who stands before it sees it: u to the right, v down over the sheet
        u, v = CX - x[k], along(z[k], y[k])

        def company(u, v):
            """The tactical sign of a motorcycle company, a box with a cross on two wheels."""
            u = np.abs(u)
            q = (np.maximum(u - 0.062, np.abs(v) - 0.036) < 0) & ((np.maximum(u - 0.0555, np.abs(v) - 0.0295) > 0) | (np.abs(u * 0.036 - np.abs(v) * 0.062) < 0.0032 * 0.0717))
            return q | (np.abs(np.hypot(u - 0.036, v + 0.050) - 0.0105) < 0.0032)
        if look.emblem == 'panzer 3':
            c[k] = mix(c[k], white, 0.82 * fade[k] * company(u, (0.590 - z[k]) / 0.86))
            c[k] = mix(c[k], (184, 155, 64), fade[k] * panzer_3(u - 0.140, 0.348 - v, 0.095))
        if look.emblem == 'palm':                              # the palm in the middle; below it the company's sign and the 15th Panzer Division's, which is light here
            c[k] = mix(c[k], (216, 212, 200), fade[k] * np.maximum(africa_corps(u, 0.395 - v, 0.195), panzer_15(u - 0.105, 0.590 - v, 0.112)))
            a, e = u + 0.100, 0.592 - v
            o = ((-0.058, 0.032), (0.058, 0.032), (0.058, -0.032), (-0.058, -0.032))
            sign = strokes(a, e, 0.0034, *zip(o, o[1:] + o[:1]), (o[0], o[2]), (o[1], o[3]))
            sign = np.maximum(sign, ss(0.0052, 0.0016, np.abs(np.hypot(np.abs(a) - 0.036, e + 0.048) - 0.0110)))
            c[k] = mix(c[k], (216, 212, 200), 0.95 * fade[k] * sign)
    k = np.flatnonzero(part == 'Line01__badge')
    if len(k):
        c[k] = (120, 120, 116)
        roundel(c, k, np.sign(x[k] - BX) * (z[k] - 0.350), y[k] - 0.752, 0.031)
    k = np.flatnonzero((part == 'Loft08__wing') & (n[:, 2] < 0))
    if len(k):
        t = np.degrees(np.arctan2(y[k] - REAR[1], z[k] - REAR[2]))
        roundel(c, k, x[k] - BX, np.radians(136 - t) * 0.40, 0.026)
    k = np.flatnonzero((part == 'Loft09__wing') & (n[:, 1] > 0.3))
    if len(k):
        t = np.degrees(np.arctan2(y[k] - SIDE[1], z[k] - SIDE[2]))
        roundel(c, k, -(x[k] - SIDE[0]), np.radians(50 - t) * -0.40, 0.026)
    k = np.flatnonzero(part == 'Cylinder07__plate')
    if len(k):
        q = c[k] * (0.84 + 0.16 * mid[k])[:, None]
        c[k] = q
        t, r = np.degrees(np.arctan2(y[k] - FRONT[1], z[k] - FRONT[2])), np.hypot(y[k] - FRONT[1], z[k] - FRONT[2])
        s = np.where(n[k, 0] > 0, 1.0, -1.0)
        words(k, look.number, -s * np.radians(t - 82) * 0.421, r - 0.421, 0.056, (24, 24, 24), 0.93, most=0.282)
        rim = np.minimum(0.4695 - r, np.radians(22 - np.abs(t - 82)) * 0.42) * 1e3
        c[k] = mix(c[k], (24, 24, 24), 0.9 * ss(6.5, 5.5, rim) * ss(1.5, 2.5, rim))
    k = np.flatnonzero((part == 'Loft08__plate') & (n[:, 2] < 0))
    if len(k):
        c[k] = c[k] * (0.84 + 0.16 * mid[k])[:, None]
        first, second = look.number.replace(' ', '').split('-')
        words(k, first, x[k] - BX, y[k] - 0.349, 0.046, (24, 24, 24), 0.93, most=0.16)
        words(k, second, x[k] - BX, y[k] - 0.297, 0.046, (24, 24, 24), 0.93, most=0.136)
        u, v = np.abs(x[k] - BX), y[k] - 0.316
        rim = np.minimum.reduce((0.092 - u, 0.062 - v, v + 0.062, (0.056 + (v + 0.062) * 36 / 42 - u) * 0.76)) * 1e3
        c[k] = mix(c[k], (24, 24, 24), 0.9 * ss(5.4, 4.6, rim) * ss(1.8, 2.6, rim))

    # ---- the boot's edges and the seam of the hinged mudguard, where they are not modelled
    k = (part == 'telo__stern') & (level > 1) & (n[:, 2] < -0.7)
    c[k & (np.abs(np.abs(x - CX) - 0.236) < 0.006)] *= 0.45

    # ---- wear: edges rubbed light, chips to the paint below, rust
    use = P | (kind == 'Inside')
    rub = ss(4.5, 0.6, mm) * ss(0.28, 0.7, 0.6 * mid + 0.4 * fine)
    c[use] = mix(c, look.light, 0.44 * rub)[use]
    chip = ss(0.61, 0.69, 0.40 * mid + 0.35 * fine + 0.25 * grit + 0.13 * ss(4, 0.4, mm)) * ss(5, 1, mm) * (0.15 + 0.85 * ss(0.42, 0.62, big))
    c[use] = mix(c, look.under, 0.60 * chip)[use]
    spot = ss(0.73, 0.79, 0.5 * mid + 0.35 * fine + 0.15 * grit) * (0.35 + 0.65 * up)
    c[use] = mix(c, look.under, 0.40 * spot)[use]
    worn_ += use * np.clip(chip + spot, 0, 1)
    relief -= use * (0.0004 * np.clip(chip + spot, 0, 1) + 0.0005 * ss(3.5, 0.3, mm))
    relief += P * fixed * 0.0008 * (noise(p, 7, 81) - 0.5)               # sheet is never quite flat
    knees = P & (frame == 'Line01') * (np.abs(x - BX) > 0.08) & (z < 0.20)      # the rider's knees and coat polish the tank
    c[knees] = mix(c, look.light, 0.30 * ss(0.40, 0.65, 0.6 * mid + 0.4 * big))[knees]
    if look.thin:
        held = np.maximum.reduce((knees, (frame == 'telo') * ss(0.62, 0.70, y) * ss(0.60, 0.42, z) * ss(-0.02, 0.10, z), 0.8 * np.isin(frame, ('Loft08', 'Loft09', 'SWHEEL')), 0.5 * (frame == 'Loft04')))
        bare = P * held * ss(0.56, 0.70, 0.45 * mid + 0.30 * fine + 0.25 * big)
        c = mix(c, look.under, look.thin * bare)
    boots = P & (((frame == 'Loft04') & (y < 0.20)) | sidecar & (y > 0.44) & (np.abs(z + 0.05) < 0.22) & (np.abs(n[:, 0]) < 0.8))
    c[boots] = mix(c, (118, 118, 112), 0.35 * ss(0.45, 0.65, 0.5 * mid + 0.5 * fine))[boots]
    metal += boots * 0.35 * ss(0.45, 0.65, 0.5 * mid + 0.5 * fine)
    rust = ss(0.66, 0.78, 0.5 * mid + 0.5 * fine) * (ss(5, 0.5, mm) * ss(0.45, 0.65, big) + 0.35 * ss(0.62, 0.30, y) * fixed)
    c[use] = mix(c, (92, 58, 37), 0.40 * rust)[use]
    for k_, to, much in (('Steel', (124, 122, 118), 0.55), ('Black', (90, 87, 82), 0.40), ('Seat', (92, 86, 78), 0.45), ('Chassis', (84, 62, 45), 0.35), ('Engine', (176, 174, 168), 0.45)):
        k = kind == k_
        c[k] = (c * (0.86 + 0.16 * mid + 0.10 * fine)[:, None])[k]
        c[k] = mix(c, to, much * ss(3.6, 0.4, mm) * ss(0.25, 0.6, mid))[k]
        metal += k * np.isin(k_, ('Steel', 'Engine')) * 0.6 * ss(3.6, 0.4, mm) * ss(0.25, 0.6, mid)
    k = kind == 'Chrome'
    c[k] = mix(c, (92, 66, 46), 0.45 * ss(0.58, 0.72, 0.5 * mid + 0.5 * fine))[k]
    metal += k * 0.9 * ss(0.72, 0.58, 0.5 * mid + 0.5 * fine)

    # ---- saddles and cushions: leather, polished where one sits, cracked, piped at the edge
    k = kind == 'Seat'
    if k.any():
        crack = np.abs(noise(p, 66, 15) - 0.5)
        c[k] = mix(c, (20, 18, 17), 0.42 * ss(0.030, 0.008, crack))[k]
        c[k] = mix(c, (84, 80, 74), 0.42 * ss(0.42, 0.70, big) * up)[k]
        relief += k * (0.0022 * noise(p, 14, 16) - 0.0006 * ss(0.030, 0.008, crack))
        q = k & sidecar & (piece == 'back')
        c[q & (np.abs(np.abs(x - CX) - 0.236) < 0.004)] *= 0.55
        relief -= q * 0.0025 * ss(0.0090, 0.0012, np.abs(np.abs(x - CX) - 0.236))
        for name, za, zb in (('Mesh01', -0.300, -0.340), ('Torus01', -0.740, -0.780)):      # the hollow with its two screws
            q = k & (frame == name) & (n[:, 1] > 0.6)
            e = np.hypot(x - BX, np.maximum(np.abs(z - (za + zb) / 2) - 0.02, 0))
            c[q] = mix(c, (17, 16, 15), 0.55 * ss(0.016, 0.009, e))[q]
            for at in (za, zb):
                c[q & (np.hypot(x - BX, z - at) < 0.0055)] = (118, 114, 106)

    # ---- the speedometer in the lamp, as the rider sees it
    s = np.flatnonzero((part == 'Svetlo00__dial') & (n[:, 1] > 0.6))
    if len(s):
        q = np.full((len(s), 3), 19.0)
        r = 0.038
        u, v = x[s] - BX, (z[s] - 0.716) / 0.96
        e, t = np.hypot(u, v), np.degrees(np.arctan2(u, v))
        q[e > r * 0.90] = (124, 122, 114)
        for step, inside, wide_, tone in ((28.0, 0.56, 0.030, (210, 206, 188)), (14.0, 0.70, 0.017, (178, 174, 158))):
            near = np.abs((t + 126 + step / 2) % step - step / 2) * np.radians(1) * e
            q[(np.abs(t) < 128) & (e < r * 0.85) & (e > r * inside) & (near < r * wide_)] = tone
        w = np.radians(-126)
        q[(np.abs(u * np.cos(w) - v * np.sin(w)) < r * 0.03) & (u * np.sin(w) + v * np.cos(w) > -r * 0.15) & (e < r * 0.74)] = (206, 120, 66)
        q[(np.abs(u) < r * 0.30) & (np.abs(v + r * 0.40) < r * 0.10)] = (150, 146, 134)
        q[e < r * 0.09] = (84, 82, 76)
        c[s] = mix(q, (150, 154, 152), 0.13 * ss(0.0, r, v + u))

    # ---- wheels: the tyre's rings and, far off, its tread
    r, t = np.hypot(y, z), np.arctan2(y, z)
    k = (kind == 'Rubber') & wheel
    if k.any():
        for ring in (0.236, 0.250, 0.304):
            c[k] = mix(c, (21, 20, 19), 0.6 * ss(0.0026, 0.0009, np.abs(r - ring)))[k]
            relief -= k * 0.0013 * ss(0.0050, 0.0010, np.abs(r - ring))
        relief += k * 0.0008 * (fine - 0.5)
        side = k & (r < 0.312)
        c[side] = mix(c, look.dust, 0.24 * ss(0.32, 0.7, 0.5 * mid + 0.5 * big))[side]
        tread = k & (r >= 0.312) & (piece != 'blocks')
        across = np.abs(x)
        w = (t / (2 * np.pi) * 32 + np.where(across < 0.031, 0.25, 0) * np.sign(x) + np.where(across < 0.031, 0.5, 0)) % 1
        groove = (np.abs(across - 0.031) < 0.0035) | (across < 0.0030) | (np.abs(w - 0.5) > 0.37)
        c[tread] = np.where(((level > 0) & groove)[:, None], c * 0.42, np.where((level > 0)[:, None], mix(c, (92, 85, 75), 0.50 * ss(0.3, 0.65, 0.5 * mid + 0.5 * fine)), c * 0.62))[tread]
        k = piece == 'blocks'
        c[k] = mix(c, (94, 87, 77), 0.50 * ss(0.3, 0.65, 0.5 * mid + 0.5 * fine))[k]
    k = np.isin(piece, ('spokes',))
    c[k] = mix(c * 0.92, (86, 76, 62), 0.4 * ss(0.4, 0.7, mid))[k]
    k = (frame == 'GAITER') & (level > 1)
    c[k] = (c * np.where((z * 1e3 % 18.3) > 10, 0.55, 1.15)[:, None])[k]

    # ---- lamp glasses
    k = np.flatnonzero(kind == 'Lens')
    if len(k):
        head = frame[k] == 'Svetlo00'
        u, v = x[k] - BX, y[k] - 0.884
        q = np.array(look.lens, float) * (0.82 + 0.13 * np.sin(u * 470))[:, None]
        q = mix(q, (234, 234, 222), 0.7 * ss(0.5, 0.05, np.hypot(u + 0.022, v - 0.028) / 0.093))
        q = mix(q, (62, 60, 52), 0.75 * ss(0.62, 1.0, np.hypot(u, v) / 0.093))
        c[k] = np.where(head[:, None], q, c[k] * 0.72)
    k = kind == 'Red'
    c[k] = mix(c * (0.8 + 0.3 * np.sin(x * 900))[:, None], (205, 92, 76), 0.35 * ss(0.62, 0.8, mid))[k]

    # ---- dust: thrown up by the wheels, lying on what is flat
    dust = np.array(look.dust, float)
    low = np.where(fixed, ss(0.70, 0.12, y), 0.45)
    sticks = np.where(room, 0.55, 1.0) * np.where(np.isin(kind, ('Plate', 'Lens', 'Red', 'Dial')), 0.35, 1.0)
    amount = (0.05 + 0.46 * low * ss(0.10, 0.75, 0.5 * big + 0.5 * mid) + 0.16 * up * ss(0.30, 0.75, mid)) * sticks * look.dusty
    near = np.min([np.hypot(y - q[1], z - q[2]) for q in (FRONT, REAR)], 0)
    amount += 0.20 * np.where(fixed & ~room, ss(0.62, 0.34, near), 0) * ss(0.70, 0.30, y) * ss(0.2, 0.7, mid)
    splash = ss(0.60, 0.74, 0.5 * noise(p, 50, 11) + 0.5 * fine) * low * sticks
    dusty = np.clip(amount + 0.25 * splash, 0, 0.85) * (0.5 + 0.5 * np.clip(ao, 0, 1))
    c = mix(c, dust * (0.86 + 0.25 * fine[:, None]), dusty)
    relief += np.where(wheel, 0.0004, 0.0008) * splash * fine
    under = fixed & (n[:, 1] < -0.5) & ~room & (y < 0.60)
    c = mix(c, (50, 45, 38), 0.40 * under)

    # ---- grime in the corners, light from above
    c = mix(c, np.array(look.dark, float) * 0.45, 0.48 * ss(0.55, 0.10, ao))
    open_ = np.where(room, np.clip(ao * 1.15 + 0.14, 0, 1), ao)
    c *= ((0.34 + 0.66 * open_ ** 1.05) * (0.95 + 0.13 * n[:, 1]))[:, None]
    gloss = np.clip(n @ np.array((-0.3, 0.85, 0.42)), 0, 1) ** 9 * ao
    c += (gloss * np.where(P & ~room, 14, np.where((kind == 'Seat') | E, 10, 2)))[:, None] * np.array((0.97, 0.99, 1.0))
    if keep is not None:
        relief += (kind == 'Lens') * (frame == 'Svetlo00') * 0.0005 * np.sin((x - BX) * 470)
        shown = kind.copy()                                    # the kinds that `shining` knows
        for k_, like in (('Inside', 'Paint'), ('Plate', 'Paint'), ('Red', 'Lens'), ('Dial', 'Lens'), ('Black', 'Wood'), ('Chassis', 'Muffler'), ('Rust', 'Muffler'), ('Chrome', 'Steel'), ('Seat', 'Wood'),
                         ('Engine', 'Steel')):
            shown[kind == k_] = like
        zero = np.zeros(len(p))
        shining(keep, p, shown, ao, noise, mid, fine, relief, E * 0.5 * ~np.isin(piece, ('finsL', 'finsR')), rub=rub * use, worn=worn_, metal=metal, soot=zero, there=zero, slot=slot, wet=np.clip(wet, 0, 1),
                dusty=dusty, under=under, skin=np.where(wheel, 0.20, 0.40))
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
    metal = ~np.isin(kind, ('Rubber', 'Seat', 'Wood'))
    c = mix(c, rust * 0.80, np.where(metal, 0.72 * ss(0.42, 0.64, soft), 0.10))
    k = kind == 'Wood'
    c[k] = mix(c * 0.6, (12, 11, 10), 0.8 * ss(0.35, 0.6, soft))[k]
    c = mix(c, (15, 14, 13), 0.75 * ss(0.50, 0.68, 0.6 * noise(p, 6, 23) + 0.4 * mid))
    return mix(c, (96, 92, 86), 0.34 * np.clip(n[:, 1], 0, 1) * ss(0.52, 0.75, 0.5 * mid + 0.5 * fine) * ao)
