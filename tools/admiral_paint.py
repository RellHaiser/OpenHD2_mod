"""What is painted where on the Opel Admiral (tools/build_admiral.py): black gloss, chrome, grey cloth, the panels' joints, dials, plates, the flags, tyres, dust.

Places are in metres in the game's axes (x right, y up, z ahead), in the car or about a moving part's own frame. Colours are 0 to 255. The picture is complete without the
other two maps; `keep` gets what those are made of, for every texel: relief in metres, the highlight's colour and its gloss. A staff's car: washed every day, little wear.
"""
import numpy as np

import admiral_source as shape
from jeep_paint import askew, mix, writing
from surf import near as nearest, ss

NUMBER = 'WH-27 518'
BASE = {'Paint': (25, 25, 27), 'Cloth': (112, 109, 103), 'Seat': (108, 105, 99), 'Chassis': (40, 38, 36), 'Chrome': (160, 160, 156), 'Rubber': (38, 37, 36), 'Wheel': (24, 24, 26),
        'Black': (30, 29, 29), 'Lens': (184, 184, 172), 'Red': (108, 16, 13), 'Plate': (18, 18, 19), 'Steel': (124, 126, 124), 'Ivory': (206, 202, 186), 'Flag': (150, 18, 16)}
CABIN = ('sed00', 'sed03', 'sed04', 'SWHEEL', 'sajtr', 'pedals', 'pedals05', 'pedals06', 'Plech01', 'Mesh03')
A = shape.AXLE


def chain(P, closed=False):
    P = [tuple(p) for p in P]
    return list(zip(P[:-1], P[1:])) + ([(P[-1], P[0])] if closed else [])


def joints():
    """The gaps between panels: round the bonnet, the cowl, the flap that lets air in, the luggage lid."""
    shape.kit._STATE['L'], shape.kit._STATE['corner'] = 0, 5
    q = []
    for s in (1, -1):
        q += chain(np.array(shape.on_side(shape.spline([(z, y, 0) for z, y in shape.BONNET], 60)[:, :2], 0, s)) / 1e3)
        q += chain(np.array(shape.on_side(shape.spaced(shape.COWL, 60), 0, s)) / 1e3)
        q += chain(np.array(shape.on_side(shape.spaced(shape.outline(shape.VENT), 40, True), 0, s)) / 1e3, True)
        q += chain([shape.tail(s * x, y) / 1e3 for x, y in shape.spline([(x, y, 0) for x, y in shape.LID], 50)[:, :2]])
    return np.array(q, float)


def hooked(u, v):
    """Inside the party's sign about (0, 0), its cross 5 units long and wide, standing on its point."""
    k = np.sqrt(0.5)
    x, y = (u + v) * k, (v - u) * k
    inside = np.maximum(np.abs(x), np.abs(y)) < 2.5
    bars = (np.abs(x) < 0.5) | (np.abs(y) < 0.5)
    hooks = (y > 1.5) & (x > 0) | (x > 1.5) & (y < 0) | (y < -1.5) & (x < 0) | (x < -1.5) & (y > 0)
    return inside & (bars | hooks)


