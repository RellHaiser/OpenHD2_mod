"""What is painted where on the Moto Guzzi Trialce (tools/build_trialce.py): sand with sprayed brown and green, the Royal Army's plates, bare engine, leather, tyres, dust, wear; and what its maps show.

The camouflage is that of a restored one with a gun's pillar, which has the letters of a unit of 1944; those are left out here. The plates are the Royal Army's, white with a red "RoEto" and black
figures, as on a preserved one; the number is made up.

Places are in metres in the game's axes (x right, y up from the ground with the vehicle at rest, z ahead), in the vehicle or about a wheel's own middle. Colours are 0 to 255. The game has no light of
its own for gloss or dirt, so all of it is in the texture.
"""
import numpy as np

import trialce_source as shape
from jeep_paint import Look, askew, mix, writing
from opel_paint import softened
from surf import ss
from tiger_paint import shining

SAND = Look(paint=(178, 152, 104), camo=((118, 78, 58), (74, 76, 50)), under=(104, 74, 54), light=(208, 186, 142), dark=(98, 78, 50), inside=(158, 134, 92), dust=(176.0, 152, 110), dusty=0.80,
            number='21836', lens=(190, 186, 162))
LOOKS = {'e': SAND}
BASE = {'Rubber': (43, 41, 39), 'Steel': (84, 83, 80), 'Chassis': (112, 95, 66), 'Chrome': (142, 140, 134), 'Black': (34, 33, 32), 'Seat': (42, 38, 35), 'Red': (112, 20, 15),
        'Plate': (212, 208, 194), 'Engine': (128, 126, 119), 'Rust': (70, 54, 45), 'Grip': (190, 184, 164)}
RED, INK = (156, 30, 22), (24, 23, 22)
FRONT, REAR = shape.FRONT / 1e3, shape.REAR / 1e3
SIDE, STERN, PANEL = shape.SIDE / 1e3, shape.STERN / 1e3, shape.PANEL / 1e3
LENS = (0.950, 0.992)
LOCAL = ('WHEEL', 'COIL')


