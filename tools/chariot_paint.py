"""What is painted where on the Chariot Mk I (tools/build_chariot.py): dull green paint, seams and rivets, salt, weed, rust, bare metal, the dials.

Places are in metres in the game's axes (x right, y up, z ahead), x from the hull's middle. Colours are 0 to 255. The picture has all its light and dirt in it and is
complete without the other two maps. `keep` gets what those are made of, for every texel: relief in metres, the highlight's colour and its gloss.
"""
import numpy as np

import chariot_source as shape
from jeep_paint import askew, mix, writing
from opel_paint import softened
from surf import ss

PAINT, LIGHT, DARK, UNDER = (62, 68, 58), (112, 122, 108), (22, 26, 24), (96, 62, 42)
BASE = {'Paint': PAINT, 'Head': (66, 73, 66), 'Inside': (50, 58, 52), 'Black': (27, 27, 28), 'Steel': (92, 92, 88), 'Brass': (138, 110, 62), 'Bronze': (134, 100, 58), 'Copper': (132, 78, 52),
        'Dial': (17, 17, 18), 'Yellow': (176, 134, 34), 'Bolts': (62, 71, 63)}
# highlight and roughness
SHINE = {'Paint': (0.20, 0.52), 'Head': (0.20, 0.52), 'Inside': (0.20, 0.50), 'Black': (0.26, 0.38), 'Steel': (0.42, 0.42), 'Brass': (0.50, 0.36), 'Bronze': (0.55, 0.34), 'Copper': (0.42, 0.42),
         'Dial': (0.50, 0.20), 'Yellow': (0.24, 0.42), 'Bolts': (0.22, 0.50)}


def inside(P, u, v):
    """Whether u, v lies in the outline P (closed, 2D)."""
    P, out = np.asarray(P, float), np.zeros(len(u), bool)
    for (a, b), (c, d) in zip(P, np.roll(P, -1, 0)):
        if b != d:
            out ^= ((b > v) != (d > v)) & (u < (c - a) * (v - b) / (d - b) + a)
    return out


