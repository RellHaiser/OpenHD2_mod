"""What is painted where on the Sd.Kfz. 222 (tools/build_sdkfz222.py): the two paints, crosses and numbers, dust, wear, the light inside.

Places are in metres in the game's axes (x right, y up, z ahead), in the vehicle or about a moving part's own frame.
Colours are 0 to 255. The game has no light of its own for gloss or dirt, so all of it is in the texture.
"""
import numpy as np

import sdkfz222_source as shape
from insignia import africa_corps, dabbed, panzer_15
from jeep_paint import Look, askew, mix, writing
from surf import ss

# Dark yellow, on which the crews sprayed red-brown and olive green, as ordered in February 1943.
EUROPE = Look(paint=(136, 121, 83), camo=((92, 60, 44), (78, 84, 55)), under=(74, 76, 75), light=(170, 156, 114), dark=(84, 72, 48), can=(118, 106, 74), canvas=(116, 106, 76),
              dust=(134.0, 119, 90), dusty=0.8, number=('WH', '320641'), lens=(116, 106, 76))
# Sand over the dark grey the cars came in: it wears through at the edges.
AFRICA = Look(paint=(150, 126, 86), camo=(), under=(72, 74, 74), light=(184, 162, 120), dark=(104, 83, 54), can=(134, 114, 78), canvas=(140, 124, 88),
              dust=(166.0, 143, 104), dusty=1.15, number=('WH', '726418'), lens=(176, 176, 166),
              emblem='palm')
# Dark grey, as they came from the works until 1943.
GREY = Look(paint=(70, 73, 76), camo=(), under=(96, 74, 58), light=(110, 115, 119), dark=(38, 38, 37), can=(66, 70, 72), canvas=(112, 106, 82),
            dust=(126.0, 112, 87), dusty=0.58, number=('WH', '248153'), lens=(116, 106, 76))
BASE = {'Rope': (138, 118, 84), 'Brass': (128, 100, 52), 'Blanket': (88, 84, 74), 'Lamp': (110, 22, 16), 'Inside': (150, 143, 120), 'Rubber': (43, 41, 39), 'Steel': (58, 59, 61), 'Mount': (66, 69, 70), 'Wood': (120, 88, 54), 'Leather': (52, 42, 34), 'Dark': (42, 42, 42),
        'White': (196, 192, 180), 'Rust': (88, 60, 44)}
CROSS = 0.092                                            # half a cross on the sides


def cross(u, v, r):
    """The bar cross: 0 nothing, 1 white, 2 black."""
    a, b = np.abs(u), np.abs(v)
    w = r * 0.36
    arm = ((a < w) & (b < r)) | ((b < w) & (a < r))
    black = ((a < w * 0.56) & (b < r)) | ((b < w * 0.56) & (a < r))
    return arm.astype(int) + (arm & black)


def turning(p, n, ids, names, ao):
    """The turret's shadow on the deck as a round one: the turret turns, its outline must not stay behind in the paint."""
    deck = (np.array([x[0] for x in names])[ids] == 'telo__plates') & (n[:, 1] > 0.97) & (np.abs(p[:, 1] - shape.DECK / 1e3) < 0.012)
    return np.where(deck, 0.22 + 0.75 * ss(0.70, 0.86, np.hypot(p[:, 0], p[:, 2] - shape.TURRET / 1e3)), ao)