def painted(p, n, ids, names, ao, d, noise, letters, look, keep=None):
    """The colours; with a dict `keep` also what the normal and the specular map need (tiger_paint.shining)."""
    noise = askew(noise)
    part = np.array([x[0] for x in names])[ids].astype(str)
    kind = np.array([x[1] for x in names])[ids]
    level = np.array([x[2] for x in names])[ids]
    frame = np.char.partition(part, '__')[:, 0]
    piece = np.char.partition(part, '__')[:, 2]
    wheel, fixed = frame == 'WHEEL', ~np.isin(frame, LOCAL)
    p = p + np.array((0, shape.DROP / 1e3, 0)) * fixed[:, None]
    x, y, z = p.T
    k = np.isin(part, ('Mesh01__saddle', 'Line01__padL', 'Line01__padR')) & ((n[:, 1] > 0.6) | (kind == 'Rubber'))
    ao, mm = np.where(k, np.maximum(ao, 0.75), ao), np.where(k, 20.0, d * 1e3)             # (the small cap in the middle of these would show as a dark spot)
    big, mid, fine, grit = noise(p, 3.6, 0), noise(p, 21, 1), noise(p, 115, 2), noise(p, 540, 3)
    run = noise(p * (1, 0.08, 1), 60, 4)                       # what rain leaves on standing sheets
    c = np.zeros((len(p), 3))
    relief, worn_, metal, slot, wet = (np.zeros(len(p)) for _ in range(5))       # for the maps only: metres; bare places, bare steel, openings, oil, 0 to 1
    for k, v in dict(BASE, Paint=look.paint, Inside=look.inside, Lens=look.lens).items():
        c[kind == k] = v
    c[part == 'Box09__flywheel'] = (126, 125, 121)
    up = np.clip(n[:, 1], 0, 1)
    P, E = kind == 'Paint', kind == 'Engine'
    well = (frame == 'telo') & (z < PANEL - 0.004) & (z > -0.62) & (np.abs(x) < SIDE + 0.008)      # where the passengers' feet are
    room = (kind == 'Inside') | (part == 'telo__floor') | well & (np.abs(n[:, 0]) < 0.5)
    tint = P | np.isin(kind, ('Inside', 'Chassis'))

    # ---- paint: uneven; brown and green sprayed on with soft edges, the one beside the other; lighter above, streaks from the rain
    c[tint] = (c * (0.90 + 0.12 * big + 0.10 * mid)[:, None])[tint]
    sheet = P & fixed & ~np.isin(frame, ('Tlumic', 'SWHEEL', 'Box04', 'Loft04')) & (part != 'Box09__guard')
    rough = 0.10 * (noise(p, 9, 44) - 0.5) + 0.05 * (mid - 0.5)
    field = [noise(p * (1.0, 0.85, 1.0) + 7.3 * i, 3.1, 40 + i) for i in range(2)]
    first = ss(0.545, 0.590, field[0] + rough)
    second = ss(0.550, 0.595, field[1] + rough) * ss(0.540, 0.500, field[0] + rough)
    for tone, k in zip(look.camo, (first, second)):
        c = np.where(sheet[:, None], mix(c, np.array(tone, float) * (0.92 + 0.16 * mid)[:, None], 0.90 * k), c)
    base = c.copy()
    sky = up ** 1.6 * (0.75 + 0.5 * big)
    c[P] = mix(c, look.light, 0.20 * sky)[P]
    steep = ss(0.60, 0.30, np.abs(n[:, 1])) * fixed
    c[P] = mix(c, look.dark, 0.26 * ss(0.56, 0.86, run) * steep)[P]
    c[P] = mix(c, look.light, 0.14 * ss(0.60, 0.85, noise(p * (1, 0.10, 1), 44, 5)) * steep)[P]

    # ---- the engine: cast metal, dull, oil and dirt in its corners
    if E.any():
        c[E] = (c * (0.80 + 0.20 * mid + 0.12 * fine + 0.10 * grit)[:, None])[E]
        oil = ss(0.46, 0.72, 0.5 * mid + 0.3 * big + 0.2 * run) * (0.35 + 0.65 * ss(0.52, 0.30, y))
        c[E] = mix(c, (44, 38, 31), 0.60 * oil)[E]
        wet += E * oil * 0.7
        metal += E * 0.35 * (1 - oil)
        fin = np.isin(part, ('Box09__cylinder', 'Box09__head'))
        c[fin] = mix(c, (52, 45, 39), 0.42 + 0.25 * ss(0.4, 0.7, mid))[fin]
        far = fin & (level > 1)
        c[far] = (c * np.where((z * 1e3 % 14) > 6, 0.45, 1.12)[:, None])[far]
        k = (part == 'Box09__case') & (np.abs(x) < 0.0012)      # where its halves meet
        c[k] *= 0.4
    k = kind == 'Rust'
    c[k] = mix(c * (0.75 + 0.3 * mid + 0.2 * fine)[:, None], (112, 74, 48), 0.50 * ss(0.45, 0.70, 0.6 * mid + 0.4 * fine))[k]
    c[k] = mix(c, (46, 44, 42), 0.55 * ss(0.48, 0.70, big))[k]
    k = part == 'Box09__flywheel'
    if k.any():                                                # turned steel, oily
        r = np.hypot(y - 0.428, z - 0.178)
        c[k] = (c * (0.90 + 0.14 * np.sin(r * 5200) * 0.5 + 0.10 * mid)[:, None])[k]
        metal += k * 0.8

    # ---- the rubber on the tank: ribs; the covers of the tool boxes behind are perforated
    k = np.isin(part, ('Line01__padL', 'Line01__padR'))
    if k.any():
        rib = np.abs(((y + z * 0.35) * 1e3) % 11 - 5.5)
        c[k] = (c * np.where(rib < 1.7, 0.62, 1.16)[:, None])[k]
        relief -= k * 0.0012 * ss(2.6, 1.2, rib)

    # ---- the number plates
    fade = 0.94 - 0.45 * ss(0.58, 0.78, 0.6 * mid + 0.4 * fine)

    def words(s, what, u, v, tall, tone, wide=None, dot=0.0012, much=1.0):
        """`what` with its middle at u, v = 0, `tall` metres high; u to the reader's right."""
        im = softened(letters(what), tall, dot)
        wide = wide or tall * im.shape[1] / im.shape[0]
        c[s] = mix(c[s], tone, much * fade[s] * writing(im, u + wide / 2, v + tall / 2, wide, tall))

    def army(s, u, v, tall):
        """The Royal Army's letters, R and E with a small o and to raised above a line; u = 0 is where they begin. They are 2.1 times as long as high."""
        for what, at, high, rise in (('R', 0.32, 1.0, 0.0), ('o', 0.80, 0.52, 0.24), ('E', 1.24, 1.0, 0.0), ('to', 1.80, 0.52, 0.24)):
            words(s, what, u - at * tall, v - rise * tall, high * tall, RED, {'R': 0.56, 'o': 0.26, 'E': 0.50, 'to': 0.46}[what] * tall)
            if what in ('o', 'to'):
                line = (np.abs(u - at * tall) < (0.13 if what == 'o' else 0.23) * tall) & (np.abs(v + 0.12 * tall) < 0.045 * tall)
                c[s] = mix(c[s], RED, 0.9 * fade[s] * line)
    s = np.flatnonzero(part == 'Cylinder07__plate')
    if len(s):                                                 # on the front mudguard, curved as it is, to be read from both sides
        c[s] = c[s] * (0.86 + 0.14 * mid[s])[:, None]
        t, r = np.degrees(np.arctan2(y[s] - FRONT[1], z[s] - FRONT[2])), np.hypot(y[s] - FRONT[1], z[s] - FRONT[2])
        u, v = -np.where(n[s, 0] > 0, 1.0, -1.0) * np.radians(t - 73) * 0.434, r - 0.434
        army(s, u + 0.134, v, 0.056)
        words(s, look.number, u - 0.062, v, 0.060, INK, 0.136)
        edge = np.minimum(0.0480 - np.abs(v), np.radians(19 - np.abs(t - 73)) * 0.434)
        c[s] = mix(c[s], INK, 0.55 * fade[s] * (edge < 0.0024))
    s = np.flatnonzero((part == 'telo__plate') & (n[:, 2] < -0.6))
    if len(s):
        c[s] = c[s] * (0.86 + 0.14 * mid[s])[:, None]
        u, v = x[s] + SIDE - 0.171, y[s] - 0.630
        army(s, u + 0.094, v - 0.033, 0.054)
        words(s, look.number[:1], u - 0.064, v - 0.033, 0.056, INK)
        words(s, look.number[1:], u, v + 0.033, 0.056, INK, 0.170)
        edge = np.minimum(0.125 - np.abs(u), 0.070 - np.abs(v))
        c[s] = mix(c[s], INK, 0.5 * fade[s] * (edge < 0.0024))
    s = np.flatnonzero((part == 'Loft10__silencer') & (np.abs(n[:, 0]) > 0.3))
    relief[s] += 0.0012 * writing(softened(letters('MOTO GUZZI'), 0.022, 0.0012), -np.sign(x[s] + 0.3) * (z[s] + 1.21) + 0.09, y[s] - 0.255, 0.18, 0.022) if len(s) else 0

    # ---- wear: edges rubbed light, chips to the primer below, rust
    use = tint
    rub = ss(4.5, 0.6, mm) * ss(0.28, 0.7, 0.6 * mid + 0.4 * fine)
    c[use] = mix(c, look.light, 0.38 * rub)[use]
    chip = ss(0.61, 0.69, 0.40 * mid + 0.35 * fine + 0.25 * grit + 0.13 * ss(4, 0.4, mm)) * ss(5, 1, mm) * (0.15 + 0.85 * ss(0.42, 0.62, big))
    c[use] = mix(c, look.under, 0.65 * chip)[use]
    spot = ss(0.73, 0.79, 0.5 * mid + 0.35 * fine + 0.15 * grit) * (0.35 + 0.65 * up)
    c[use] = mix(c, look.under, 0.42 * spot)[use]
    worn_ += use * np.clip(chip + spot, 0, 1)
    relief -= use * (0.0004 * np.clip(chip + spot, 0, 1) + 0.0005 * ss(3.5, 0.3, mm))
    relief += P * fixed * 0.0009 * (noise(p, 7, 81) - 0.5)               # sheet is never quite flat
    knees = P & (frame == 'Line01') & (np.abs(x) > 0.08) & (z < 0.52)     # the rider's knees polish the tank
    c[knees] = mix(c, look.light, 0.28 * ss(0.40, 0.65, 0.6 * mid + 0.4 * big))[knees]
    # boots on the boards, the steps and in the well; hands on the arms and the grips
    step = np.isin(piece, ('floor', 'slats', 'stepedge', 'board', 'boardedge')) & (frame != 'Loft01') & ((frame == 'telo') & (piece != 'board') | (frame == 'Loft04'))
    step = step * 0.9 + (P & np.isin(piece, ('step', 'boardback'))) * 0.35 * ss(0.56, 0.30, y)
    bare = step * ss(0.48, 0.66, 0.5 * mid + 0.3 * fine + 0.2 * big)
    c = mix(c, (112, 104, 90), 0.60 * bare)
    metal += bare * 0.5
    worn_ += bare * 0.3
    rust = ss(0.66, 0.78, 0.5 * mid + 0.5 * fine) * (ss(5, 0.5, mm) * ss(0.45, 0.65, big) + 0.30 * ss(0.62, 0.30, y) * fixed)
    c[use] = mix(c, (98, 62, 40), 0.38 * rust)[use]
    for k_, to, much in (('Steel', (140, 138, 133), 0.55), ('Black', (94, 90, 84), 0.40), ('Seat', (104, 92, 78), 0.45), ('Engine', (182, 180, 172), 0.45), ('Grip', (214, 208, 190), 0.4)):
        k = kind == k_
        c[k] = (c * (0.86 + 0.16 * mid + 0.10 * fine)[:, None])[k]
        c[k] = mix(c, to, much * ss(3.6, 0.4, mm) * ss(0.25, 0.6, mid))[k]
        metal += k * np.isin(k_, ('Steel', 'Engine')) * 0.6 * ss(3.6, 0.4, mm) * ss(0.25, 0.6, mid)
    k = kind == 'Chrome'
    c[k] = mix(c, (92, 66, 46), 0.40 * ss(0.58, 0.72, 0.5 * mid + 0.5 * fine))[k]
    metal += k * 0.9 * ss(0.72, 0.58, 0.5 * mid + 0.5 * fine)
    k = kind == 'Grip'
    c[k] = mix(c, (92, 82, 66), 0.5 * ss(0.42, 0.66, 0.6 * mid + 0.4 * big))[k]

    # ---- saddle and bench: leather, polished where one sits, cracked, with seams
    k = kind == 'Seat'
    if k.any():
        crack = np.abs(noise(p, 66, 15) - 0.5)
        c[k] = mix(c, (22, 19, 17), 0.42 * ss(0.030, 0.008, crack))[k]
        c[k] = mix(c, (96, 86, 74), 0.40 * ss(0.42, 0.70, big) * np.maximum(up, 0.5 * (n[:, 2] > 0.5)))[k]
        relief += k * (0.0022 * noise(p, 14, 16) - 0.0006 * ss(0.030, 0.008, crack))
        q = k & np.isin(piece, ('back', 'cushion')) & ((n[:, 2] > 0.35) | (n[:, 1] > 0.5))
        for at in (0.0, 0.245):
            e = np.abs(np.abs(x) - at)
            c[q & (e < 0.0032)] *= 0.55
            relief -= q * 0.0030 * ss(0.0100, 0.0012, e)
        e = np.abs(z + 0.642) + (n[:, 1] < 0.7)
        c[q & (piece == 'cushion') & (e < 0.003)] *= 0.55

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
    k = piece == 'spokes'
    c[k] = mix(c * 0.92, (96, 82, 60), 0.4 * ss(0.4, 0.7, mid))[k]

    # ---- lamp glasses
    k = np.flatnonzero(kind == 'Lens')
    if len(k):
        u, v = x[k], y[k] - LENS[0]
        q = np.array(look.lens, float) * (0.82 + 0.13 * np.sin(u * 470))[:, None]
        q = mix(q, (234, 234, 222), 0.7 * ss(0.5, 0.05, np.hypot(u + 0.022, v - 0.028) / 0.095))
        c[k] = mix(q, (62, 60, 52), 0.75 * ss(0.62, 1.0, np.hypot(u, v) / 0.095))
    k = kind == 'Red'
    c[k] = mix(c * (0.8 + 0.3 * np.sin(x * 900))[:, None], (205, 92, 76), 0.35 * ss(0.62, 0.8, mid))[k]

    # ---- dust: thrown up by the wheels, lying on what is flat
    dust = np.array(look.dust, float)
    low = np.where(fixed, ss(0.78, 0.18, y), 0.45)
    sticks = np.where(room, 0.8, 1.0) * np.where(np.isin(kind, ('Plate', 'Lens', 'Red')), 0.35, 1.0)
    amount = (0.05 + 0.42 * low * ss(0.10, 0.75, 0.5 * big + 0.5 * mid) + 0.16 * up * ss(0.30, 0.75, mid)) * sticks * look.dusty
    near = np.min([np.hypot(y - q[1], z - q[2]) for q in (FRONT, REAR)], 0)
    amount += 0.20 * np.where(fixed & ~room, ss(0.62, 0.36, near), 0) * ss(0.78, 0.38, y) * ss(0.2, 0.7, mid)
    splash = ss(0.60, 0.74, 0.5 * noise(p, 50, 11) + 0.5 * fine) * low * sticks
    dusty = np.clip(amount + 0.25 * splash, 0, 0.85) * (0.5 + 0.5 * np.clip(ao, 0, 1))
    c = mix(c, dust * (0.86 + 0.25 * fine[:, None]), dusty)
    relief += np.where(wheel, 0.0004, 0.0008) * splash * fine
    under = fixed & (n[:, 1] < -0.5) & ~room & (y < 0.68)
    c = mix(c, (62, 54, 43), 0.40 * under)

    # ---- grime in the corners, light from above
    c = mix(c, np.array(look.dark, float) * 0.45, 0.46 * ss(0.55, 0.10, ao))
    open_ = np.where(room, np.clip(ao * 1.15 + 0.14, 0, 1), ao)
    c *= ((0.34 + 0.66 * open_ ** 1.05) * (0.95 + 0.13 * n[:, 1]))[:, None]
    gloss = np.clip(n @ np.array((-0.3, 0.85, 0.42)), 0, 1) ** 9 * ao
    c += (gloss * np.where(P & ~room, 10, np.where((kind == 'Seat') | E, 10, 2)))[:, None] * np.array((0.97, 0.99, 1.0))
    if keep is not None:
        relief += (kind == 'Lens') * 0.0005 * np.sin(x * 470)
        shown = kind.copy()                                    # the kinds that `shining` knows
        for k_, like in (('Inside', 'Paint'), ('Chassis', 'Paint'), ('Plate', 'Paint'), ('Red', 'Lens'), ('Black', 'Wood'), ('Rust', 'Muffler'), ('Chrome', 'Steel'), ('Seat', 'Wood'), ('Engine', 'Steel'), ('Grip', 'Wood')):
            shown[kind == k_] = like
        zero = np.zeros(len(p))
        shining(keep, p, shown, ao, noise, mid, fine, relief, E * 0.5 * ~np.isin(piece, ('cylinder', 'head', 'fins')), rub=rub * use, worn=np.clip(worn_, 0, 1), metal=np.clip(metal, 0, 1), soot=zero,
                there=zero, slot=slot, wet=np.clip(wet, 0, 1), dusty=dusty, under=under, skin=np.where(wheel, 0.20, 0.40))
    return c


def burnt(p, n, ids, names, ao, d, noise, letters, look):
    """The same after the fire: soot, bare rust, ash on top."""
    c = painted(p, n, ids, names, ao, d, noise, letters, look)
    noise = askew(noise)
    kind = np.array([x[1] for x in names])[ids]
    big, mid, fine = noise(p, 4.4, 20), noise(p, 18, 21), noise(p, 95, 22)
    soft = 0.5 * big + 0.3 * mid + 0.2 * fine
    c = c * 0.40
    rust = np.stack((92 + 30 * fine, 52 + 18 * fine, 30 + 8 * fine), 1) * (0.35 + 0.65 * ao)[:, None]
    c = mix(c, rust * 0.80, np.where(~np.isin(kind, ('Rubber', 'Seat', 'Grip')), 0.74 * ss(0.42, 0.64, soft), 0.10))
    c = mix(c, (15, 14, 13), 0.75 * ss(0.50, 0.68, 0.6 * noise(p, 6, 23) + 0.4 * mid))
    return mix(c, (96, 92, 86), 0.34 * np.clip(n[:, 1], 0, 1) * ss(0.52, 0.75, 0.5 * mid + 0.5 * fine) * ao)