def painted(p, n, ids, names, ao, d, noise, letters, keep):
    noise = askew(noise)
    part = np.array([x[0] for x in names])[ids].astype(str)
    kind = np.array([x[1] for x in names])[ids]
    level = np.array([x[2] for x in names])[ids]
    frame = np.char.partition(part, '__')[:, 0]
    piece = np.char.partition(part, '__')[:, 2]
    x, y, z = p.T
    mm = d * 1e3
    cy, R = shape.CY / 1e3, shape.R / 1e3
    big, mid, fine, grit = noise(p, 3, 0), noise(p, 18, 1), noise(p, 100, 2), noise(p, 500, 3)
    run = noise(p * (1, 0.10, 1), 55, 4)
    c = np.zeros((len(p), 3))
    for k, v in BASE.items():
        c[kind == k] = v
    up = np.clip(n[:, 1], 0, 1)
    steep = ss(0.75, 0.35, np.abs(n[:, 1]))
    P = np.isin(kind, ('Paint', 'Head', 'Inside', 'Bolts'))
    relief, slot = np.zeros(len(p)), np.zeros(len(p))
    turn = np.degrees(np.arctan2(x, y - cy))                    # round the hull: 0 on top, 90 on the right

    def groove(on, dist, wide, deep, much=0.8, tone=0.5):
        k = on * ss(wide, wide * 0.4, np.abs(dist)) * np.where(level > 0, 0.75, 1.0)
        c[:] = mix(c, np.array(DARK) * tone, much * k)
        relief[:] -= deep * k
        slot[:] = np.maximum(slot, k)

    def weld(on, dist, wide=0.0075):
        """A bead over a joint, uneven, light on top, dirt beside it."""
        on = on * (level < 2)
        k = on * np.sqrt(np.clip(1 - (dist / wide) ** 2, 0, 1))
        relief[:] += 0.0022 * k * (0.7 + 0.5 * fine)
        c[:] = mix(c, LIGHT, 0.16 * k)
        c[:] = mix(c, DARK, 0.42 * on * ss(wide * 2.2, wide * 1.05, np.abs(dist)) * (np.abs(dist) > wide * 0.95))

    def rivets(on, dist, r=0.0065):
        on = on & (level < 2)
        c[:] = mix(c, LIGHT, 0.26 * on * ss(r, r * 0.6, dist))
        c[:] = mix(c, DARK, 0.55 * on * ss(r * 1.7, r * 1.15, dist) * (dist > r))
        relief[:] += 0.0022 * on * np.sqrt(np.clip(1 - (dist / r) ** 2, 0, 1))

    # ---- the paint, uneven and patched
    c[P] = (c * (0.84 + 0.18 * big + 0.16 * mid)[:, None])[P]
    patch = noise(p * (1, 0.8, 0.7) + 5, 2.4, 40)
    c = np.where(P[:, None], mix(c, (72, 80, 68), 0.45 * ss(0.50, 0.64, patch)), c)
    c = np.where(P[:, None], mix(c, (46, 53, 49), 0.45 * ss(0.46, 0.34, patch)), c)
    relief += P * (0.0016 * (noise(p, 5.5, 41) - 0.5) + 0.0008 * (noise(p, 14, 42) - 0.5) + 0.00012 * (grit - 0.5)) * np.isin(piece, ('hull', 'tail', 'warhead', 'hood', 'tankplateR', 'tankplateL', 'lockerplateR', 'lockerplateL', 'tank', 'locker'))

    # ---- hull: joints of the plates, long seams, hatches with their screws
    hull = np.isin(part, ('telo__hull', 'telo__tail'))
    radial = np.hypot(x, y - cy) > 0.05
    if hull.any():
        for at in (3.030, 2.560, 1.780, 0.930, 0.300, -0.250):
            groove(hull & radial, z - at, 0.0026, 0.0014, 0.7)
        weld(hull & radial, z + 0.985)
        for t0, za, zb in ((104, 2.35, 3.40), (-76, 2.35, 3.40), (112, 0.62, 2.33), (-98, 0.62, 2.33), (100, -0.50, 0.58), (-108, -0.50, 0.58), (180, -1.66, -0.52)):
            off = ((turn - t0 + 180) % 360 - 180) * np.pi / 180 * np.maximum(np.hypot(x, y - cy), 0.05)
            weld(hull & (z > za) & (z < zb), off, 0.0065)
        for t0, z0, h1, h2 in ((78, 1.52, 0.10, 0.085), (-78, 1.52, 0.10, 0.085), (118, 0.10, 0.13, 0.10), (-118, 0.10, 0.13, 0.10), (122, 2.72, 0.11, 0.09), (-122, 2.72, 0.11, 0.09)):
            u, v = z - z0, ((turn - t0 + 180) % 360 - 180) * np.pi / 180 * R
            edge = np.hypot(np.maximum(np.abs(u) - h1 + 0.03, 0), np.maximum(np.abs(v) - h2 + 0.03, 0)) - 0.03
            groove(hull, edge, 0.0024, 0.0016)
            near = np.min([np.hypot(np.abs(u) - a, np.abs(v) - b) for a, b in ((h1 - 0.016, h2 - 0.016), (0.0, h2 - 0.016), (h1 - 0.016, 0.0))], 0)
            rivets(hull, near, 0.0052)
            relief += hull * 0.0015 * ss(0.002, -0.002, edge)
    head = part == 'telo__warhead'
    if head.any():
        groove(head, z - 4.285, 0.0026, 0.0015, 0.7)
        groove(head, z - 3.560, 0.0022, 0.0012, 0.6)
        far = np.abs((turn + 7.5) % 15 - 7.5) * np.pi / 180 * 0.331
        rivets(head, np.hypot(far, z - 3.575 - 0.018), 0.0055)
        rivets(head, np.hypot(far, z - 4.262), 0.0055)
        for t0 in (92, -88):
            weld(head & (z < 4.285), ((turn - t0 + 180) % 360 - 180) * np.pi / 180 * 0.331, 0.0062)
    k = part == 'telo__collar'
    far = np.abs((turn + 5) % 10 - 5) * np.pi / 180 * 0.345
    rivets(k, np.hypot(far, np.minimum(np.abs(z - 3.399), np.abs(z - 3.447))), 0.0050)
    k = part == 'telo__straps'
    rivets(k, np.hypot(far, np.min([np.abs(np.abs(z - s / 1e3) - 0.012) for s in shape.STRAPS], 0)), 0.0042)
    if (level > 0).any():                                       # parts near by, paint far off
        groove((level > 1) & hull, np.min([np.abs(z - s / 1e3) for s in shape.STRAPS] + [np.abs(z - shape.FLANGE / 1e3)], 0), 0.012, 0, 0.55)
        for holes, name in ((shape.TANK_HOLES, 'tankplate'), (shape.LOCKER_HOLES, 'lockerplate')):
            k = np.char.startswith(piece, name) & (np.abs(n[:, 0]) > 0.7)
            q = np.min([np.hypot(z - a / 1e3, y - b / 1e3) - r / 1e3 for a, b, r in holes], 0)
            c = mix(c, (9, 11, 11), 0.94 * k * (level > 0) * ss(0.003, -0.002, q))
        k = (piece == 'slots')
        c[k] = 12

    # ---- the breakwater, tank, locker and plates
    hood = part == 'telo__hood'
    if hood.any():
        groove(hood & (n[:, 1] < 0.6), np.where(z > 3.05, x, 9.0), 0.0022, 0.0012, 0.5)
        rivets(hood & (np.abs(x) > 0.2) & (z < 2.98), np.hypot((y % 0.115) - 0.0575, z - np.interp(y * 1e3, shape.HOOD[:, 0], shape.HOOD[:, 3]) / 1e3 - 0.022), 0.0048)
        relief += hood * 0.0025 * (noise(p * (1, 0.7, 1) + 9, 7, 43) - 0.5)
    tank = part == 'telo__tank'
    if tank.any():
        groove(tank & (up < 0.6), y - 1.302, 0.0028, 0.0022)
        rivets(tank & (np.abs(n[:, 0]) > 0.6), np.hypot((z % 0.085) - 0.0425, y - 0.862), 0.0050)
        rivets(tank & (np.abs(n[:, 2]) > 0.6), np.hypot((x % 0.09) - 0.045, y - 1.278), 0.0048)
        top = tank & (up > 0.8)
        for s in (-1, 1):
            groove(top, np.maximum(np.abs(x - s * 0.15) - 0.062, np.abs(z - 1.85) - 0.055), 0.0022, 0.0012, 0.55)
    for name, o in (('tankplate', shape.TANK_PLATE), ('lockerplate', shape.LOCKER_PLATE)):
        k = np.char.startswith(piece, name) & (np.abs(n[:, 0]) > 0.7)
        if not k.any():
            continue
        rivets(k, np.hypot((z % 0.12) - 0.06, y - 0.812), 0.0060)
        if name == 'lockerplate':
            groove(k, z - shape.SPLIT / 1e3, 0.0030, 0.003)
            rivets(k, np.hypot((y % 0.10) - 0.05, np.abs(z - shape.SPLIT / 1e3) - 0.020), 0.0050)
    lock = np.isin(part, ('telo__locker', 'telo__doors'))
    if lock.any():
        body = part == 'telo__locker'
        for at in (0.282, 0.020):
            groove(body, z - at, 0.0026, 0.0016, 0.7)
        rivets(body & (n[:, 2] > 0.7), np.hypot((x % 0.11) - 0.055, y - 1.262), 0.0050)
        groove(body & (n[:, 2] > 0.7), np.maximum(np.abs(x) - 0.205, np.abs(y - 1.05) - 0.185), 0.0028, 0.002)
        rivets(body & (up > 0.7), np.hypot((z % 0.13) - 0.065, np.abs(x) - 0.190), 0.0050)
    seat = np.isin(part, ('telo__seat', 'telo__deck'))
    if seat.any():
        tread = ss(0.55, 0.95, np.abs(np.sin((x + z) * np.pi / 0.026))) * ss(0.55, 0.95, np.abs(np.sin((x - z) * np.pi / 0.026)))
        k = seat & (up > 0.8) & (level == 0)
        relief += k * 0.0010 * tread
        c = mix(c, LIGHT, 0.10 * k * tread)
    fins = np.isin(part, ('Line01__fins', 'sop__rudder', 'vop__planes'))
    if fins.any():
        r = np.where(np.isin(frame, ('sop',)), np.abs(y - cy), np.where(frame == 'vop', np.abs(x), np.maximum(np.abs(x), np.abs(y - cy))))
        rivets(fins & (frame != 'Line01'), np.hypot((r % 0.075) - 0.0375, z + 2.030), 0.0052)
        relief += fins * (frame != 'Line01') * 0.0014 * (np.abs(z + 2.105) < 0.045) * (np.abs(r - 0.27) < 0.12)

    # ---- light, rain and what the sea leaves: weed below, a pale line of salt, streaks
    out = P & (kind != 'Inside')
    c[out] = mix(c, LIGHT, 0.20 * up ** 1.4 * (0.6 + 0.7 * mid))[out]
    c[out] = mix(c, DARK, 0.42 * ss(0.54, 0.84, run) * steep)[out]
    c[out] = mix(c, LIGHT, 0.17 * ss(0.60, 0.85, noise(p * (1, 0.12, 1), 42, 5)) * steep)[out]
    low = ss(0.52, 0.24, y) * out
    c = mix(c, (50, 58, 38), 0.55 * low * ss(0.38, 0.66, 0.55 * big + 0.45 * mid))
    c = mix(c, (30, 36, 26), 0.45 * low * ss(0.50, 0.75, 0.5 * mid + 0.5 * fine))
    line = y - 0.700 - 0.05 * (big - 0.5)
    salt = np.exp(-(line / 0.020) ** 2) * 0.6 + 0.22 * ss(0.50, 0.92, noise(p, 34, 11)) * ss(0.2, 0.7, mid)
    c[out] = mix(c, (148, 150, 138), 0.34 * salt * ss(0.25, 0.65, 0.5 * mid + 0.5 * fine))[out]

    # ---- wear: edges rubbed, chips to the primer and to bare metal, rust that runs from rivets and joints
    seated = np.exp(-(((np.abs(x) - 0.33) / 0.06) ** 2)) * (np.exp(-(((z - 2.55) / 0.22) ** 2)) + np.exp(-(((z - 1.33) / 0.20) ** 2))) * ss(0.40, 0.6, y) + (part == 'telo__seat') * up * 0.8     # legs and boots
    rub = ss(6.0, 0.8, mm) * ss(0.25, 0.65, 0.6 * mid + 0.4 * fine)
    c[P] = mix(c, LIGHT, 0.44 * rub)[P]
    chip = ss(0.60, 0.67, 0.40 * mid + 0.35 * fine + 0.25 * grit + 0.14 * ss(4, 0.4, mm)) * ss(6, 1, mm)
    spot = ss(0.69, 0.75, 0.5 * mid + 0.35 * fine + 0.15 * grit + 0.10 * seated)
    c[P] = mix(c, UNDER, 0.60 * np.maximum(chip * 0.9, spot))[P]
    worn = P * np.clip(seated, 0, 1) * ss(0.44, 0.66, 0.5 * mid + 0.3 * fine + 0.2 * big)
    # the big scrape on the hood's brow, as on the boat in the photograph
    brow = hood * np.exp(-(((x + 0.11) / 0.13) ** 2 + ((y - 1.44) / 0.055) ** 2)) * (z > 2.99)
    bare = np.maximum.reduce([0.55 * worn, 1.5 * brow * ss(0.36, 0.48, 0.6 * mid + 0.4 * fine), P * ss(0.73, 0.82, 0.40 * mid + 0.35 * fine + 0.25 * grit + 0.22 * ss(2.5, 0.3, mm)) * ss(3.0, 0.4, mm)])
    c = mix(c, (142, 146, 138), 0.72 * np.clip(bare, 0, 1))
    scratch = ss(0.035, 0.012, np.abs(noise(p * (3, 3, 0.35), 26, 14) - 0.5)) * ss(0.56, 0.70, noise(p, 9, 15)) * ss(0.70, 0.40, np.abs(n[:, 2])) * out      # (along the boat: across it they would be loops)
    c = mix(c, LIGHT, 0.38 * scratch)
    rust = ss(0.62, 0.76, 0.5 * mid + 0.5 * fine) * (ss(5, 0.5, mm) * ss(0.42, 0.62, big) + 0.30 * low)
    rust = np.maximum(rust, 0.75 * ss(0.62, 0.80, noise(p * (1, 0.10, 1), 34, 12)) * ss(0.48, 0.66, big) * steep)
    c[P] = mix(c, (108, 66, 40), 0.50 * rust)[P]
    relief -= P * 0.00025 * np.clip(chip + spot + bare, 0, 1) + P * 0.00020 * scratch

    # ---- metal, pipes, switches
    for k_, to, much in (('Steel', (150, 150, 144), 0.45), ('Brass', (196, 164, 98), 0.45), ('Bronze', (206, 164, 100), 0.50), ('Copper', (186, 124, 88), 0.40), ('Black', (84, 84, 82), 0.40)):
        k = kind == k_
        c[k] = (c * (0.78 + 0.24 * mid + 0.16 * fine)[:, None])[k]
        c[k] = mix(c, to, much * ss(3.6, 0.4, mm) * ss(0.2, 0.6, mid))[k]
    k = np.isin(kind, ('Brass', 'Bronze', 'Copper'))            # verdigris, brown skin
    c[k] = mix(c, (74, 104, 86), 0.50 * ss(0.54, 0.74, 0.5 * mid + 0.5 * fine))[k]
    c[k] = mix(c, (62, 48, 34), 0.45 * ss(0.45, 0.70, 0.6 * big + 0.4 * mid))[k]
    k = kind == 'Steel'
    c[k] = mix(c, (104, 66, 42), 0.55 * ss(0.48, 0.72, 0.5 * mid + 0.5 * fine))[k]
    k = frame == 'sroub'
    if k.any():
        r = np.hypot(x, y - cy)
        c[k] = mix(c, (190, 150, 92), 0.35 * ss(0.10, 0.27, r) * ss(0.3, 0.7, mid))[k]
        relief += k * 0.0003 * np.sin(r * 2 * np.pi / 0.004) * (level == 0)
    k = kind == 'Yellow'
    c[k] = mix(c * (0.8 + 0.25 * mid)[:, None], (60, 48, 30), 0.55 * ss(0.55, 0.72, 0.5 * mid + 0.5 * fine))[k]

    # ---- the instruments' faces, as the first man sees them
    for name, (u0, v0, r0), first, last, marks, hand in (('depth', shape.GAUGES['depth'], -140, 140, 7, -98), ('pressure', shape.GAUGES['pressure'], -130, 130, 6, 62), ('clock', shape.GAUGES['clock'], 0, 330, 12, 128)):
        s = np.flatnonzero((part == 'telo__' + name) & (n @ shape.PANEL_N > 0.7))
        if not len(s):
            continue
        at = shape.PANEL_AT / 1e3
        u, v = x[s] - at[0] - u0 / 1e3, (p[s] - at) @ shape.PANEL_V - v0 / 1e3
        e, t, r = np.hypot(u, v), np.degrees(np.arctan2(u, v)), r0 / 1e3 * 0.86
        q = np.full((len(s), 3), 18.0)
        if name == 'clock':
            t = t % 360
        for many, inner, wide, tone in ((marks, 0.66, 0.042, (206, 210, 176)), ((marks - 1) * (5 if name != 'clock' else 1) + 1, 0.82, 0.020, (160, 164, 140))):
            step = (last - first) / (many - 1)
            near = np.abs((t - first + step / 2) % step - step / 2) * np.radians(1) * e
            q[(t > first - 3) & (t < last + 3 + 30 * (name == 'clock')) & (e < r * 0.93) & (e > r * inner) & (near < r * wide)] = tone
        for w, long, wide in ((hand, 0.80, 0.035),) + (((-35, 0.55, 0.05),) if name == 'clock' else ()):
            w = np.radians(w)
            q[(np.abs(u * np.cos(w) - v * np.sin(w)) < r * wide) & (u * np.sin(w) + v * np.cos(w) > -r * 0.15) & (e < r * long)] = (216, 218, 180)
        q[e < r * 0.10] = (96, 88, 70)
        c[s] = mix(q, (140, 150, 150), 0.14 * ss(0.0, r, v - u))
    s = np.flatnonzero((part == 'telo__card') & (n @ shape.PANEL_N > 0.7))
    if len(s):
        at, (u0, v0, r0, _) = shape.PANEL_AT / 1e3, shape.COMPASS
        u, v = x[s] - at[0] - u0 / 1e3, (p[s] - at) @ shape.PANEL_V - v0 / 1e3
        e, t, r = np.hypot(u, v), (np.degrees(np.arctan2(u, v)) + 24) % 360, r0 / 1e3 * 0.82
        q = np.full((len(s), 3), 20.0)
        on = e < r * 0.88
        q[on] = (192, 188, 164)
        for step, inner, wide in ((10, 0.74, 0.012), (30, 0.66, 0.022), (90, 0.44, 0.030)):
            near = np.abs((t + step / 2) % step - step / 2) * np.radians(1) * e
            q[on & (e > r * inner) & (near < r * wide)] = 24
        w = np.minimum(t, 360 - t)
        q[on & (e < r * 0.62) & (w < 14 * (1 - e / (r * 0.62)) + 2)] = (150, 32, 24)
        q[(np.abs(u) < r * 0.02) & (v > r * 0.6)] = (210, 60, 40)
        c[s] = mix(q, (170, 184, 184), 0.18 * ss(0.0, r, v - u))
    s = np.flatnonzero((part == 'telo__panel') & (n @ shape.PANEL_N > 0.7))
    if len(s):
        at = shape.PANEL_AT / 1e3
        u, v = x[s] - at[0], (p[s] - at) @ shape.PANEL_V
        for word, u0, v0, tall in (('DEPTH FT', -0.172, -0.071, 0.0090), ('H.P. AIR', 0.172, -0.067, 0.0090), ('PUMP', 0.002, -0.052, 0.0080), ('FWD', -0.128, -0.088, 0.0070), ('AFT', 0.108, -0.088, 0.0070)):
            im = softened(letters(word), tall, 0.0006)
            wide = tall * im.shape[1] / im.shape[0]
            c[s] = mix(c[s], (190, 188, 172), 0.85 * writing(im, u - u0 + wide / 2, v - v0 + tall / 2, wide, tall))
        near = np.min([np.hypot(np.abs(u) - a, v - b) for a, b in ((0.222, -0.080), (0.215, 0.030), (0.140, 0.092), (0.0, 0.092))], 0)
        c[s] = mix(c[s], (120, 104, 70), 0.9 * ss(0.0055, 0.0040, near))
        relief[s] += 0.0012 * ss(0.0055, 0.0030, near)

    # ---- behind the side plates nobody painted or cleaned: dark through their holes
    k = np.isin(part, ('telo__hull', 'telo__locker', 'telo__tank')) & (np.abs(x) > 0.15) & (y < 0.862)
    s = np.flatnonzero(k)
    if len(s):
        behind = inside(np.array(shape.TANK_PLATE[0]) / 1e3, z[s], y[s]) | inside(np.array(shape.LOCKER_PLATE[0]) / 1e3, z[s], y[s])
        c[s[behind]] = np.array((13.0, 15, 14))
        slot[s[behind]] = 1

    # ---- grime in the corners, light from above
    k = np.isin(kind, ('Dial',))
    open_ = np.where(k, np.clip(ao + 0.35, 0, 1), np.where(np.isin(piece, ('panel', 'handles', 'studs', 'compass', 'stick', 'pipes', 'switches', 'levers')) | (kind == 'Inside'), np.clip(ao * 1.15 + 0.14, 0, 1), ao))
    within = hood & (x * n[:, 0] + 2.0 * np.maximum(y - 1.39, 0) * n[:, 1] + (z - 2.80) * n[:, 2] < 0)       # the hood's inside: open to the rear, lighter than the bake has it
    open_ = np.where(within, np.clip(ao * 0.9 + 0.32, 0, 1), open_)
    c = mix(c, np.array(DARK, float) * 0.6, 0.45 * ss(0.55, 0.12, open_) * ~k)
    c *= ((0.36 + 0.64 * open_ ** 1.05) * (0.94 + 0.14 * n[:, 1]))[:, None]
    gloss = np.clip(n @ np.array((-0.3, 0.85, 0.42)), 0, 1) ** 9 * ao
    c += (gloss * np.where(P, 12, 5))[:, None] * np.array((0.95, 0.99, 1.0))

    light, rough = np.zeros(len(p)), np.zeros(len(p))
    for k_, (l, r) in SHINE.items():
        k = kind == k_
        light[k], rough[k] = l, r
    marred = np.clip(chip + spot + rust, 0, 1) * P
    light = light * (0.75 + 0.5 * mid) * (1 - 0.6 * marred) * (1 - 0.35 * np.clip(low, 0, 1)) + 0.10 * rub * P
    light += (0.55 - light) * 0.75 * np.clip(bare, 0, 1)
    rough = rough - 0.10 * rub * P + 0.18 * marred - 0.10 * np.clip(bare, 0, 1) + 0.14 * (fine - 0.5) + 0.12 * np.clip(low, 0, 1) - 0.10 * ss(0.5, 0.8, run) * steep * P
    keep['light'] = np.repeat((light * (1 - 0.95 * slot) * np.clip(ao, 0, 1) ** 0.8)[:, None], 3, 1)
    for k_, tint in (('Brass', (1.0, 0.84, 0.52)), ('Bronze', (1.0, 0.80, 0.50)), ('Copper', (1.0, 0.66, 0.48))):
        keep['light'] = np.where((kind == k_)[:, None], keep['light'] * tint, keep['light'])
    keep['gloss'] = np.clip(-0.4 * np.log2(np.clip(rough, 0.16, 1)), 0, 1)          # docs/Weapon_Pipeline.md: the gloss for a roughness
    keep['relief'] = relief
    return c