def painted(p, n, ids, names, ao, d, noise, letters, look, keep=None):
    noise = askew(noise)
    ao = turning(p, n, ids, names, ao)
    part = np.array([x[0] for x in names])[ids].astype(str)
    kind = np.array([x[1] for x in names])[ids]
    level = np.array([x[2] for x in names])[ids]
    frame = np.char.partition(part, '__')[:, 0]
    piece = np.char.partition(part, '__')[:, 2]
    fixed = ~np.isin(frame, ('WHEEL', 'SWHEEL', 'ARM'))
    x, y, z = p.T
    mm = d * 1e3
    big, mid, fine, grit = noise(p, 4, 0), noise(p, 22, 1), noise(p, 110, 2), noise(p, 520, 3)
    run = noise(p * (1, 0.08, 1), 62, 4)                       # what rain leaves on standing plates
    base = dict(BASE, Paint=look.paint, Wheel=look.paint, Can=look.can, Canvas=look.canvas, Lens=look.lens)
    c = np.zeros((len(p), 3))
    relief, slot, worn_, metal, soot, wet = (np.zeros(len(p)) for _ in range(6))           # metres; dark openings, rubbed and bare places, soot, grease: 0 to 1
    for k, v in base.items():
        c[kind == k] = v
    P = np.isin(kind, ('Paint', 'Wheel'))
    can = kind == 'Can'
    up = np.clip(n[:, 1], 0, 1)

    # ---- which side of a plate this is: the inside of hull, doors and turret is painted ivory
    mid_of = np.stack((np.zeros(len(p)), np.where(frame == 'vez', 1.70, 1.05), np.clip(z, -1.9, 1.3)), 1)
    mid_of[frame == 'vez', 2] = shape.TURRET / 1e3
    inner = P & np.isin(piece, ('plates', 'walls', 'panel')) & (((p - mid_of) * n).sum(1) < 0) | np.isin(piece, ('floor', 'bulkhead', 'bulkfit', 'lip', 'dash', 'inner', 'racks')) | (part == 'vez__base')
    engine = inner & (frame == 'telo') & (z < -1.05)

    # ---- the paint: patches, camouflage with soft edges, wear down to the grey below
    c[P | can] = (c * (0.90 + 0.12 * big + 0.10 * mid)[:, None])[P | can]
    shift = np.where(frame == 'WHEEL', 7.0, 0.0)[:, None]
    for i, tone in enumerate(look.camo):
        # (bands from top to bottom, wandering along the car)
        f = noise(p * (0.8, 0.55, 1.25) + shift + 13.1 * i, 1.5, 40 + i) + 0.16 * (noise(p, 7, 44 + i) - 0.5) + 0.05 * (fine - 0.5)
        k = ss(0.545, 0.605, f) * np.where(kind == 'Wheel', 0.45, 1.0)
        c = np.where((P | can)[:, None], mix(c, np.array(tone, float) * (0.92 + 0.16 * mid)[:, None], 0.92 * k), c)
    out = (P | can) & ~inner
    sky = up ** 1.6 * (0.75 + 0.5 * big)
    c[out] = mix(c, look.light, 0.22 * sky)[out]
    steep = ss(0.60, 0.30, np.abs(n[:, 1])) * fixed                    # rain runs down where it can
    streak = ss(0.56, 0.86, run) * steep
    c[out] = mix(c, look.dark, 0.34 * streak)[out]
    pale = ss(0.60, 0.85, noise(p * (1, 0.10, 1), 40, 5)) * steep
    c[out] = mix(c, look.light, 0.20 * pale)[out]

    # ---- crosses and numbers
    if level.min() < 3:
        s = np.flatnonzero((part == 'telo__plates') & ~inner)
        q = np.zeros(len(s), int)
        side = (np.abs(n[s, 0]) > 0.75) & (y[s] > 1.45)
        q = np.where(side, cross(z[s] + (0.27 if look.emblem else 0.18), (y[s] - 1.553) / 0.857, CROSS), q)
        back = (n[s, 2] < -0.6) & (z[s] < -1.9)
        q = np.where(back, cross(x[s], (y[s] - 1.12) / 0.82, 0.115), q)
        worn = (0.90 - 0.55 * ss(0.55, 0.75, 0.6 * mid[s] + 0.4 * fine[s]))
        c[s] = mix(c[s], (206, 202, 190), worn * (q == 1))
        c[s] = mix(c[s], (30, 30, 31), worn * (q == 2))
        if look.emblem == 'palm':                              # the Africa Corps' on the sides' front ends, on a patch of the old grey; ahead of it the 15th Panzer Division's
            u, v = z[s] * np.sign(x[s]), y[s]                   # (to the right for the one who looks at that side)
            at = lambda z_, y_, k_: (u - z_ * np.sign(x[s]), (v - y_) / k_)                          # noqa: E731
            a_, b_ = at(0.020, 1.5525, 0.857)
            c[s] = mix(c[s], look.under, 0.92 * side * dabbed(a_, b_, 0.205, 0.236, 0.6 * mid[s] + 0.4 * fine[s]))
            c[s] = mix(c[s], (212, 208, 196), side * (0.96 - 0.35 * ss(0.58, 0.78, 0.6 * mid[s] + 0.4 * fine[s])) * africa_corps(a_, b_, 0.205))
            a_, b_ = at(0.452, 1.577, 0.80)
            fore = (n[s, 0] * x[s] > 0.3) & (z[s] > 0.30) & (y[s] > 1.4)
            c[s] = mix(c[s], (134, 36, 27), fore * worn * panzer_15(a_, b_, 0.086))
    k = kind == 'White'
    if k.any():
        c[k] = (c * (0.86 + 0.14 * mid)[:, None])[k]
        im, a_, b_ = letters('-'.join(look.number)), letters(look.number[0]), letters(look.number[1])
        s = np.flatnonzero(part == 'telo__plate')
        v = (y[s] - 0.835) / np.cos(np.radians(35))
        for q, pic, u, vv, tall in ((s, im, x[s], v, 0.060),):
            wide = min(tall * pic.shape[1] / pic.shape[0], 0.44)
            ink = writing(pic, -u + wide / 2, vv + tall / 2, wide, tall) * (n[q, 2] > 0.4)
            c[q] = mix(c[q], (24, 24, 24), 0.92 * ink)
            rim = np.minimum(0.24 - np.abs(u), 0.05 - np.abs(vv)) * 1e3
            c[q] = mix(c[q], (24, 24, 24), 0.9 * ss(5, 4, rim))
        s = np.flatnonzero(part == 'wingRR__plate')
        v = (y[s] - 1.005) / 0.866
        for pic, mid_v in ((a_, 0.048), (b_, -0.048)):
            tall = 0.066
            wide = min(tall * pic.shape[1] / pic.shape[0], 0.215)
            ink = writing(pic, x[s] - 0.854 + wide / 2, v - mid_v + tall / 2, wide, tall) * (n[s, 2] < -0.4)
            c[s] = mix(c[s], (24, 24, 24), 0.92 * ink)
        rim = np.minimum(0.125 - np.abs(x[s] - 0.854), 0.110 - np.abs(v)) * 1e3
        c[s] = mix(c[s], (24, 24, 24), 0.9 * ss(5, 4, rim))
    # the tyres' pressure, on the wings' edges
    s = np.flatnonzero((piece == 'wing') & (np.abs(n[:, 0]) > 0.8) & (level == 0))
    if len(s):
        im = letters('4,5 atu')
        tall = 0.036                                                   # (nine texels: smaller ones cannot be read)
        wide = tall * im.shape[1] / im.shape[0]
        way = np.where(x[s] > 0, -1.0, 1.0)
        near = np.linspace(-0.0017, 0.0017, 5)                         # (the middle of what one texel covers)
        for zz, yy, k_ in ((1.40, 1.090, -0.150), (-1.35, 1.150, -0.036)):
            v = y[s] - (yy + k_ * (z[s] - zz))
            ink = np.mean([writing(im, -way * (z[s] - zz) + wide / 2 + e, v + tall / 2 + q, wide, tall) for e in near for q in near], 0)
            c[s] = mix(c[s], (206, 202, 190), 0.90 * np.clip(1.5 * ink, 0, 1))

    # ---- wear: edges rubbed light, then through to the grey, bare steel at the sharpest
    use = P | can
    rub = ss(6.0, 0.8, mm) * ss(0.28, 0.7, 0.6 * mid + 0.4 * fine)
    c[use] = mix(c, look.light, 0.45 * rub)[use]
    chip = ss(0.60, 0.68, 0.40 * mid + 0.35 * fine + 0.25 * grit + 0.13 * ss(4, 0.4, mm)) * ss(6, 1, mm) * (0.15 + 0.85 * ss(0.42, 0.62, big))
    c[use] = mix(c, look.under, 0.70 * chip)[use]
    spot = ss(0.72, 0.78, 0.5 * mid + 0.35 * fine + 0.15 * grit) * (0.35 + 0.65 * up)
    c[use] = mix(c, look.under, 0.55 * spot)[use]
    relief -= use * 0.0008 * np.clip(chip + spot, 0, 1)
    worn_ += use * np.clip(chip + spot, 0, 1)
    rust = ss(0.64, 0.76, 0.5 * mid + 0.5 * fine) * ss(5, 0.5, mm) * ss(0.45, 0.65, big)
    c[use] = mix(c, (96, 62, 40), 0.40 * rust)[use]
    for k_, to, much in (('Steel', (112, 112, 112), 0.55), ('Mount', (120, 121, 118), 0.45), ('Dark', (96, 92, 86), 0.40), ('Leather', (104, 82, 60), 0.45)):
        k = kind == k_
        c[k] = (c * (0.86 + 0.16 * mid + 0.10 * fine)[:, None])[k]
        c[k] = mix(c, to, much * ss(3.6, 0.4, mm) * ss(0.25, 0.6, mid))[k]
        metal += k * (k_ in ('Steel', 'Mount')) * 0.6 * ss(3.6, 0.4, mm) * ss(0.25, 0.6, mid)
    k = np.isin(kind, ('Steel', 'Mount'))                              # blued steel: the sky in it
    c[k] = mix(c, (118, 124, 132), 0.22 * up * (0.7 + 0.6 * big))[k]
    k = kind == 'Wood'
    if k.any():
        grain = noise(p * (1, 1, 0.12) + 3, 300, 8)
        c[k] = (c * (0.72 + 0.45 * grain)[:, None])[k]
        relief += k * 0.0005 * grain
    k = part == 'wingRL__bottle'                                       # the extinguisher: painted, with a paper label
    c[k] = np.array(look.paint) * 0.92 * (0.9 + 0.2 * mid[k])[:, None]
    lab = k & (np.abs((y - 0.94)) < 0.045) & (n[:, 0] < 0.3)
    c[lab] = mix(c, (176, 164, 128), 0.8 * ss(0.8, 0.5, fine))[lab]
    k = kind == 'Rust'
    c[k] = mix(mix(c, (124, 80, 50), 0.6 * ss(0.4, 0.7, 0.6 * mid + 0.4 * fine)), (46, 42, 40), 0.55 * ss(0.5, 0.75, noise(p, 9, 9)))[k]
    relief += k * 0.0010 * (fine - 0.5)
    k = kind == 'Canvas'
    if k.any():
        weave = 0.5 + 0.25 * np.sin(p @ (2300, 900, 0)) + 0.25 * np.sin(p @ (0, 1700, 1900))
        c[k] = (c * (0.80 + 0.12 * weave + 0.16 * mid)[:, None])[k]
        relief += k * 0.0035 * noise(p * (1, 2.5, 1), 14, 12)                # its folds
        slit = k & np.char.endswith(part, '__cover') & (np.abs(np.abs(x) - 0.573) < 0.036) & (np.abs(y - 1.096) < 0.012) & (n[:, 2] > 0.5)
        c[slit] = (18, 18, 18)
        slot += slit
        s = np.flatnonzero(k & np.isin(piece, ('roll', 'cover', 'fold0', 'fold1', 'fold2', 'pocket')))          # stains and folds
        c[s] = mix(c[s], np.array(look.canvas) * 0.55, 0.55 * ss(0.50, 0.72, 0.6 * big[s] + 0.4 * mid[s]))
        c[s] = mix(c[s], np.array(look.canvas) * 1.22, 0.45 * ss(0.55, 0.75, noise(p[s] * (1, 2.5, 1), 14, 12)) * (0.4 + 0.6 * up[s]))
        # the spare wheel's cover: seams round its edge, a star of folds towards the lacing
        s = np.flatnonzero(frame == 'SPARE')
        r_ = np.hypot(y[s], z[s])
        c[s] = mix(c[s], np.array(look.canvas) * 0.45, 0.7 * ss(0.0035, 0.0010, np.abs(r_ - 0.415)) + 0.5 * ss(0.0030, 0.0010, np.abs(r_ - 0.235)))
        relief[s] -= 0.0020 * ss(0.0060, 0.0010, np.minimum(np.abs(r_ - 0.415), np.abs(r_ - 0.235)))
        dots = (np.abs((np.arctan2(y[s], z[s]) * 60) % 1 - 0.5) < 0.28) & (np.abs(np.abs(r_ - 0.415) - 0.008) < 0.0016)
        c[s[dots]] = np.array(look.canvas) * 1.25
    k = kind == 'Rope'                                                 # three strands, laid round each other
    if k.any():
        lay = 0.5 + 0.5 * np.sin(p[k] @ (1.0, 0.9, 0.9) * 2 * np.pi / 0.0135)
        c[k] = (c[k] * (0.62 + 0.50 * lay ** 0.7 + 0.14 * (mid[k] - 0.5))[:, None])
        c[k] = mix(c[k], (74, 62, 44), 0.4 * ss(0.5, 0.75, big[k]))
        relief[k] += 0.0012 * lay
    k = kind == 'Blanket'
    if k.any():
        c[k] = (c * (0.84 + 0.14 * mid + 0.18 * fine)[:, None])[k]
        c[k & (np.abs(np.abs(x - 0.80) - 0.085) < 0.009)] = (128, 122, 106)          # its stripes
    k = kind == 'Lamp'                                                 # stop lamps are red; the convoy's lights yellowish
    if k.any():
        c[k & (x < -0.82)] = (150, 136, 74)
        c[k] = (c * (0.72 + 0.5 * up + 0.18 * mid)[:, None])[k]
    k = piece == 'mirrorglass'
    c[k] = (np.array((118.0, 128, 136)) * (0.80 + 0.35 * ss(1.30, 1.40, y))[:, None])[k]
    k = piece == 'glass'                                               # the telescope's
    c[k] = (30, 38, 46)
    k = (kind == 'Lens') & ~np.isin(piece, ('mirrorglass', 'glass'))
    if k.any():
        u, v = (np.abs(x[k]) - 0.573) / 0.103, (y[k] - 1.096) / 0.103
        q = np.array(look.lens, float) * (0.70 + 0.12 * np.sin(u * 46))[:, None]
        q = mix(q, (226, 228, 220), 0.7 * ss(0.5, 0.05, np.hypot(u + 0.25, v - 0.3)))
        c[k] = mix(q, (58, 56, 50), 0.75 * ss(0.62, 1.0, np.hypot(u, v)))
        relief[k] += 0.0005 * np.sin(u * 46)

    # ---- inside: ivory paint, trodden and greasy where people climb; bare red primer round the engine
    ivory = np.array(BASE['Inside']) * (0.86 + 0.12 * mid + 0.10 * big)[:, None]
    ivory = mix(ivory, (92, 84, 66), 0.5 * ss(0.46, 0.78, 0.6 * mid + 0.4 * big) * ss(1.5, 0.6, y))
    ivory = mix(ivory, (70, 70, 66), 0.65 * ss(0.62, 0.70, 0.45 * mid + 0.35 * fine + 0.2 * ss(5, 0.5, mm)))
    c[inner] = ivory[inner]
    c[engine] = (np.array((92.0, 58, 46)) * (0.8 + 0.3 * mid)[:, None])[engine]
    k = piece == 'floor'
    if k.any():                                                        # tread plate, muddy
        t = np.abs(((x + z) * 1e3) % 46 - 23) < 5
        t = np.where((np.floor((x - z) * 1e3 / 46) % 2) > 0, t, np.abs(((x - z) * 1e3) % 46 - 23) < 5)
        q = np.where(t[:, None], (112.0, 107, 94), (78, 74, 66))
        c[k] = mix(q, look.dust, 0.35 * ss(0.3, 0.7, big))[k]
        relief += k * 0.0014 * t
        metal += k * 0.35 * t
    # the driver's instruments
    s = np.flatnonzero((part == 'telo__dash') & (n[:, 2] < -0.6))
    if len(s):
        q = np.full((len(s), 3), 62.0)
        for X, r in ((-0.300, 0.050), (-0.170, 0.050), (-0.060, 0.034), (0.030, 0.034)):
            e = np.hypot(x[s] - X, y[s] - 1.293)
            t = np.degrees(np.arctan2(-(x[s] - X), y[s] - 1.293))
            q[e < r] = (17, 17, 17)
            q[np.abs(e - r) < 0.0028] = (120, 118, 110)
            q[(e < r * 0.86) & (e > r * 0.66) & (np.abs((t + 9) % 18 - 9) < 2.2) & (np.abs(t) < 130)] = (204, 200, 180)
            w = np.radians(-70)
            q[(np.abs((x[s] - X) * np.cos(w) - (y[s] - 1.293) * np.sin(w)) < 0.0014) & (e < r * 0.8) & ((x[s] - X) * np.sin(w) + (y[s] - 1.293) * np.cos(w) > 0)] = (200, 190, 150)
        c[s] = q
    # boxes of ammunition: a white line of writing on each
    s = np.flatnonzero(part == 'telo__ammo')
    if len(s):
        c[s] = np.array((76.0, 80, 78)) * (0.85 + 0.25 * mid[s])[:, None]
        k = (np.abs(((z[s] + 0.93) % 0.165) - 0.07) < 0.045) & (np.abs(y[s] - 0.80) < 0.012) & (np.abs(n[s, 0]) > 0.6) & (fine[s] > 0.42)
        c[s[k]] = (170, 168, 158)

    # ---- the tyres
    r, a = np.hypot(y, z), np.arctan2(y, z)
    k = kind == 'Rubber'
    if k.any():
        for at in (0.268, 0.300, 0.385):
            c[k] = mix(c, (22, 21, 20), 0.6 * ss(0.0026, 0.0008, np.abs(r - at)))[k]
            relief -= k * 0.0014 * ss(0.0050, 0.0010, np.abs(r - at))
        relief += k * 0.0010 * (fine - 0.5)
        side = k & (r < 0.415)
        c[side] = mix(c, (88, 82, 72), 0.35 * ss(0.32, 0.7, 0.5 * mid + 0.5 * big))[side]
        tread = k & (r >= 0.415)
        w = (a / (2 * np.pi) * 32 + np.where(x < 0, 0.5, 0)) % 1
        if tread.any():
            shoulder = (np.abs(w - 0.5) > 0.24) & (np.abs(x) > 0.034)
            middle = (np.abs((w + np.abs(x) * 9) % 1 - 0.5) < 0.32) & (np.abs(x) < 0.027) & (np.abs(x) > 0.004)
            lug = np.isin(part, ('WHEEL__lugs', 'WHEEL__bars'))
            deep = ~lug & ((level == 0) | ~(shoulder | middle))        # (near by the bars are there: what lies between them is only darker)
            q = np.where(deep[:, None], c * 0.58, c)
            c[tread] = mix(q, (96, 88, 76), 0.45 * ss(0.3, 0.65, 0.5 * mid + 0.5 * fine))[tread]
    k = (kind == 'Wheel') & (level > 1)
    if k.any():
        far = np.abs((np.degrees(a) + 15) % 60 - 30) < 7
        c[k & (np.abs(r - 0.095) < 0.012) & far] = np.array(look.dark, float)
        c[k & (r > 0.205)] *= 0.82

    # ---- dust: thrown up by the wheels, lying on what is flat
    dust = np.array(look.dust, float)
    room = inner | np.isin(piece, ('driverseat', 'driverback', 'seatframe', 'dash', 'dials', 'cables', 'pedals', 'levers', 'radio', 'radioface', 'headset', 'ammo', 'ammofit', 'tins', 'transmission', 'magazines')) | np.isin(frame, ('SWHEEL', 'lafeta', 'kozlik'))
    low = np.where(fixed, ss(0.95, 0.40, y), 0.62)
    sticks = np.where(room, 0.25, 1.0) * np.where(np.isin(kind, ('White', 'Lens')), 0.5, 1.0) * np.where(np.isin(frame, ('BARREL02_00', 'kolibka', 'magazin')), 0.35, 1.0)
    amount = (0.06 + 0.50 * low * ss(0.10, 0.75, 0.5 * big + 0.5 * mid) + 0.20 * up * ss(0.30, 0.75, mid)) * sticks * look.dusty
    amount += 0.22 * np.where(fixed & ~room, ss(0.6, 0.0, np.abs(np.abs(z) - 1.41)), 0) * ss(1.15, 0.5, y) * ss(0.2, 0.7, mid)
    splash = ss(0.60, 0.74, 0.5 * noise(p, 45, 11) + 0.5 * fine) * low * sticks
    dusty = np.clip(amount + 0.26 * splash, 0, 0.85) * (0.5 + 0.5 * np.clip(ao, 0, 1))
    c = mix(c, dust * (0.86 + 0.25 * fine[:, None]), dusty)
    relief += np.where(fixed, 0.0012, 0.0004) * splash * fine
    under = fixed & (n[:, 1] < -0.5) & ~inner & (y < 1.25)
    c = mix(c, (58, 50, 40), 0.55 * under)
    # soot at the muzzle and round the exhausts
    k = frame == 'BARREL02_00'
    c[k] = mix(c, (24, 23, 23), 0.6 * ss(1.30, 1.42, z))[k]
    soot += k * ss(1.30, 1.42, z)
    # ---- grime in the corners, light from above; the hull is closed but for the turret, so lift its light
    c = mix(c, np.array(look.dark, float) * 0.45, 0.50 * ss(0.55, 0.10, ao))
    open_ = np.where(room | (frame == 'telo') & inner, np.clip(ao * 1.25 + 0.24, 0, 1), ao)
    c *= ((0.34 + 0.66 * open_ ** 1.05) * (0.95 + 0.13 * n[:, 1]))[:, None]
    if keep is not None:
        from tiger_paint import shining                        # (here, as that file takes the cross from this one)
        shown = kind.copy()                                    # the kinds that `shining` knows
        for k_, like in (('Can', 'Paint'), ('Inside', 'Paint'), ('White', 'Paint'), ('Mount', 'Steel'), ('Brass', 'Steel'), ('Lamp', 'Lens'), ('Rust', 'Muffler'), ('Blanket', 'Canvas'), ('Rope', 'Canvas')):
            shown[kind == k_] = like
        shining(keep, p, shown, ao, noise, mid, fine, relief, np.zeros(len(p)), rub=rub, worn=worn_, metal=metal, soot=soot, there=np.zeros(len(p)), slot=slot, wet=wet, dusty=dusty, under=under,
                skin=np.where(np.isin(piece, ('plates', 'walls', 'panel', 'plate')), 0.6, np.where(~fixed | can, 0.35, 1.0)))      # (plates are rolled, wheels and cans pressed: smoother than sheet)
    return c


