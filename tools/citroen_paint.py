"""What is painted where on the Citroen 11 (tools/build_citroen.py): black paint, dust, chrome, cloth, the joints of the panels, lamps, dials, plates.

Places are in metres in the game's axes (x right, y up, z ahead), in the vehicle or about a moving part's own frame.
Colours are 0 to 255. The game has no light of its own for gloss or dirt, so all of it is in the texture.
"""
import numpy as np

import citroen_source as shape
from jeep_paint import askew, lines, mix, spots, writing
from surf import ss

NUMBER = '4176 RL 6'                       # as Paris gave them out until 1950: number, letters of the department, series
FLAP_FRONT = [(1.638, 0.850), (1.345, 0.822), (1.356, 0.712), (1.500, 0.735), (1.600, 0.770)]
FLAP_REAR = [(1.118, 0.812), (0.826, 0.800), (0.872, 0.596), (0.905, 0.585), (1.165, 0.678), (1.172, 0.700)]
BONNET = [(0.612, 1.026), (0.622, 0.90), (0.662, 0.76), (0.742, 0.60), (0.840, 0.505), (0.905, 0.480), (0.985, 0.500)]
BASE = {'Paint': (33, 33, 36), 'Cloth': (116, 97, 77), 'Chassis': (50, 46, 41), 'Chrome': (158, 157, 152), 'Rubber': (40, 38, 36), 'Wheel': (152, 134, 92),
        'Black': (33, 32, 32), 'Lens': (178, 166, 118), 'Red': (104, 18, 14), 'Seat': (118, 95, 70), 'Plate': (22, 22, 24), 'Steel': (118, 116, 110)}


def chain(P, closed=False):
    P = [tuple(p) for p in P]
    return list(zip(P[:-1], P[1:])) + ([(P[-1], P[0])] if closed else [])


def _fine(P, closed=False):
    """The outline P (z, y) with a point each 25 mm, and round corners."""
    P = np.array(P) * 1e3
    if closed:
        shape._STATE['corner'] = 4
        P = shape.rounded(P, 26, 4)
        P = np.vstack((P, P[:1]))
    s = np.concatenate(([0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))))
    x = np.linspace(0, s[-1], int(s[-1] / 25) + 2)
    return np.stack([np.interp(x, s, P[:, i]) for i in (0, 1)], 1)


def joints():
    """The gaps between panels that are drawn: the bonnet, its flaps, the luggage lid."""
    q = []
    for s in (1, -1):
        for P, closed in ((FLAP_FRONT, True), (FLAP_REAR, True), (BONNET, False)):
            q += chain(np.array(shape.on_side(_fine(P, closed), 0, s)) / 1e3)
        lid = [(s * x, y) for x, y in ((0, 940), (330, 938), (418, 915), (452, 850), (456, 740), (440, 600), (418, 470), (404, 400))]
        P = [shape.on_end(x, y, -2110, -1600) / 1e3 for x, y in lid]
        q += chain(P)
    q += [((0, 1.030, 0.612), (0.35, 1.017, 0.612)), ((0, 1.030, 0.612), (-0.35, 1.017, 0.612)), ((0.35, 1.017, 0.612), (0.55, 0.96, 0.612)), ((-0.35, 1.017, 0.612), (-0.55, 0.96, 0.612))]
    return q