def painted(p, n, ids, names, ao, d, noise, letters, keep=None):
    noise = askew(noise)
    part = np.array([x[0] for x in names])[ids].astype(str)
    kind = np.array([x[1] for x in names])[ids]
    level = np.array([x[2] for x in names])[ids]
    frame = np.char.partition(part, '__')[:, 0]
    piece = np.char.partition(part, '__')[:, 2]
    fixed = ~np.isin(frame, ('WHEEL', 'SWHEEL'))
    x, y, z = p.T
    mm = d * 1e3
    big, mid, fine, grit = noise(p, 4, 0), noise(p, 22, 1), noise(p, 110, 2), noise(p, 520, 3)
    run = noise(p * (1, 0.08, 1), 62, 4)                       # what rain leaves on standing sheets
    c = np.zeros((len(p), 3))
    for k, v in BASE.items():
        c[kind == k] = v
    ny = n[:, 1]
    up = np.clip(ny, 0, 1)
    P, chrome, cloth, black = kind == 'Paint', kind == 'Chrome', np.isin(kind, ('Cloth', 'Seat')), kind == 'Black'
    room = np.isin(frame, CABIN) | np.char.startswith(frame, 'DOOR') & np.isin(piece, ('card', 'wood', 'inside', 'knob', 'pocket', 'piping', 'armrest'))
    gloss_ = P | (kind == 'Wheel')
    relief, slot = np.zeros(len(p)), np.zeros(len(p))
    c *= np.where(gloss_, 0.95 + 0.05 * big + 0.03 * mid, 0.92 + 0.10 * big + 0.08 * mid + 0.05 * (grit - 0.5))[:, None]

    # ---- black gloss: what it mirrors is painted on, softly (the other maps add the sun)
    e = ny + 0.05 * (noise(p, 1.3, 15) - 0.5)
    sky = ss(-0.04, 0.34, e)[:, None] * mix(np.full((len(p), 3), (62.0, 65, 69)), (20, 23, 27), ss(0.34, 0.86, e))
    road = (ss(-0.05, -0.5, e) * 0.8)[:, None] * np.array((16.0, 15, 13))
    line = np.exp(-((e - 0.40) / 0.10) ** 2)[:, None] * np.array((26.0, 27, 28))
    ends = 0.22 * ss(0.25, 0.85, np.abs(n[:, 2]))
    c[gloss_] = (c + (sky + line) * (0.46 - 0.8 * ends)[:, None] * np.where(room, 0.5, 1.0)[:, None] + road)[gloss_]
    dull = ss(0.55, 0.85, 0.7 * noise(p, 5, 14) + 0.3 * big)
    c[P] = mix(c, (52, 52, 51), 0.10 * dull)[P]
    streak = ss(0.66, 0.92, run) * (1 - up) * (np.abs(ny) < 0.6) * fixed
    c[P] = mix(c, (70, 65, 57), 0.08 * streak)[P]

    # ---- joints
    body = np.flatnonzero(P & (piece == 'skin'))
    if len(body):
        q = joints()
        s = nearest(p[body], q[:, 0], q[:, 1], 0.014)[0] * 1e3
        wide = np.where(level[body] > 0, 2.4, 1.35)                  # (a line thinner than a texel looks like a rope)
        k = ss(3.0 * wide, 1.7 * wide, s)
        c[body] = mix(mix(c[body], (4, 4, 5), 0.95 * k), (80, 81, 82), 0.16 * ss(4.2, 5.4, s) * ss(9.0, 7.0, s))
        relief[body] -= 0.0030 * k
        slot[body] = k
    far = np.char.startswith(frame, 'DOOR') & (piece == 'panel')
    c[far] = mix(c, (74, 75, 76), 0.20 * ss(5, 1, mm))[far]

    # ---- a little wear: edges rubbed grey, rust low down
    rub = ss(5.0, 0.8, mm) * ss(0.35, 0.75, 0.6 * mid + 0.4 * fine)
    c[gloss_] = mix(c, (92, 91, 90), 0.20 * rub)[gloss_]
    rust = ss(0.74, 0.86, 0.5 * mid + 0.5 * fine) * 0.40 * ss(0.38, 0.22, y) * fixed
    c[P] = mix(c, (88, 54, 34), 0.5 * rust)[P]
    c[black] = mix(c, (88, 86, 82), 0.28 * ss(3.0, 0.5, mm) * ss(0.3, 0.6, mid))[black]
    ch = kind == 'Chassis'
    c[ch] = mix(c, (86, 60, 42), 0.35 * ss(0.48, 0.75, 0.6 * mid + 0.4 * fine))[ch]

    # ---- chrome: sky above, ground below, a dark line between
    k = chrome | (kind == 'Steel')
    if k.any():
        v = ny[k]
        q = mix(np.full((k.sum(), 3), (136.0, 138, 139)), (206, 209, 211), ss(0.08, 0.70, v))
        q = mix(mix(q, (58, 56, 54), ss(-0.05, -0.30, v)), (108, 102, 92), ss(-0.35, -0.85, v))
        q = np.where(chrome[k][:, None], q, 0.55 * q + 0.45 * 128)
        q = mix(q, (112, 107, 100), 0.16 * ss(0.45, 0.8, 0.6 * mid[k] + 0.4 * big[k]))
        c[k] = mix(q, (96, 70, 50), 0.35 * ss(0.72, 0.82, 0.45 * fine[k] + 0.35 * grit[k] + 0.2 * mid[k]))

    # ---- grey cloth with a flecked weave; the seats have broad stripes along their pipes
    if cloth.any():
        weave = 0.5 + 0.25 * np.sin(p @ (2400, 500, 0)) + 0.25 * np.sin(p @ (0, 1900, 1900))
        fleck = 0.80 + 0.14 * weave + 0.26 * (noise(p, 420, 32) - 0.35)
        c[cloth] = (c * fleck[:, None])[cloth]
        relief[cloth] += (0.00035 * (weave - 0.5) + 0.0003 * (fine - 0.5))[cloth]
        over = (kind == 'Cloth') & (ny < -0.45)                               # paler overhead, darker by the feet
        c[over] = np.array((138, 134, 125.0)) * (0.90 + 0.14 * mid[over])[:, None]
        c[cloth] = mix(c, (62, 58, 52), 0.35 * ss(0.62, 0.42, y) * (kind == 'Cloth'))[cloth]
        trim = (piece == 'cushionpiping') | (piece == 'backpiping') | (piece == 'piping') | (piece == 'bows')
        c[trim] *= 0.66
        k = np.flatnonzero((piece == 'card') & (level > 0))
        if len(k):
            s = np.abs(y[k] - 0.700) * 1e3
            c[k] = mix(c[k], (52, 50, 46), 0.7 * ss(4.4, 2.0, s) * (z[k] < 0.48) * (z[k] > -0.87))
    k = kind == 'Seat'
    if k.any():
        x0 = np.select([frame == 'sed04', frame == 'sed03'], [-0.520, 0.034], -0.614)
        wide = np.where(frame == 'sed04', 1.040 / 9, 0.592 / 6)
        t = ((x - x0) % wide) / wide
        pipe = np.abs(t - 0.5) * 2                                          # 0 at a pipe's middle, 1 in the furrow
        flat = (np.abs(n[:, 0]) < 0.5) & (piece != 'arm')
        c[k] = (c * np.where(flat, 1.05 - 0.42 * pipe ** 8, 0.90)[:, None])[k]
        c[k] = mix(c, (134, 116, 92), 0.30 * (flat & (np.abs(t - 0.5) < 0.16)))[k]      # the brown stripes of the weave
        relief[k] -= (0.0025 * pipe ** 10 * flat)[k]
        c[k] = mix(c, (72, 68, 60), 0.25 * ss(0.52, 0.80, 0.6 * mid + 0.4 * big))[k]
    k = piece == 'floor'
    k &= frame == 'Plech01'
    if k.any():                                                             # a dark carpet, worn in front of the seats
        c[k] = mix(np.full((len(p), 3), (52.0, 51, 50)) * (0.75 + 0.5 * fine)[:, None], (92, 86, 76), 0.25 * ss(0.35, 0.8, 0.5 * mid + 0.5 * big))[k]
        relief[k] += 0.0008 * (fine[k] - 0.5)

    # ---- wheels
    r, a = np.hypot(y, z), np.arctan2(y, z)
    k = (kind == 'Rubber') & (frame == 'WHEEL')
    if k.any():
        for at in (0.228, 0.272, 0.322):
            g = k * ss(0.0026, 0.0009, np.abs(r - at))
            c = mix(c, (20, 20, 19), 0.6 * g)
            relief += 0.0012 * g
        side = k & (r < 0.350)
        c[side] = mix(c, (80, 76, 68), 0.18 * ss(0.40, 0.75, 0.5 * mid + 0.5 * big))[side]
        tread = r >= 0.352
        w = (a / (2 * np.pi) * 84) % 1
        off = x + 0.022                                                     # the tread's middle (the wheel's outside is to the left)
        off = np.where(np.abs(off) < 0.2, off, 0)
        zig = np.abs(w - 0.5) * 0.012
        v = (off + zig) * 1e3
        cut = np.minimum.reduce([np.abs(v - q) for q in (-41, -15, 11, 37)])
        groove = k * tread * np.maximum(ss(4.4, 2.8, cut), (np.abs(off) > 0.052) * ss(0.16, 0.10, np.abs(w - 0.25)))
        c[k & tread] = mix(mix(c, (78, 75, 68), 0.40 * ss(0.3, 0.65, 0.5 * mid + 0.5 * fine)), (12, 12, 11), 0.85 * groove)[k & tread]
        relief -= 0.0060 * groove
        slot = np.maximum(slot, groove)
    k = part == 'WHEEL__disc'
    if k.any():
        turn = np.abs((np.degrees(a) + 22.5) % 45 - 22.5) * np.radians(1) * r   # eight slots at the edge
        s = np.maximum(turn - 0.022, np.abs(r - 0.181) - 0.0075)
        g = k * ss(0.0016, -0.0008, s)
        c = mix(c, (5, 5, 5), 0.95 * g)
        relief -= 0.004 * g
        slot = np.maximum(slot, g)
    k = part == 'WHEEL__cap'
    if k.any():                                                             # a red ring and the maker's wheel with its bolt, pressed in
        g = k * np.maximum(ss(0.0022, 0.0010, np.abs(r - 0.040)), (np.abs(y) < 0.0035) * (np.abs(z) < 0.056))
        c = mix(c, (128, 26, 20), 0.75 * g)
        relief -= 0.0008 * g
        relief += 0.0010 * k * ss(0.002, 0.0008, np.abs(r - 0.112))

    # ---- grille, louvres, name
    k = piece == 'bars'
    if k.any():                                                             # dark between the bars, where nothing but the road's dirt gets
        m = np.where(level == 0, 20, 12)
        pitch = 0.344 / m
        t = np.abs(x) - 0.008
        deep = np.abs(t - (np.floor(t / pitch) + 0.5) * pitch)
        c = mix(c, (22, 21, 20), (0.92 * ss(0.0006, 0.0022, deep) * k))
    k = (piece == 'grilleback')
    c[k] = 7
    k &= level > 1
    if k.any():
        s = np.abs(np.abs(x) - 0.008 + 0.0086) % 0.0287
        c[k & (np.minimum(s, 0.0287 - s) < 0.0062) & (np.abs(x) > 0.014)] = (126, 127, 126)
    k = piece == 'louvreback'
    c[k] = 9
    z_ = z * 1e3
    lo, hi = (np.interp(z_, [q[0] for q in shape.LOUVRE[::-1]], [q[i] for q in shape.LOUVRE[::-1]]) for i in (1, 2))
    k &= level > 0
    if k.any():
        t = (y * 1e3 - lo) / (hi - lo)
        step = (A + 36 - shape.LOUVRE[-1][0]) / 10
        s = (A + 36 - z_) % step
        on = (np.minimum(s, step - s) < 4.5) | (np.minimum(np.abs(t - 1 / 3), np.abs(t - 2 / 3)) < 0.06) | (t < 0.12) & (level > 1) | (t > 0.88) & (level > 1)
        c[k & on] = (150, 151, 149)
    k = np.flatnonzero((piece == 'name') & (np.abs(n[:, 0]) > 0.5))
    if len(k):
        im = letters('A D M I R A L')
        tall = 0.021
        wide = 0.190
        u = np.sign(n[k, 0]) * (z[k] - (A + 168) / 1e3)
        ink = writing(im, u + wide / 2, y[k] - (lo[k] + hi[k]) / 2e3 + tall / 2, wide, tall)
        c[k] = mix(c[k], (196, 196, 190), ink)
        relief[k] += 0.0008 * ink

    # ---- lamps
    k = (piece == 'lens') & (kind == 'Lens')
    if k.any():
        u, v = np.abs(x) - 0.378, y - 0.890
        s = np.hypot(u, v) / 0.100
        ribs = np.sin(u * 620)
        q = np.full((len(p), 3), (176.0, 178, 170)) * (0.84 + 0.14 * ribs)[:, None]
        q = mix(q, (236, 236, 222), 0.70 * ss(0.42, 0.08, np.hypot(u + 0.018, v - 0.022) / 0.100))
        q = mix(q, (72, 73, 70), 0.75 * ss(0.62, 1.0, s))
        c[k] = q[k]
        relief[k] += 0.0007 * ribs[k]
    k = (kind == 'Ivory') & np.char.startswith(frame, 'blinkr')
    c[k] = np.array((196, 192, 176.0)) * (0.86 + 0.16 * np.sin(y[k] * 900))[:, None]
    for name, mid_, size in (('Cylinder10__glass', 1.262, 0.053), ('Cylinder13__glass', 1.262, 0.053), ('Mesh03__mirrorglass', 1.428, 0.043)):
        k = part == name
        t = np.clip((y[k] - mid_) / size, -1, 1) * 42
        c[k] = np.stack((116 + t, 122 + t, 128 + t), 1)
    k = (kind == 'Red') & ~np.isin(piece, ('name',))
    c[k] = mix(c * (0.84 + 0.28 * np.sin(y * 1300))[:, None], (205, 92, 76), 0.25 * ss(0.62, 0.8, mid))[k]

    # ---- the dashboard's dials, seen by the driver: u to the right
    pale, ink_ = np.array((208.0, 205, 190)), (30, 29, 28)

    def face(name, x0, y0):
        k = np.flatnonzero((part == name) & (n[:, 2] < -0.6))
        return k, x[k] - x0, y[k] - y0

    def words(q, u, v, text, tall, most=9.0):
        im = letters(text)
        wide = min(tall * im.shape[1] / im.shape[0], most)
        return mix(q, ink_, 0.9 * writing(im, u + wide / 2, v + tall / 2, wide, tall))
    k, u, v = face('Mesh03__speedo', -0.140, 1.078)
    if len(k):
        q = np.tile(pale, (len(k), 1))
        rr, ang = np.hypot(u, v), np.degrees(np.arctan2(u, v))
        first, step = -130.0, 260 / 14                                      # degrees at 0, and for 10 km/h
        t = (ang - first) / step
        on = np.abs(ang) < 131
        for part_, inner, w in ((1.0, 0.046, 0.0009), (0.5, 0.050, 0.0006)):
            off = np.abs(t / part_ - np.round(t / part_)) * part_ * np.radians(step) * rr
            q = mix(q, ink_, on * ss(w * 1.3, w * 0.7, off) * (rr > inner) * (rr < 0.055))
        for value in range(0, 141, 20):
            w = np.radians(first + step * value / 10)
            q = words(q, u - 0.0375 * np.sin(w), v - 0.0375 * np.cos(w), str(value), 0.0082)
        q = mix(q, (28, 28, 29), ss(0.0262, 0.0252, rr))
        q = mix(q, pale, (np.abs(u) < 0.014) * (np.abs(v + 0.011) < 0.0042))
        q = words(q, u, v + 0.011, '21406', 0.0058)
        q = mix(q, pale, 0.9 * writing(letters('KM'), u + 0.005, v - 0.009, 0.010, 0.0055))
        w = np.radians(first)
        across, along = np.abs(u * np.cos(w) - v * np.sin(w)), u * np.sin(w) + v * np.cos(w)
        q = mix(q, (176, 38, 26), ss(0.0016, 0.0009, across) * (along > -0.008) * (along < 0.050))
        q[rr < 0.005] = (110, 110, 108)
        c[k] = q
    k, u, v = face('Mesh03__gauges', 0.140, 1.078)
    if len(k):
        q = np.tile(pale, (len(k), 1))
        for v0, text, sign in ((0.021, 'OELDRUCK', 1), (-0.021, 'BENZIN', -1)):
            bar = (np.abs(v - v0) < 0.0032) & (np.abs(u) < 0.032)
            q = mix(q, (26, 26, 27), bar * 1.0)
            q = mix(q, (176, 38, 26), (np.abs(u - 0.011 * sign) < 0.0010) * (np.abs(v - v0) < 0.0062))
            q = words(q, u, v - v0 - 0.0125 * sign, text, 0.0050)
            q = words(q, u, v - v0 + 0.0100 * sign, '0  2  4  6' if sign > 0 else '0  1/2  1', 0.0052)
        c[k] = q
    k, u, v = face('Mesh03__clock', 0.434, 1.080)
    if len(k):
        q = np.tile(pale, (len(k), 1))
        for hour in range(1, 13):
            w = np.radians(30 * hour)
            m = 0.045 / max(abs(np.sin(w)), abs(np.cos(w)))
            q = words(q, u - m * np.sin(w), v - m * np.cos(w), str(hour), 0.0082)
        q = mix(q, (22, 22, 23), (np.maximum(np.abs(u), np.abs(v)) < 0.031) * 1.0)
        for degrees, far_, w_ in ((305, 0.019, 0.0017), (48, 0.027, 0.0012)):
            w = np.radians(degrees)
            across, along = np.abs(u * np.cos(w) - v * np.sin(w)), u * np.sin(w) + v * np.cos(w)
            q = mix(q, (226, 224, 210), (across < w_) * (along > -0.005) * (along < far_))
        c[k] = q
    k, u, v = face('Mesh03__fuel', -0.518, 1.076)
    if len(k):
        q = np.tile(pale, (len(k), 1))
        q = mix(q, (26, 26, 27), (np.abs(v) < 0.006) * (np.abs(u) < 0.023))
        q = words(words(q, u, v - 0.022, 'WASSER', 0.0055), u, v + 0.021, '50   90', 0.0060)
        q = mix(q, (176, 38, 26), (np.abs(u - 0.004) < 0.0009) * (np.abs(v) < 0.009))
        c[k] = q
    k, u, v = face('Mesh03__badge', 0.0, 1.032)
    if len(k):
        rr = np.hypot(u, v)
        on = ss(0.0026, 0.0015, np.abs(rr - 0.019)) + (np.abs(v) < 0.0016) * (np.abs(u) < 0.029)
        c[k] = mix(c[k], (176, 176, 170), np.clip(on, 0, 1))
    k = part == 'SWHEEL__dial'
    if k.any():
        rr = np.hypot(x, y)
        c[k] = mix(mix(np.tile(pale, (len(p), 1)), (120, 118, 110), ss(0.0016, 0.0008, np.abs(rr - 0.030))), (150, 28, 22), (rr < 0.007) * 1.0)[k]

    # ---- the plates: black with pale numbers, as the car in the old game has them
    k = kind == 'Plate'
    if k.any():
        im = letters(NUMBER)
        tall = 0.076
        wide = min(tall * im.shape[1] / im.shape[0], 0.415)
        for name, mid_, way in (('Rectangle01__plate', 0.416, -1), ('Rectangle02__plate', 0.546, 1)):
            q = np.flatnonzero((part == name) & (n[:, 2] * -way > 0.3))
            if len(q):
                ink = writing(im, x[q] * way + wide / 2, (y[q] - mid_) * (1.0 if way < 0 else 1.10) + tall / 2, wide, tall)
                c[q] = mix(c[q], (204, 202, 192), ink * (0.90 + 0.10 * ss(0.25, 0.6, mid[q])))
                relief[q] += 0.0010 * ink
                edge = np.maximum(np.abs(x[q]) - 0.226, np.abs(y[q] - mid_) - (0.049 if way < 0 else 0.051))
                c[q] = mix(c[q], (190, 188, 180), 0.9 * ss(0.0026, 0.0014, np.abs(edge)))
        k = part == 'Rectangle01__rim'
        c[k] = (20, 20, 21)

    # ---- the flags on the wings: red cloth, white disc, the party's sign, a hem
    k = np.flatnonzero(kind == 'Flag')
    if len(k):
        way = np.sign(n[k, 0])
        u, t = way * (z[k] - (A + 6 - 7 - 150) / 1e3), (A + 6 - 7 - z[k] * 1e3) / 300
        v = y[k] - (912 + 150 + 102.5 - 16 * t * t) / 1e3
        q = c[k] * (0.90 + 0.10 * np.sin(u * 2600) * np.sin(v * 2600))[:, None]
        q = mix(q, (204, 200, 190), ss(0.0725, 0.0705, np.hypot(u, v)))
        q = mix(q, (20, 20, 20), hooked(u / 0.0190, v / 0.0190) * (np.hypot(u, v) < 0.071) * 1.0)
        q = mix(q, (92, 12, 11), 0.6 * ss(0.0016, 0.0008, np.abs(np.maximum(np.abs(u) - 0.143, np.abs(v) - 0.096))))
        fold = np.sin(t * 9 + 0.6)
        c[k] = q * (0.92 + 0.14 * fold * way)[:, None]
        relief[k] += 0.0002 * (fine[k] - 0.5)

    # ---- dust from the road, thin: below, behind the wheels, on what lies flat
    low = np.where(fixed, ss(0.62, 0.24, y), 0.30)
    much = np.where(np.isin(kind, ('Lens', 'Red', 'Plate', 'Flag', 'Ivory')), 0.3, 1.0) * np.where(room, 0.25, 1.0) * np.where(chrome, 0.5, 1.0)
    behind = ss(0.45, 0.0, np.abs(z - 0.95)) + ss(0.55, 0.0, np.abs(z + 2.1))
    dust = (0.015 + 0.24 * low * ss(0.0, 0.85, 0.7 * big + 0.3 * mid) + 0.03 * up * ss(0.35, 0.75, big)) * much
    dust += 0.10 * np.where(fixed & ~room, behind, 0) * ss(0.66, 0.26, y) * ss(0.0, 0.8, 0.6 * big + 0.4 * mid)
    splash = ss(0.64, 0.78, 0.5 * noise(p, 45, 11) + 0.5 * fine) * low * much
    dust = np.clip(dust + 0.10 * splash, 0, 0.7) * (0.5 + 0.5 * np.clip(ao, 0, 1))
    c = mix(c, np.array((134.0, 119, 94)) * (0.86 + 0.25 * fine[:, None]), dust)

    # ---- grime in the corners, light from above; in the closed cabin nearly all is hidden: do not let it go black
    c = mix(c, (15, 14, 13), 0.42 * ss(0.50, 0.10, ao) * np.where(room, 0.5, 1.0))
    open_ = np.where(room, np.clip(ao * 1.3 + 0.28, 0, 1), ao)
    c *= ((0.36 + 0.64 * open_ ** 1.05) * (0.95 + 0.12 * ny))[:, None]
    shine = np.clip(n @ np.array((-0.3, 0.85, 0.42)), 0, 1) ** 9 * ao
    c += (shine * np.where(P & ~room, 12, np.where(chrome, 12, 2)))[:, None] * np.array((0.97, 0.99, 1.0))

    if keep is not None:
        # The highlight: strength and roughness by what the texel is of
        light, rough = np.full(len(p), 0.10), np.full(len(p), 0.75)
        for k_, l, r_ in (('Paint', 0.42, 0.24), ('Wheel', 0.38, 0.28), ('Chrome', 0.70, 0.20), ('Steel', 0.55, 0.25), ('Cloth', 0.05, 0.85), ('Seat', 0.05, 0.85), ('Chassis', 0.10, 0.72),
                          ('Rubber', 0.08, 0.68), ('Black', 0.24, 0.40), ('Lens', 0.62, 0.18), ('Red', 0.50, 0.22), ('Plate', 0.28, 0.35), ('Ivory', 0.38, 0.28), ('Flag', 0.05, 0.80)):
            k = kind == k_
            light[k], rough[k] = l, r_
        light *= 0.88 + 0.24 * mid
        light *= 1 - 0.30 * dull * P
        rough += 0.10 * dull * P + 0.05 * (fine - 0.5)
        light *= (1 - 0.80 * np.clip(dust * 1.3, 0, 1)) * (1 - 0.95 * slot) * np.clip(ao, 0, 1) ** 0.8
        rough += 0.30 * dust
        keep['light'] = np.repeat(light[:, None], 3, 1)
        keep['gloss'] = np.clip(-0.4 * np.log2(np.clip(rough, 0.16, 1)), 0, 1)      # docs/Weapon_Pipeline.md: the gloss for a roughness
        keep['relief'] = relief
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
    metal = ~np.isin(kind, ('Cloth', 'Rubber', 'Seat'))
    c = mix(c, rust * 0.80, np.where(metal, 0.72 * ss(0.42, 0.64, soft), 0.10))
    c = mix(c, (15, 14, 13), 0.75 * ss(0.50, 0.68, 0.6 * noise(p, 6, 23) + 0.4 * mid))
    return mix(c, (96, 92, 86), 0.34 * np.clip(n[:, 1], 0, 1) * ss(0.52, 0.75, 0.5 * mid + 0.5 * fine) * ao)
