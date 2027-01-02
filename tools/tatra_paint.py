"""What is painted where on the Tatra 57 A roadster (tools/build_tatra.py): light blue gloss, chrome, tan leather, the wooden dashboard with its dial, the hood's canvas, plates, tyres, dust.

Places are in metres in the game's axes (x right, y up, z ahead), in the car or about a moving part's own frame. Colours are 0 to 255. The picture is complete without the
other two maps; `keep` gets what those are made of, for every texel: relief in metres, the highlight's colour and its gloss. A civilian's car that is driven: clean, with dust and a few chips.
"""
import numpy as np

import tatra_source as shape
from jeep_paint import askew, mix, writing
from surf import near as nearest, ss

NUMBER = 'FL - 306 452'                                     # as on the game's own Tatra
BLUE = (60, 108, 156)
BASE = {'Paint': BLUE, 'Cloth': (152, 127, 97), 'Seat': (146, 117, 85), 'Chassis': (42, 40, 37), 'Chrome': (160, 160, 156), 'Rubber': (40, 39, 38), 'Wheel': (55, 101, 147),
        'Black': (32, 31, 31), 'Lens': (184, 184, 172), 'Red': (122, 20, 15), 'Amber': (176, 74, 14), 'Plate': (186, 184, 172), 'Steel': (112, 116, 116), 'Ivory': (24, 24, 25), 'Wood': (92, 58, 34),
        'Hood': (146, 134, 108)}
CABIN = ('Mesh06', 'Mesh08', 'Mesh09', 'Object04', 'SWHEEL', 'Prism01', 'pedal00')
ROOM = ('card', 'rim', 'lock', 'inside', 'strap', 'pocket', 'hem', 'rest', 'welt')
A = shape.AXLE


def chain(P, closed=False):
    P = [tuple(p) for p in P]
    return list(zip(P[:-1], P[1:])) + ([(P[-1], P[0])] if closed else [])


def joints():
    """The gap behind the bonnet, and the joint where the front wing's rear part is bolted on."""
    q, w = [], []
    M = shape.net(shape.front(), 200, 60)
    for s in (1, -1):
        q += chain(np.array(shape.on_side(shape.spline([(z, y, 0) for z, y in shape.BONNET], 60)[:, :2], 0, s)) / 1e3)
        q += chain(np.array([shape.on_top(x, A - 796 + 6 * (x / 418) ** 2) for x in np.linspace(-418, 418, 40)]) / 1e3) if s > 0 else []
        i = int(np.abs(M[:, 30, 2] - (A - 585)).argmin())    # across the wing, from the seam to its lower edge
        w += chain(M[i, 2:] * (s, 1, 1) / 1e3)
    return np.array(q, float), np.array(w, float)