def screws():
    q = [(s * shape.side_x(z, 212) / 1e3, 0.212, z / 1e3) for s in (1, -1) for z in range(-1100, 500, 180)]
    return q + [(s * x, y, 0.450) for s in (1, -1) for x in (0.10, 0.34, 0.55) for y in (0.90, 0.738)]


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
    c *= (0.92 + 0.10 * big + 0.08 * mid + 0.05 * (grit - 0.5))[:, None]

    # ---- black paint: the sky in what looks up, a pale band where the sides turn, dull patches
    sky = up ** 2.2 * (0.80 + 0.4 * big)
    c[P] = mix(c, (104, 108, 114), 0.34 * sky)[P]
    band = np.exp(-((n[:, 1] - 0.30) / 0.13) ** 2) * fixed
    c[P] = mix(c, (112, 114, 116), 0.20 * band * (0.7 + 0.6 * mid))[P]
    dull = ss(0.50, 0.75, 0.6 * noise(p, 9, 14) + 0.4 * mid)
    c[P] = mix(c, (62, 61, 59), 0.13 * dull)[P]
    streak = ss(0.60, 0.88, run) * (1 - up) * (np.abs(n[:, 1]) < 0.6)
    c[P] = mix(c, (74, 68, 58), 0.30 * streak)[P]

    # ---- joints and screws
    body = np.flatnonzero(P & (part == 'telo__skin'))
    if len(body):
        s = lines(p[body], joints(), 0.014) * 1e3
        thick = np.where(level[body] > 0, 1.7, 1.0)
        c[body] = mix(mix(c[body], (5, 5, 6), 0.95 * ss(3.4 * thick, 2.0 * thick, s)), (92, 93, 94), 0.26 * ss(3.4, 4.4, s) * ss(8, 6, s))
        s = spots(p[body], screws(), 0.012)[0] * 1e3
        c[body] = mix(c[body], (92, 90, 86), 0.5 * ss(5, 3.6, s))
    dash = np.flatnonzero(part == 'Mesh03__dash')
    if len(dash):
        s = spots(p[dash], screws(), 0.012)[0] * 1e3
        c[dash] = mix(c[dash], (128, 126, 120), 0.7 * ss(5, 3.6, s))
        u, v = np.abs(x[dash] - 0.335), np.abs(y[dash] - 0.812)          # the glove box's lid
        s = np.maximum(u - 0.150, v - 0.056) * 1e3
        c[dash] = mix(c[dash], (8, 8, 8), 0.85 * ss(1.9, 0.9, np.abs(s)) * (z[dash] < 0.462))

    # ---- wear: edges rubbed grey, then chips to primer and rust
    rub = ss(6.0, 0.8, mm) * ss(0.25, 0.7, 0.6 * mid + 0.4 * fine)
    c[P] = mix(c, (92, 91, 90), 0.42 * rub)[P]
    chip = ss(0.63, 0.71, 0.40 * mid + 0.35 * fine + 0.25 * grit + 0.15 * ss(4, 0.4, mm)) * ss(5, 1, mm)
    c[P] = mix(c, (84, 66, 52), 0.42 * chip)[P]
    rust = ss(0.68, 0.80, 0.5 * mid + 0.5 * fine) * (0.12 + 0.55 * ss(0.42, 0.22, y) * fixed)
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
        q = np.where(chrome[k][:, None], q, q * 0.72)
        q = mix(q, (106, 100, 92), 0.45 * ss(0.4, 0.75, 0.6 * mid[k] + 0.4 * big[k]))
        c[k] = mix(q, (92, 62, 42), 0.6 * ss(0.64, 0.74, 0.45 * fine[k] + 0.35 * grit[k] + 0.2 * mid[k]))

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
        card = np.flatnonzero(np.char.endswith(part, '__card'))
        if len(card):
            s = np.abs(y[card] - 0.560) * 1e3                             # the pocket's edge
            c[card] = mix(c[card], (46, 36, 27), 0.7 * ss(3.4, 1.4, s))
    k = kind == 'Seat'
    if k.any():
        pipe = np.abs(((x + 0.021) % 0.042) / 0.042 - 0.5) * 2              # 0 at a pipe's middle, 1 in the furrow
        flat = np.abs(n[:, 0]) < 0.5
        q = c * np.where(flat, 1.06 - 0.42 * pipe ** 5, 0.88)[:, None]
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
        for at in (0.228, 0.300, 0.318):
            c[t] = mix(c, (22, 21, 20), 0.6 * ss(0.0024, 0.0008, np.abs(r - at)))[t]
        side = t & (r < 0.334)
        c[side] = mix(c, (86, 80, 70), 0.30 * ss(0.35, 0.7, 0.5 * mid + 0.5 * big))[side]
        tread = t & (r >= 0.334)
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
        for top, drop, wide in ((0.872, 0.206, 0.198), (0.776, 0.219, 0.186)):
            s = np.abs(y - (top - np.abs(x) * drop / wide)) * np.cos(np.arctan2(drop, wide))
            q[(s < 0.0105) & (np.abs(x) < wide) & (level > 1)] = (176, 176, 172)
        q[np.abs(np.hypot(x, y - 0.462) - 0.026) < 0.008] = (46, 46, 46)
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
    k = kind == 'Red'
    c[k] = mix(c * (0.8 + 0.35 * np.sin(y * 1500))[:, None], (205, 92, 76), 0.35 * ss(0.62, 0.8, mid))[k]

    # ---- the speedometer: 0 to 150 round the left, a small clock below
    k = np.flatnonzero((part == 'Mesh03__speedo') & (n[:, 2] < -0.6))
    if len(k):
        u, v = -(x[k] + 0.405), y[k] - 0.830                                # as the driver sees it: u to the left is +
        u = -u
        q = np.full((len(k), 3), 19.0)
        edge = np.maximum(np.abs(u) / 0.079, np.abs(v) / 0.075)
        q[edge > 0.94] = (150, 148, 142)
        rr, ang = np.hypot(u, v + 0.018), np.degrees(np.arctan2(u, v + 0.018))
        on = np.abs(ang) < 112
        q[on & (np.abs(rr - 0.066) < 0.0009)] = (200, 197, 180)
        q[on & (np.abs((ang + 7) % 14 - 7) < 1.1) & (rr > 0.052) & (rr < 0.066)] = (214, 211, 194)
        q[on & (np.abs((ang + 3.5) % 7 - 3.5) < 0.6) & (rr > 0.059) & (rr < 0.066)] = (190, 187, 170)
        t = np.radians(-112.0)
        across, along = np.abs(u * np.cos(t) - (v + 0.018) * np.sin(t)), u * np.sin(t) + (v + 0.018) * np.cos(t)
        q[(across < 0.0014) & (along > -0.010) & (along < 0.056)] = (206, 120, 66)
        q[rr < 0.006] = (74, 72, 68)
        q[(np.abs(u) < 0.018) & (np.abs(v + 0.045) < 0.0055)] = (168, 164, 148)
        q[(np.abs(u) < 0.016) & (np.abs(v + 0.045) < 0.0035) & ((u * 1e3 % 6.4) < 3.6)] = (24, 24, 24)
        c[k] = mix(q, (150, 154, 152), 0.13 * ss(0.0, 0.07, v + u))

    # ---- the number plates
    k = kind == 'Plate'
    if k.any():
        im = letters(NUMBER)
        for name, at, mid_y, tall, way, wide in (('Rectangle01__plate', 0.0, 0.294, 0.066, -1, 0.232), ('Rectangle02__plate', -0.625, 0.614, 0.064, 1, 0.180)):
            q = part == name
            ww = min(tall * im.shape[1] / im.shape[0], 2 * wide - 0.03)
            ink = writing(im, (x[q] - at) * way + ww / 2, y[q] - mid_y + tall / 2, ww, tall) * (n[q, 2] * -way > 0.5)
            c[q] = mix(c[q], (206, 203, 192), ink * (0.70 + 0.3 * ss(0.25, 0.6, mid[q])))
            s = np.minimum(wide - np.abs(x[q] - at), 0.058 - np.abs(y[q] - mid_y)) * 1e3
            c[q] = mix(c[q], (168, 165, 156), 0.7 * ss(5.4, 4.6, s) * ss(2.6, 3.4, s) * (n[q, 2] * -way > 0.5))

    # ---- dirt: dust from the road below and behind the wheels, on what lies flat
    dust = np.array((134.0, 118, 92))
    low = np.where(fixed, ss(0.62, 0.22, y), 0.62)
    inside = np.isin(frame, ('Mesh03', 'sed00', 'sed03', 'sed04', 'SWHEEL', 'sajtr', 'pedals', 'pedals05', 'pedals06', 'Plech01')) | np.char.endswith(part, '__card')
    keep = np.where(np.isin(kind, ('Lens', 'Red', 'Plate')), 0.35, 1.0) * np.where(inside, 0.30, 1.0) * np.where(chrome, 0.6, 1.0)
    behind = ss(0.42, 0.0, np.abs(z + 1.0)) + ss(0.50, 0.0, np.abs(z - 1.05)) + ss(0.35, 0, np.abs(z + 2.25))      # where the wheels throw it
    amount = (0.05 + 0.46 * low * ss(0.10, 0.75, 0.5 * big + 0.5 * mid) + 0.10 * up * ss(0.35, 0.75, mid)) * keep
    amount += 0.20 * np.where(fixed & ~inside, behind, 0) * ss(0.72, 0.28, y) * ss(0.2, 0.7, mid)
    amount = np.where((kind == 'Rubber') & ~fixed & (r > 0.334), amount * 0.8, amount)
    splash = ss(0.60, 0.74, 0.5 * noise(p, 45, 11) + 0.5 * fine) * low * keep
    c = mix(c, dust * (0.86 + 0.25 * fine[:, None]), np.clip(amount + 0.28 * splash, 0, 0.85) * (0.5 + 0.5 * np.clip(ao, 0, 1)))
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