def burnt(p, n, ids, names, ao, d, noise, letters, look, keep=None):
    """The same after the fire: soot, bare rust, ash on top."""
    c = painted(p, n, ids, names, ao, d, noise, letters, look)
    ao = turning(p, n, ids, names, ao)
    noise = askew(noise)
    kind = np.array([x[1] for x in names])[ids]
    big, mid, fine = noise(p, 4, 20), noise(p, 17, 21), noise(p, 95, 22)
    soft = 0.5 * big + 0.3 * mid + 0.2 * fine
    c = c * 0.42
    rust = np.stack((92 + 30 * fine, 52 + 18 * fine, 30 + 8 * fine), 1) * (0.35 + 0.65 * ao)[:, None]
    metal = ~np.isin(kind, ('Canvas', 'Rubber', 'Leather', 'Wood'))
    c = mix(c, rust * 0.80, np.where(metal, 0.72 * ss(0.42, 0.64, soft), 0.10))
    c = mix(c, (15, 14, 13), 0.75 * ss(0.50, 0.68, 0.6 * noise(p, 6, 23) + 0.4 * mid))
    c = mix(c, (96, 92, 86), 0.34 * np.clip(n[:, 1], 0, 1) * ss(0.52, 0.75, 0.5 * mid + 0.5 * fine) * ao)
    return c