def beside(p, n, q, reach=0.016):
    """How far each point is from the line of segments q along the sheet: a flat face cuts below the true surface, where the line is."""
    d, i = nearest(p, q[:, 0], q[:, 1], reach)
    k = np.flatnonzero(i >= 0)
    A_, u = q[i[k], 0], q[i[k], 1] - q[i[k], 0]
    v = p[k] - A_
    v = v - u * np.clip((v * u).sum(1) / np.maximum((u * u).sum(1), 1e-18), 0, 1)[:, None]
    v = v - n[k] * (v * n[k]).sum(1)[:, None]
    d = np.full(len(p), reach)
    d[k] = np.linalg.norm(v, axis=1)
    return d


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
    P, chrome, black = kind == 'Paint', kind == 'Chrome', kind == 'Black'
    leather = np.isin(kind, ('Cloth', 'Seat'))
    room = np.isin(frame, CABIN) | np.isin(piece, ROOM) & np.isin(frame, ('DOOR00', 'DOOR01', 'Mesh05', 'Mesh07'))
    gloss_ = P | (kind == 'Wheel')
    relief, slot = np.zeros(len(p)), np.zeros(len(p))
    c *= np.where(gloss_, 0.96 + 0.06 * big + 0.03 * mid, 0.92 + 0.10 * big + 0.08 * mid + 0.05 * (grit - 0.5))[:, None]

    # ---- blue gloss: what it mirrors is painted on, softly (the other maps add the sun)
    e = ny + 0.05 * (noise(p, 1.3, 15) - 0.5)
    sky = ss(-0.04, 0.34, e)[:, None] * mix(np.full((len(p), 3), (40.0, 46, 50)), (14, 17, 20), ss(0.34, 0.86, e))
    line = np.exp(-((e - 0.42) / 0.13) ** 2)[:, None] * np.array((17.0, 19, 20))
    c[gloss_] = (c + (sky + line) * 0.42 - (ss(-0.05, -0.6, e) * 0.16)[:, None] * c)[gloss_]
    dull = ss(0.55, 0.85, 0.7 * noise(p, 5, 14) + 0.3 * big)   # where the sun has bleached it
    c[P] = mix(c, (92, 128, 160), 0.14 * dull * (0.4 + 0.6 * up))[P]
    streak = ss(0.66, 0.92, run) * (1 - up) * (np.abs(ny) < 0.6) * fixed
    c[P] = mix(c, (88, 92, 90), 0.10 * streak)[P]

    # ---- joints
    lines = joints()
    for which, q in ((piece == 'skin', lines[0]), (np.isin(frame, ('Loft01', 'Loft06')) & (piece == 'wing'), lines[1])):
        body = np.flatnonzero(P & which)
        if len(body):
            s = beside(p[body], n[body], q) * 1e3
            wide = np.where(level[body] > 0, 2.4, 1.3)          # (a line thinner than a texel looks like a rope)
            k = ss(3.0 * wide, 1.7 * wide, s)
            c[body] = mix(mix(c[body], (12, 20, 30), 0.90 * k), (118, 150, 178), 0.14 * ss(4.2, 5.4, s) * ss(9.0, 7.0, s))
            relief[body] -= 0.0025 * k
            slot[body] = k
    far = np.char.startswith(frame, 'DOOR') & (piece == 'panel')
    c[far] = mix(c, (104, 138, 168), 0.25 * ss(5, 1, mm))[far]
    k = far & (level > 1)
    c[k] = mix(c, (14, 24, 36), 0.75 * ss(9, 4, mm))[k]

    # ---- a little wear: edges rubbed, chips where stones hit, rust low down
    rub = ss(5.0, 0.8, mm) * ss(0.40, 0.78, 0.6 * mid + 0.4 * fine)
    c[gloss_] = mix(c, (120, 140, 156), 0.28 * rub)[gloss_]
    chip = ss(0.79, 0.83, 0.45 * fine + 0.55 * noise(p, 230, 24)) * (0.15 + ss(0.55, 0.25, y)) * np.where(fixed, 1, 0.5)
    c[gloss_] = mix(c, (74, 56, 44), 0.75 * np.clip(chip, 0, 1))[gloss_]
    rust = ss(0.72, 0.86, 0.5 * mid + 0.5 * fine) * 0.45 * ss(0.38, 0.22, y) * fixed
    c[P] = mix(c, (98, 62, 40), 0.55 * rust)[P]
    c[black] = mix(c, (88, 86, 82), 0.28 * ss(3.0, 0.5, mm) * ss(0.3, 0.6, mid))[black]
    ch = kind == 'Chassis'
    c[ch] = mix(c, (86, 60, 42), 0.35 * ss(0.48, 0.75, 0.6 * mid + 0.4 * fine))[ch]

    # ---- chrome: sky above, ground below, a dark line between
    k = chrome
    if k.any():
        v = ny[k]
        q = mix(np.full((k.sum(), 3), (136.0, 138, 139)), (206, 209, 211), ss(0.08, 0.70, v))
        q = mix(mix(q, (58, 56, 54), ss(-0.05, -0.30, v)), (108, 102, 92), ss(-0.35, -0.85, v))
        q = mix(q, (112, 107, 100), 0.16 * ss(0.45, 0.8, 0.6 * mid[k] + 0.4 * big[k]))
        c[k] = mix(q, (96, 70, 50), 0.35 * ss(0.72, 0.82, 0.45 * fine[k] + 0.35 * grit[k] + 0.2 * mid[k]))

    # ---- tan leather: a fine grain, darker in the furrows between the pipes, polished where one sits
    if leather.any():
        grain = noise(p, 640, 32)
        c[leather] = (c * (0.94 + 0.12 * grain)[:, None])[leather]
        relief[leather] += (0.00030 * (grain - 0.5))[leather]
        crease = ss(0.055, 0.02, np.abs(noise(p * (1, 1, 1.5), 14, 33) - 0.5)) * ss(0.45, 0.65, mid) * (kind == 'Seat')
        c = mix(c, (96, 70, 46), 0.13 * crease)
        relief -= 0.0005 * crease
        c[leather] = mix(c, (88, 66, 46), 0.40 * ss(0.58, 0.36, y) * (kind == 'Cloth'))[leather]
        trim = np.isin(piece, ('rim', 'welt')) | np.char.endswith(piece, 'piping')
        c[trim & leather] *= 0.72
        k = np.flatnonzero((piece == 'card') & (level > 0))
        if len(k):                                                          # the pocket, painted where it is not built
            s = np.abs(y[k] - 0.722) * 1e3
            c[k] = mix(c[k], (74, 56, 40), 0.7 * ss(4.4, 2.0, s) * (z[k] < (A - 1130) / 1e3) * (z[k] > (A - 1575) / 1e3))
        k = piece == 'pocket'
        if k.any():                                                         # gathered by its hem
            w = np.sin(z * 300 + 5 * noise(p, 9, 34)) * ss(0.54, 0.72, y)
            c[k] = (c * (1 + 0.16 * w)[:, None])[k]
            relief[k] += (0.0025 * w)[k]
    seats = {'Mesh08': (0.006, 0.550 / 4), 'Object04': (-0.430, 0.860 / 6)}
    for name, (x0, wide) in seats.items():
        k = (frame == name) & np.isin(piece, ('rcushion', 'rback', 'lcushion', 'lback', 'cushion', 'back'))
        if k.any():
            t = (((np.abs(x) if name == 'Mesh08' else x) - x0) % wide) / wide
            pipe = np.abs(t - 0.5) * 2                                      # 0 at a pipe's middle, 1 in the furrow
            flat = np.abs(n[:, 0]) < 0.5
            c[k] = (c * np.where(flat, 1.05 - 0.40 * pipe ** 14, 0.92)[:, None])[k]
            relief[k] -= (0.0025 * pipe ** 16 * flat)[k]
            c[k] = mix(c, (108, 80, 52), 0.22 * ss(0.50, 0.80, 0.4 * mid + 0.6 * big))[k]
    k = np.isin(part, ('Mesh06__floor', 'Mesh09__tunnel'))
    if k.any():                                                             # a dark carpet, trodden in front of the seats
        c[k] = mix(np.full((len(p), 3), (50.0, 48, 46)) * (0.75 + 0.5 * fine)[:, None], (104, 94, 78), 0.35 * ss(0.35, 0.8, 0.5 * mid + 0.5 * big))[k]
        relief[k] += 0.0008 * (fine[k] - 0.5)

    # ---- the hood: canvas with sewn seams
    k = kind == 'Hood'
    if k.any():
        weave = 0.5 + 0.25 * np.sin(x * 2600) + 0.25 * np.sin((y - z) * 1900)
        c[k] = (c * (0.90 + 0.10 * weave + 0.08 * (fine - 0.35))[:, None])[k]
        fold = np.sin((y * 1.0 + z * 0.45) * 95 + 4 * noise(p, 6, 35) + 2.2 * np.sin(x * 5))
        c[k] = (c * (1 + 0.06 * fold)[:, None])[k]
        relief[k] += (0.0004 * (weave - 0.5) + 0.0016 * fold)[k]
        for at in (0.0, 0.46):
            s = np.abs(np.abs(x) - at) * 1e3
            c[k] = mix(c, (92, 82, 64), 0.6 * ss(3.2, 1.6, s))[k]
            c[k] = mix(c, (176, 166, 140), 0.5 * ss(1.8, 0.8, np.abs(s - 7)) * (((y - z) * 1e3 % 9) < 5.5))[k]

    # ---- the dashboard's wood: long dark veins
    k = kind == 'Wood'
    if k.any():
        vein = noise(p * (0.10, 1, 1), 150, 36) * 0.6 + noise(p * (0.22, 1, 1), 46, 37) * 0.4
        c[k] = mix(np.array((116.0, 74, 42)) * (0.86 + 0.20 * big)[:, None], (52, 31, 19), 0.9 * ss(0.38, 0.66, vein))[k]
        c[k] = mix(c, (30, 20, 14), 0.5 * ss(4, 1, mm))[k]

    # ---- tyres and wheels; the spare one in the tail about its own axis
    spare = (frame == 'Mesh07') & np.char.startswith(piece, 'spare')
    off = np.where(frame == 'WHEEL', -x, 9.0)
    r, a = np.hypot(y, z), np.arctan2(y, z)
    if spare.any():
        q = p[spare] - shape.SPARE_AT / 1e3
        off[spare] = q @ shape.SPARE_OUT
        side = np.cross(shape.SPARE_OUT, (1.0, 0, 0))
        r[spare], a[spare] = np.hypot(q[:, 0], q @ side), np.arctan2(q @ side, q[:, 0])
    k = (kind == 'Rubber') & np.isin(part, ('WHEEL__tire', 'Mesh07__sparetire'))
    if k.any():
        for at in (0.226, 0.262, 0.304):
            g = k * ss(0.0024, 0.0009, np.abs(r - at))
            c = mix(c, (20, 20, 19), 0.6 * g)
            relief += 0.0012 * g
        side = k & (r < 0.322)
        c[side] = mix(c, (84, 79, 70), 0.20 * ss(0.40, 0.75, 0.5 * mid + 0.5 * big))[side]
        im = letters('BATA')
        for t0 in (0.5, 0.5 + np.pi):                                         # the maker's name on the side
            t = (a - t0 + np.pi) % (2 * np.pi) - np.pi
            ink = k * (off > 0.03) * (np.abs(t) < 0.5) * writing(im, t * 0.284 * np.where(frame == 'WHEEL', 1, -1) + 0.060, r - 0.272, 0.120, 0.022)
            c = mix(c, (72, 70, 66), 0.5 * ink)
            relief += 0.0010 * ink
        tread = r >= 0.3245
        w = (a / (2 * np.pi) * 72) % 1
        v = (off + np.abs(w - 0.5) * 0.010) * 1e3
        cut = np.minimum.reduce([np.abs(v - q) for q in (-27, -9, 9, 27)])
        groove = k * tread * np.maximum(ss(3.6, 2.3, cut), (np.abs(off) > 0.036) * ss(0.15, 0.10, np.abs(w - 0.25)))
        c[k & tread] = mix(mix(c, (82, 78, 70), 0.42 * ss(0.3, 0.65, 0.5 * mid + 0.5 * fine)), (13, 13, 12), 0.85 * groove)[k & tread]
        relief -= 0.0050 * groove
        slot = np.maximum(slot, groove)
    k = np.isin(part, ('WHEEL__disc', 'Mesh07__sparedisc'))
    if k.any():
        turn = (np.degrees(a) % (360 / 14) - 180 / 14) * np.radians(1) * r
        if spare.any():                                                       # the slots of the spare wheel start elsewhere: only where they are not cut does it matter
            pass
        g = k * (level > 0) * ss(0.002, -0.001, np.hypot(turn, r - 0.164) - 0.022)
        c = mix(c, (8, 9, 10), 0.95 * g)
        slot = np.maximum(slot, g)
        c = mix(c, (20, 40, 62), 0.45 * k * ss(0.003, 0.001, np.abs(r - 0.198)))
    k = part == 'WHEEL__cap'
    if k.any():
        c = mix(c, (84, 84, 82), 0.7 * k * np.maximum(ss(0.0022, 0.0010, np.abs(r - 0.064)), ss(0.0020, 0.0010, np.abs(r - 0.092))))
    k = np.char.endswith(piece, 'board')
    if k.any():                                                             # ribbed rubber
        w = (np.abs(x) * 1e3 % 15) / 15
        rib = ss(0.16, 0.30, np.abs(w - 0.5))
        c[k] = (c * (0.72 + 0.50 * rib)[:, None])[k]
        c[k] = mix(c, (104, 98, 86), 0.34 * ss(0.35, 0.75, 0.6 * mid + 0.4 * big))[k]
        relief[k] += (0.0014 * rib)[k]
    k = np.isin(part, ('Object04__well', 'Object04__frame', 'Mesh05__arms'))
    c[k] = (np.array((112.0, 116, 116)) * (0.84 + 0.18 * big + 0.10 * mid)[:, None])[k]

    # ---- the grille: its bars in the car's colour; far away they are paint
    k = (piece == 'grilleback')
    c[k] = 9
    k &= level > 1
    if k.any():
        s = (y * 1e3 - 447) % 36
        c[k & (s < 21)] = BLUE
    k = part == 'Mesh07__badge'
    if k.any():
        yy = 0.972 + 0.0
        ink = writing(letters('TATRA'), -x[k] + 0.0205, (y[k] - yy) / 0.94 + 0.0065, 0.041, 0.013)
        q = mix(np.tile((138.0, 20, 16), (k.sum(), 1)), (222, 218, 206), ink)
        c[k] = mix(q, (222, 218, 206), ss(0.0018, 0.0008, np.abs(np.hypot(x[k], (y[k] - yy) / 0.94) - 0.0235)))

    # ---- lamps and mirrors
    k = (piece == 'lens') & (kind == 'Lens')
    if k.any():
        u, v = np.abs(x) - 0.400, y - 0.884
        s = np.hypot(u, v) / 0.103
        ribs = np.sin(u * 620)
        q = np.full((len(p), 3), (202.0, 203, 192)) * (0.88 + 0.12 * ribs)[:, None]
        q = mix(q, (236, 236, 222), 0.70 * ss(0.42, 0.08, np.hypot(u + 0.018, v - 0.022) / 0.103))
        q = mix(q, (96, 97, 92), 0.60 * ss(0.72, 1.0, s))
        c[k] = q[k]
        relief[k] += 0.0007 * ribs[k]
    k = piece == 'glasses'
    t = np.clip((y[k] - 1.216) / 0.046, -1, 1) * 42
    c[k] = np.stack((116 + t, 122 + t, 128 + t), 1)
    k = (kind == 'Amber') | (kind == 'Red') & (piece == 'lens')
    c[k] = mix(c * (0.84 + 0.26 * np.sin(x * 900))[:, None], (236, 170, 120), 0.22 * ss(0.58, 0.8, mid))[k]

    # ---- the dial, seen by the driver: u to the right; black, 0 to 100 km/h round its upper part, a little clock in the lower
    pale = np.array((214.0, 212, 198))
    k = np.flatnonzero((part == 'Mesh06__dial') & (n[:, 2] < -0.6))
    if len(k):
        u, v = x[k] - 0.066, y[k] - 0.952
        q = np.tile((22.0, 22, 23), (len(k), 1))
        rr, ang = np.hypot(u, v), np.degrees(np.arctan2(u, v))
        first, step = -125.0, 25.0                                          # degrees at 0, and for 10 km/h
        t = (ang - first) / step
        on = np.abs(ang) < 126
        for part_, inner, w in ((1.0, 0.058, 0.0011), (0.5, 0.062, 0.0008), (0.1, 0.066, 0.0005)):
            off_ = np.abs(t / part_ - np.round(t / part_)) * part_ * np.radians(step) * rr
            q = mix(q, pale, on * ss(w * 1.3, w * 0.7, off_) * (rr > inner) * (rr < 0.071))

        def words(q, u, v, text, tall):
            im = letters(text)
            wide = tall * im.shape[1] / im.shape[0]
            return mix(q, pale, 0.95 * writing(im, u + wide / 2, v + tall / 2, wide, tall))
        for value in range(0, 101, 10):
            w = np.radians(first + step * value / 10)
            q = words(q, u - 0.049 * np.sin(w), v - 0.049 * np.cos(w), str(value), 0.0095)
        q = words(q, u, v - 0.022, 'TATRA', 0.0075)
        q = words(q, u, v + 0.003 - 0.016, 'km', 0.0055)
        cu, cv = u, v + 0.044                                               # the clock
        cr, ca = np.hypot(cu, cv), np.degrees(np.arctan2(cu, cv)) % 360
        q = mix(q, pale, ss(0.0011, 0.0005, np.abs(cr - 0.0215)))
        q = mix(q, pale, (np.abs((ca + 15) % 30 - 15) * np.radians(1) * cr < 0.0007) * (cr > 0.016) * (cr < 0.0205))
        for cx, cy_, degrees, far_, w_ in ((cu, cv, 305, 0.010, 0.0011), (cu, cv, 48, 0.016, 0.0008), (u, v, -125, 0.060, 0.0013)):
            w = np.radians(degrees)
            across, along = np.abs(cx * np.cos(w) - cy_ * np.sin(w)), cx * np.sin(w) + cy_ * np.cos(w)
            q = mix(q, (226, 224, 210), ss(w_ * 1.3, w_ * 0.7, across) * (along > -0.006) * (along < far_))
        q[rr < 0.005] = (120, 120, 116)
        c[k] = q

    # ---- the plates: pale with black numbers, as the game's own Tatra has them
    k = kind == 'Plate'
    if k.any():
        im = letters(NUMBER)
        tall = 0.066
        wide = min(tall * im.shape[1] / im.shape[0], 0.430)
        for name, mid_, way, lean in (('Rectangle03__plate', 0.318, -1, 1.0), ('Rectangle04__plate', 0.425, 1, 0.90)):
            q = np.flatnonzero((part == name) & (n[:, 2] * -way > 0.3))
            if len(q):
                v = (y[q] - mid_) / lean
                ink = writing(im, x[q] * way + wide / 2, v + tall / 2, wide, tall)
                c[q] = mix(c[q], (28, 28, 29), ink * (0.88 + 0.12 * ss(0.25, 0.6, mid[q])))
                relief[q] += 0.0010 * ink
                edge = np.maximum(np.abs(x[q]) - 0.229, np.abs(v) - 0.040)
                c[q] = mix(c[q], (30, 30, 31), 0.9 * ss(0.0026, 0.0014, np.abs(edge)))

    # ---- dust from the road: below, behind the wheels, on what lies flat
    low = np.where(fixed, ss(0.62, 0.24, y), 0.34)
    much = np.where(np.isin(kind, ('Lens', 'Red', 'Plate', 'Amber', 'Ivory')), 0.3, 1.0) * np.where(room, 0.30, 1.0) * np.where(chrome, 0.5, 1.0)
    low = np.where(spare, 0.15, low)
    behind = ss(0.45, 0.0, np.abs(z - 0.70)) + ss(0.55, 0.0, np.abs(z + 1.75))
    dust = (0.02 + 0.30 * low * ss(0.0, 0.85, 0.7 * big + 0.3 * mid) + 0.05 * up * ss(0.35, 0.75, big)) * much
    dust += 0.12 * np.where(fixed & ~room, behind, 0) * ss(0.66, 0.26, y) * ss(0.0, 0.8, 0.6 * big + 0.4 * mid)
    splash = ss(0.64, 0.78, 0.5 * noise(p, 45, 11) + 0.5 * fine) * low * much
    dust = np.clip(dust + 0.12 * splash, 0, 0.7) * (0.5 + 0.5 * np.clip(ao, 0, 1))
    c = mix(c, np.array((138.0, 123, 98)) * (0.86 + 0.25 * fine[:, None]), dust)

    # ---- grime in the corners, light from above
    c = mix(c, (17, 16, 15), 0.40 * ss(0.50, 0.10, ao) * np.where(room, 0.5, 1.0))
    open_ = np.where(room, np.clip(ao * 1.2 + 0.22, 0, 1), ao)
    c *= ((0.38 + 0.62 * open_ ** 1.05) * (0.95 + 0.12 * ny))[:, None]
    shine = np.clip(n @ np.array((-0.3, 0.85, 0.42)), 0, 1) ** 9 * ao
    c += (shine * np.where(P & ~room, 14, np.where(chrome, 12, 2)))[:, None] * np.array((0.96, 0.99, 1.0))

    if keep is not None:
        # The highlight: strength and roughness by what the texel is of
        light, rough = np.full(len(p), 0.10), np.full(len(p), 0.75)
        for k_, l, r_ in (('Paint', 0.38, 0.27), ('Wheel', 0.34, 0.30), ('Chrome', 0.70, 0.20), ('Steel', 0.22, 0.45), ('Cloth', 0.12, 0.58), ('Seat', 0.16, 0.50), ('Chassis', 0.10, 0.72), ('Hood', 0.04, 0.88),
                          ('Rubber', 0.08, 0.68), ('Black', 0.24, 0.40), ('Lens', 0.62, 0.18), ('Red', 0.50, 0.22), ('Amber', 0.50, 0.22), ('Plate', 0.28, 0.35), ('Ivory', 0.40, 0.24), ('Wood', 0.30, 0.32)):
            k = kind == k_
            light[k], rough[k] = l, r_
        k = np.isin(part, ('Mesh06__floor', 'Mesh09__tunnel'))
        light[k], rough[k] = 0.03, 0.90
        light *= 0.88 + 0.24 * mid
        light *= 1 - 0.30 * dull * P
        rough += 0.12 * dull * P + 0.05 * (fine - 0.5)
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
    metal = ~np.isin(kind, ('Cloth', 'Rubber', 'Seat', 'Hood', 'Wood'))
    c = mix(c, rust * 0.80, np.where(metal, 0.72 * ss(0.42, 0.64, soft), 0.10))
    c = mix(c, (15, 14, 13), 0.75 * ss(0.50, 0.68, 0.6 * noise(p, 6, 23) + 0.4 * mid))
    return mix(c, (96, 92, 86), 0.34 * np.clip(n[:, 1], 0, 1) * ss(0.52, 0.75, 0.5 * mid + 0.5 * fine) * ao)
