"""What is painted where on the Citroen 11 (tools/build_citroen.py): black paint, dust, chrome, cloth, the joints of the panels, lamps, dials, plates.

Places are in metres in the game's axes (x right, y up, z ahead), in the vehicle or about a moving part's own frame.
Colours are 0 to 255. The game has no light of its own for gloss or dirt, so all of it is in the texture.
"""
import numpy as np

import citroen_source as shape
from jeep_paint import askew, lines, mix, spots, writing
from surf import ss

NUMBER = ('4176', 'RL 6')                  # as Paris gave them out until 1950: number, letters of the department, series; side by side in front, over each other at the rear
BASE = {'Paint': (27, 27, 29), 'Cloth': (116, 97, 77), 'Chassis': (50, 46, 41), 'Chrome': (158, 157, 152), 'Rubber': (40, 38, 36), 'Wheel': (152, 134, 92),
        'Black': (33, 32, 32), 'Lens': (178, 166, 118), 'Red': (104, 18, 14), 'Seat': (118, 95, 70), 'Plate': (22, 22, 24), 'Steel': (118, 116, 110),
        'Wood': (92, 57, 33), 'Ivory': (190, 181, 150)}


def chain(P, closed=False):
    P = [tuple(p) for p in P]
    return list(zip(P[:-1], P[1:])) + ([(P[-1], P[0])] if closed else [])


def joints():
    """The gaps between panels, where they are only drawn (from the second level on): the bonnet, its flaps, the luggage lid, the vent."""
    q = []
    for s in (1, -1):
        q += chain(np.array(shape.on_side(shape.spline([(z, y, 0) for z, y in shape.BONNET], 46)[:, :2], 0, s)) / 1e3)
        for o in shape.FLAPS:
            q += chain(np.array(shape.on_side(shape.outline(o), 0, s)) / 1e3, True)
        q += chain([shape.on_end(s * x, y, -2110, -1600) / 1e3 for x, y in shape.LID])
    top = max(c[1] for c in shape.section(612)) / 1e3
    return q + [((0, top, 0.612), (0.3, top - 0.012, 0.612)), ((0, top, 0.612), (-0.3, top - 0.012, 0.612))]


def screws():
    q = [(s * shape.side_x(z, 212) / 1e3, 0.212, z / 1e3) for s in (1, -1) for z in range(-1100, 500, 180)]
    return q + [(s * x, y, 0.449) for s in (1, -1) for x in (0.16, 0.36, 0.55) for y in (0.896, 0.738)]


def painted(p, n, ids, names, ao, d, noise, letters, look=None):
    noise = askew(noise)
    part = np.array([x[0] for x in names])[ids].astype(str)
    kind = np.array([x[1] for x in names])[ids]
    level = np.array([x[2] for x in names])[ids]
    frame = np.char.partition(part, '__')[:, 0]
    fixed = ~np.isin(frame, ('WHEEL', 'SWHEEL'))
    x, y, z = p.T
    mm = d * 1e3
    big, mid, fine, grit = noise(p, 4, 0), noise(p, 22, 1), noise(p, 110, 2), noise(p, 520, 3)
    run = noise(p * (1, 0.08, 1), 62, 4)                       # what rain leaves on standing sheets
    c = np.zeros((len(p), 3))
    for k, v in BASE.items():
        c[kind == k] = v
    up = np.clip(n[:, 1], 0, 1)
    P, chrome, cloth, black = kind == 'Paint', kind == 'Chrome', np.isin(kind, ('Cloth', 'Seat')), kind == 'Black'
    c *= np.where(P, 0.95 + 0.05 * big + 0.03 * mid, 0.92 + 0.10 * big + 0.08 * mid + 0.05 * (grit - 0.5))[:, None]

    # ---- black gloss: what it mirrors is painted on, softly. Above the horizon the sky, brightest low down; below it the road. It follows the sheet's own direction, with a little unrest
    k = np.flatnonzero(part == 'telo__spare')
    if len(k):                                                              # a turned cover: its own true directions, so that no facet shows in what it mirrors
        n = n.copy()
        out = np.array(shape.SPARE_OUT)
        q = p[k] * 1e3 - shape.on_end(*shape.SPARE_AT, -2100, -1640)
        q -= (q @ out)[:, None] * out
        rr = np.linalg.norm(q, axis=1)
        at = np.arange(0, 345.0)
        high = np.convolve(np.pad(np.interp(at, *np.array(shape.SPARE[:15]).T), 9, 'edge'), np.ones(19) / 19, 'valid')
        slope = np.interp(rr, at, np.gradient(high))
        m = out - q / np.maximum(rr, 1)[:, None] * slope[:, None]
        m /= np.linalg.norm(m, axis=1)[:, None]
        face = (rr < 325) & ((m * n[k]).sum(1) > 0.5)
        n[k[face]] = m[face]
    e = n[:, 1] + 0.05 * (noise(p, 1.3, 15) - 0.5)
    sky = ss(-0.04, 0.34, e)[:, None] * mix(np.full((len(p), 3), (86.0, 89, 93)), (24, 27, 32), ss(0.34, 0.86, e))
    road = (ss(-0.05, -0.5, e) * 0.8)[:, None] * np.array((20.0, 18, 15))
    line = np.exp(-((e - 0.40) / 0.10) ** 2)[:, None] * np.array((38.0, 39, 40))      # the bright rim of the sky over roofs and trees
    ends = 0.22 * ss(0.25, 0.85, np.abs(n[:, 2]))                           # (less where the sheet looks ahead or back)
    c[P] = (c + (sky + line) * (0.62 - ends)[:, None] + road)[P]
    dull = ss(0.45, 0.80, 0.7 * noise(p, 5, 14) + 0.3 * big)               # years without polish: here and there it is flat
    c[P] = mix(c, (58, 57, 56), 0.16 * dull)[P]
    streak = ss(0.62, 0.92, run) * (1 - up) * (np.abs(n[:, 1]) < 0.6)
    c[P] = mix(c, (70, 65, 57), 0.14 * streak)[P]

    # ---- joints and screws
    body = np.flatnonzero(P & (part == 'telo__skin') & (level > 0))
    if len(body):
        s = lines(p[body], joints(), 0.014) * 1e3
        thick = 1.7
        c[body] = mix(mix(c[body], (5, 5, 6), 0.95 * ss(3.4 * thick, 2.0 * thick, s)), (92, 93, 94), 0.26 * ss(3.4, 4.4, s) * ss(8, 6, s))
    dash = np.flatnonzero(part == 'Mesh03__dash')
    if len(dash):
        s = spots(p[dash], screws(), 0.012)[0] * 1e3
        c[dash] = mix(c[dash], (128, 126, 120), 0.7 * ss(5, 3.6, s))
        u, v = np.abs(x[dash] - 0.341), np.abs(y[dash] - 0.811)          # the glove box's lid, where it is not a part of its own
        s = np.maximum(u - 0.158, v - 0.058) * 1e3
        c[dash] = mix(c[dash], (8, 8, 8), 0.85 * ss(1.9, 0.9, np.abs(s)) * (z[dash] < 0.462) * (level[dash] > 0))

    # ---- wear: edges rubbed grey, then chips to primer and rust
    rub = ss(6.0, 0.8, mm) * ss(0.25, 0.7, 0.6 * mid + 0.4 * fine)
    c[P] = mix(c, (104, 103, 102), 0.34 * rub)[P]
    chip = ss(0.63, 0.71, 0.40 * mid + 0.35 * fine + 0.25 * grit + 0.15 * ss(4, 0.4, mm)) * ss(5, 1, mm)
    c[P] = mix(c, (84, 66, 52), 0.30 * chip)[P]
    rust = ss(0.70, 0.82, 0.5 * mid + 0.5 * fine) * (0.04 + 0.50 * ss(0.36, 0.20, y) * fixed)
    c[P] = mix(c, (88, 54, 34), 0.55 * rust)[P]
    c[black] = mix(c, (92, 88, 82), 0.40 * ss(3.0, 0.5, mm) * ss(0.3, 0.6, mid))[black]
    ch = kind == 'Chassis'
    c[ch] = mix(c, (92, 62, 42), 0.45 * ss(0.45, 0.72, 0.6 * mid + 0.4 * fine))[ch]

    # ---- chrome, dulled by the war years: sky above, ground below, a dark line between; brown specks
    k = chrome | (kind == 'Steel')
    if k.any():
        v = n[k, 1]
        q = mix(np.full((k.sum(), 3), (138.0, 139, 138)), (206, 208, 208), ss(0.08, 0.70, v))
        q = mix(mix(q, (66, 62, 57), ss(-0.05, -0.30, v)), (106, 97, 84), ss(-0.35, -0.85, v))
        q = np.where(chrome[k][:, None], q, 0.55 * q + 0.45 * 128)            # (aluminium is dull)
        q = mix(q, (106, 100, 92), 0.30 * ss(0.4, 0.75, 0.6 * mid[k] + 0.4 * big[k]))
        c[k] = mix(q, (92, 62, 42), 0.5 * ss(0.67, 0.77, 0.45 * fine[k] + 0.35 * grit[k] + 0.2 * mid[k]))

    # ---- cloth: fine ribs on doors and lining, wide pipes on the seats; paler overhead, worn where people sit
    k = kind == 'Cloth'
    if k.any():
        over = k & (n[:, 1] < -0.45)
        c[over] = np.array((132, 116, 92.0)) * (0.9 + 0.16 * mid[over])[:, None]
        rib = 0.5 + 0.5 * np.sin(2 * np.pi * z / 0.0085)
        q = c * (0.93 + 0.09 * rib)[:, None]
        c[k] = np.where((over | ((np.abs(n[:, 0]) < 0.4)))[k][:, None], c[k], q[k])
        c[k] = mix(c, (66, 52, 38), 0.40 * ss(0.5, 0.78, 0.6 * mid + 0.4 * big))[k]
        c[k] = mix(c, (64, 50, 38), 0.45 * ss(0.50, 0.32, y))[k]
        trim = np.char.endswith(part, 'piping') & k                         # pipings and the bows' tape are darker
        c[trim] *= 0.62
        far = np.flatnonzero(np.char.endswith(part, '__card') & (level > 0))
        if len(far):
            c[far] = mix(c[far], (46, 36, 27), 0.7 * ss(4.4, 2.0, np.abs(y[far] - 0.585) * 1e3))      # the pocket's edge
    k = kind == 'Wood'
    if k.any():
        grain = 0.5 + 0.5 * np.sin(noise(p * (1, 9, 1), 14, 31) * 34)
        c[k] = (c * (0.72 + 0.38 * grain)[:, None] + 26 * ss(0.2, 0.9, np.abs(n[:, 1]))[:, None])[k]
    k = kind == 'Seat'
    if k.any():
        x0, wide = np.where(frame == 'sed04', -0.530, np.where(frame == 'sed03', 0.076, -0.536)), np.where(frame == 'sed04', 1.060 / 22, 0.047)
        pipe = np.abs(((x - x0) % wide) / wide - 0.5) * 2                    # 0 at a pipe's middle, 1 in the furrow
        flat = np.abs(n[:, 0]) < 0.5
        q = c * np.where(flat, 1.06 - 0.45 * pipe ** 6, 0.88)[:, None]
        weave = 0.5 + 0.25 * np.sin(p @ (2600, 0, 0)) + 0.25 * np.sin(p @ (0, 1900, 1900))
        q = q * (0.92 + 0.12 * weave)[:, None]
        q = mix(q, (146, 122, 92), 0.30 * ss(9, 2, mm) * ss(0.3, 0.6, fine))
        q = mix(q, (70, 54, 38), 0.50 * ss(0.48, 0.76, 0.6 * mid + 0.4 * big))
        c[k] = q[k]
    k = part == 'Plech01__floor'
    if k.any():                                                             # rubber mats with ribs, trodden grey
        rib = (x * 1e3 % 14) < 5
        c[k] = mix(np.where(rib[:, None], c * 1.35, c), (92, 83, 70), 0.30 * ss(0.30, 0.8, 0.5 * mid + 0.5 * big))[k]

    # ---- wheels
    r, a = np.hypot(y, z), np.arctan2(y, z)
    k = kind == 'Rubber'
    if k.any():
        t = k & (frame == 'WHEEL')
        for at in (0.225, 0.271, 0.311):
            c[t] = mix(c, (22, 21, 20), 0.6 * ss(0.0024, 0.0008, np.abs(r - at)))[t]
        side = t & (r < 0.334)
        c[side] = mix(c, (86, 80, 70), 0.30 * ss(0.35, 0.7, 0.5 * mid + 0.5 * big))[side]
        near = t & (part == 'WHEEL__tread')
        c[near] = np.where((r < 0.347)[:, None], c * 0.45, mix(c, (84, 79, 71), 0.45 * ss(0.3, 0.6, 0.5 * mid + 0.5 * fine)))[near]
        tread = t & (r >= 0.334) & (level > 0)
        w = (a / (2 * np.pi) * 84) % 1
        zig = np.abs(w - 0.5) * 0.012
        q = np.stack([np.abs(((x - 0.022 + zig * s) * 1e3) % 24 - 12) for s in (1,)], 1)[:, 0]
        groove = (q < 3.0) | ((r < 0.345) & (w < 0.45))
        c[tread] = np.where(groove[:, None], c * 0.42, mix(c, (88, 82, 73), 0.55 * ss(0.3, 0.6, 0.5 * mid + 0.5 * fine)))[tread]
    k = kind == 'Wheel'
    if k.any():
        c[k] = mix(c, (112, 94, 62), 0.55 * ss(0.40, 0.75, 0.6 * mid + 0.4 * big))[k]
        far = k & (level > 0) & (part == 'WHEEL__disc')
        turn = np.abs((np.degrees(a) + 15) % 30 - 15)
        c[far & (r > 0.151) & (r < 0.184) & (turn < 6.5)] = (16, 15, 14)
        c[far & (level > 2) & (r < 0.058)] = (150, 149, 145)
        c[k] = mix(c, (74, 58, 40), 0.65 * ss(0.62, 0.74, 0.4 * mid + 0.4 * fine + 0.2 * ss(4, 0.5, mm)))[k]
        c[k] = mix(c, (52, 44, 34), 0.6 * ss(0.005, 0.0, np.abs(r - 0.193)))[k]
    k = (part == 'WHEEL__cap') & (r < 0.013)
    c[k] = (92, 90, 86)

    # ---- the grille: far away its bars and chevrons are paint
    k = (part == 'telo__grilleback') & (level > 0)
    if k.any():
        bar = np.abs((x + 0.0073) % 0.0146 - 0.0073) < 0.0031
        q = np.where(bar[:, None], (74.0, 74, 74), 7.0)
        q[np.abs(x) < 0.007] = (40, 40, 43)
        for top, drop, wide in ((0.860, 0.210, 0.200), (0.764, 0.216, 0.190)):
            s = np.abs(y - (top - np.abs(x) * drop / wide)) * np.cos(np.arctan2(drop, wide))
            q[(s < 0.0105) & (np.abs(x) < wide) & (level > 1)] = (176, 176, 172)
        q[np.abs(np.hypot(x, y - 0.450) - 0.030) < 0.009] = (46, 46, 46)
        c[k] = q[k]
    k = (part == 'telo__grilleback') & (level == 0)
    c[k] = 9

    # ---- lamps: yellow glass, as the law had it from 1937
    k = np.char.endswith(part, '__lens') & (kind == 'Lens')
    if k.any():
        u, v = np.abs(x[k]) - 0.3985, y[k] - 0.818
        q = np.full((k.sum(), 3), (172.0, 156, 96)) * (0.84 + 0.18 * np.sin(u * 560))[:, None]
        s = np.hypot(u, v) / 0.100
        q = mix(q, (238, 228, 178), 0.75 * ss(0.40, 0.08, np.hypot(u + 0.020, v - 0.026) / 0.100))
        q = mix(q, (74, 66, 42), 0.75 * ss(0.62, 1.0, s))
        q = mix(q, (226, 214, 158), 0.45 * ss(0.10, 0.0, np.abs(s - 0.66)) * (v < -0.01))
        c[k] = q
    k = part == 'Cylinder13__glass'
    c[k] = np.stack((120 + 600 * (y[k] - 1.09), 128 + 620 * (y[k] - 1.09), 134 + 640 * (y[k] - 1.09)), 1)
    k = part == 'Mesh03__mirrorglass'
    c[k] = np.stack((118 + 700 * (y[k] - 1.24), 122 + 720 * (y[k] - 1.24), 126 + 740 * (y[k] - 1.24)), 1)
    k = kind == 'Red'
    c[k] = mix(c * (0.8 + 0.35 * np.sin(y * 1500))[:, None], (205, 92, 76), 0.35 * ss(0.62, 0.8, mid))[k]

    # ---- the speedometer: 0 to 150 round the left, the distance below
    k = np.flatnonzero((part == 'Mesh03__speedo') & (n[:, 2] < -0.6))
    if len(k):
        u, v = x[k] + 0.405, y[k] - 0.830                                   # as the driver sees it, u to the right
        q = np.full((len(k), 3), 24.0)
        v0 = v + 0.012
        rr, ang = np.hypot(u, v0), np.degrees(np.arctan2(u, v0))
        q[rr < 0.069] = (30, 29, 27)
        first, step = -120.0, 240 / 15                                      # degrees at 0, and for 10 km/h
        on = np.abs(ang) < 121.5
        ivory = np.array((214.0, 209, 186))
        t = (ang - first) / step
        off = np.abs(t - np.round(t)) * np.radians(step) * rr
        q = mix(q, ivory, on * ss(0.0011, 0.0007, np.abs(rr - 0.0665)))
        q = mix(q, ivory, on * ss(0.0012, 0.0008, off) * (rr > 0.0565) * (rr < 0.0665))
        half = np.abs(t - np.floor(t) - 0.5) * np.radians(step) * rr
        q = mix(q, ivory, on * ss(0.0008, 0.0005, half) * (rr > 0.061) * (rr < 0.0665))
        for value in range(0, 151, 20):
            w = np.radians(first + step * value / 10)
            im = letters(str(value))
            tall = 0.0095
            wide = tall * im.shape[1] / im.shape[0]
            q = mix(q, ivory, writing(im, u - 0.0465 * np.sin(w) + wide / 2, v0 - 0.0465 * np.cos(w) + tall / 2, wide, tall))
        im = letters('KM')
        q = mix(q, ivory, 0.8 * writing(im, u + 0.007, v0 - 0.017, 0.0068 * im.shape[1] / im.shape[0], 0.0068))
        im = letters('28417')
        wide = 0.0085 * im.shape[1] / im.shape[0]
        box = (np.abs(u) < wide / 2 + 0.003) & (np.abs(v0 + 0.026) < 0.0068)
        q[box] = (196, 192, 172)
        q = mix(q, (26, 25, 24), writing(im, u + wide / 2, v0 + 0.026 + 0.00425, wide, 0.0085))
        w = np.radians(first)
        across, along = np.abs(u * np.cos(w) - v0 * np.sin(w)), u * np.sin(w) + v0 * np.cos(w)
        q = mix(q, (214, 118, 58), ss(0.0016, 0.0010, across) * (along > -0.012) * (along < 0.058))
        q[rr < 0.0065] = (96, 93, 88)
        c[k] = mix(q, (160, 164, 162), 0.16 * ss(0.0, 0.07, v + u))         # the glass

    # ---- the number plates
    k = kind == 'Plate'
    if k.any():
        front, rear = 'Rectangle01__plate', 'Rectangle02__plate'
        for name, text, mid_x, mid_y, tall, way, room in ((front, ' '.join(NUMBER), 0.0, 0.294, 0.068, -1, 0.415), (rear, NUMBER[0], -0.632, 0.689, 0.078, 1, 0.245), (rear, NUMBER[1], -0.632, 0.590, 0.070, 1, 0.215)):
            q = np.flatnonzero((part == name) & (n[:, 2] * -way > 0.5))
            if len(q):
                im = letters(text)
                ww = min(tall * im.shape[1] / im.shape[0], room)
                ink = writing(im, (x[q] - mid_x) * way + ww / 2, y[q] - mid_y + tall / 2, ww, tall)
                c[q] = mix(c[q], (208, 205, 194), ink * (0.86 + 0.14 * ss(0.25, 0.6, mid[q])))
        rim = np.char.startswith(part, 'Rectangle') & np.char.endswith(part, '__rim')
        c[rim] = (150, 148, 140)

    # ---- dirt: dust from the road below and behind the wheels, on what lies flat
    dust = np.array((134.0, 118, 92))
    low = np.where(fixed, ss(0.60, 0.20, y), 0.34)
    inside = np.char.startswith(frame, 'DOOR') & np.isin(kind, ('Cloth', 'Wood')) | np.char.endswith(part, '__inside') | np.isin(frame, ('Mesh03', 'sed00', 'sed03', 'sed04', 'SWHEEL', 'sajtr', 'pedals', 'pedals05', 'pedals06', 'Plech01')) | np.char.endswith(part, '__card')
    keep = np.where(np.isin(kind, ('Lens', 'Red', 'Plate')), 0.35, 1.0) * np.where(inside, 0.30, 1.0) * np.where(chrome, 0.6, 1.0)
    behind = ss(0.42, 0.0, np.abs(z + 1.0)) + ss(0.50, 0.0, np.abs(z - 1.05)) + ss(0.35, 0, np.abs(z + 2.25))      # where the wheels throw it
    amount = (0.025 + 0.36 * low * ss(-0.10, 0.80, 0.7 * big + 0.3 * mid) + 0.05 * up * ss(0.35, 0.75, big)) * keep
    amount += 0.15 * np.where(fixed & ~inside, behind, 0) * ss(0.66, 0.24, y) * ss(0.0, 0.8, 0.6 * big + 0.4 * mid)
    amount = np.where((kind == 'Rubber') & ~fixed, amount * 0.6, amount)
    splash = ss(0.60, 0.74, 0.5 * noise(p, 45, 11) + 0.5 * fine) * low * keep
    c = mix(c, dust * (0.86 + 0.25 * fine[:, None]), np.clip(amount + 0.16 * splash, 0, 0.85) * (0.5 + 0.5 * np.clip(ao, 0, 1)))
    # ---- grime in the corners, light from above
    c = mix(c, (17, 15, 13), 0.45 * ss(0.50, 0.10, ao))
    open_ = np.where(inside, np.clip(ao * 1.3 + 0.26, 0, 1), ao)              # (in the closed cabin nearly all is hidden: do not let it go black)
    c *= ((0.34 + 0.66 * open_ ** 1.05) * (0.95 + 0.13 * n[:, 1]))[:, None]
    gloss = np.clip(n @ np.array((-0.3, 0.85, 0.42)), 0, 1) ** 9 * ao
    c += (gloss * np.where(P, 20, np.where(chrome | black, 14, 3)))[:, None] * np.array((0.97, 0.99, 1.0))
    return c


def burnt(p, n, ids, names, ao, d, noise, letters, look=None):
    """The same after the fire: soot, bare rust, ash on top."""
    c = painted(p, n, ids, names, ao, d, noise, letters, look)
    noise = askew(noise)
    kind = np.array([x[1] for x in names])[ids]
    big, mid, fine = noise(p, 4, 20), noise(p, 17, 21), noise(p, 95, 22)
    soft = 0.5 * big + 0.3 * mid + 0.2 * fine
    c = c * 0.42
    rust = np.stack((92 + 30 * fine, 52 + 18 * fine, 30 + 8 * fine), 1) * (0.35 + 0.65 * ao)[:, None]
    metal = ~np.isin(kind, ('Cloth', 'Rubber', 'Seat'))
    c = mix(c, rust * 0.80, np.where(metal, 0.72 * ss(0.42, 0.64, soft), 0.10))
    c = mix(c, (15, 14, 13), 0.75 * ss(0.50, 0.68, 0.6 * noise(p, 6, 23) + 0.4 * mid))
    c = mix(c, (96, 92, 86), 0.34 * np.clip(n[:, 1], 0, 1) * ss(0.52, 0.75, 0.5 * mid + 0.5 * fine) * ao)
    return c
