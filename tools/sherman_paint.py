"""What is painted where on the Sherman (tools/build_sherman.py): its three paints, stars and numbers, the skin of the castings, welds, crates and cans, dust, wear, soot.

Places are in metres in the game's axes (x right, y up, z ahead), in the tank or about a wheel's axle. Colours are 0 to 255. The markings are those of the game's own Shermans.
The game has no light of its own for gloss or dirt, so all of it is in the texture; `keep` gets relief and highlights for OpenHD2's maps, as in tiger_paint.py. What a wheel needs (heads) is that of tiger_paint.py.
"""
import numpy as np

import sherman_parts as plan
import sherman_source as shape
from jeep_paint import Look, askew, mix, star, writing
from surf import ss
from tiger_paint import BASE as TIGER
from tiger_paint import heads, shining

# Normandy, Burma: olive drab
EUROPE = Look(paint=(80, 82, 56), under=(78, 58, 44), light=(122, 122, 90), dark=(42, 43, 29), dust=(120.0, 106, 80), dusty=0.65, white=0.0, number='6', ink=(196, 194, 180), marks=0.92, lens=(172, 174, 164))
# Tunisia and Sicily: earth brown over the olive drab, which shows wherever it is worn
AFRICA = Look(paint=(134, 109, 77), under=(76, 76, 52), light=(172, 147, 110), dark=(80, 62, 41), dust=(158.0, 134, 98), dusty=0.90, white=0.0, number='9', ink=(190, 184, 166), marks=0.72, lens=(166, 164, 150))
# The Ardennes: whitewash over the olive drab; the stars were left out
WINTER = Look(**{**EUROPE.__dict__, 'white': 1.0, 'dust': (100.0, 91, 76), 'dusty': 0.55, 'marks': 0.85})
BASE = dict(TIGER, Track=(62, 58, 54), Canvas=(112, 104, 76), Muffler=(94, 62, 44), Rope=(142, 120, 82), Red=(118, 20, 16), Wood=(126, 98, 62))
DOWN = shape.DOWN / 1e3                                 # the shape's heights are above the ground, those here the model's
AXIS, ROOF = shape.AXIS / 1e3, shape.ROOF / 1e3 - DOWN
TURRET = ('vez', 'Cylinder04', 'predek', 'BARREL02_00', 'Mesh01')
WHEELS = ('ROA', 'SPR', 'IDL')
BOGIES = tuple('Box%02d' % i for i in range(5, 11)) + tuple('Rectangle%d' % i for i in (88, 95, 96, 97, 98, 99))
CAST = ('cast', 'nose', 'housings', 'shield', 'collar', 'mgframe', 'mgcast', 'ears', 'brackets', 'ribs', 'arms', 'levers', 'fillers', 'drives', 'idlerarms')


def turning(p, n, frame, piece, ao):
    """The turret's shadow on the deck as a round one: the turret turns, its outline must not stay behind in the paint."""
    deck = ~np.isin(frame, TURRET + WHEELS) & np.isin(piece, ('cast', 'cover', 'hatchrims', 'lids')) & (n[:, 1] > 0.6) & (p[:, 1] > ROOF - 0.20)
    r = np.hypot(p[:, 0], p[:, 2] - AXIS)
    ao = np.where(deck & (r < 1.9), np.maximum(ao, 0.70), ao)
    return np.where(deck & (r < 1.14), 0.24 + 0.68 * ss(0.86, 1.12, r), ao)


def painted(p, n, ids, names, ao, d, noise, letters, look, keep=None):
    noise = askew(noise)
    make = {id(EUROPE): '', id(AFRICA): 'africa', id(WINTER): 'winter'}[id(look)]
    part = np.array([x[0] for x in names])[ids].astype(str)
    kind = np.array([x[1] for x in names])[ids]
    split = np.char.partition(part, '__')
    frame, piece = split[:, 0], split[:, 2]
    ao = turning(p, n, frame, piece, ao)
    wheel, turret, bogie = np.isin(frame, WHEELS), np.isin(frame, TURRET), np.isin(frame, BOGIES)
    level = np.array([v[2] for v in names])[ids]
    x, y, z = p.T
    mm = d * 1e3
    big, mid, fine, grit = noise(p, 3, 0), noise(p, 17, 1), noise(p, 90, 2), noise(p, 420, 3)
    run = noise(p * (1, 0.07, 1), 52, 4)                       # what rain leaves on standing plates
    base = dict(BASE, Paint=look.paint, Wheel=look.paint, Lens=look.lens)
    c = np.zeros((len(p), 3))
    relief, slot, worn_, metal, soot, there = (np.zeros(len(p)) for _ in range(6))      # metres; dark openings, rubbed and bare places, soot, whitewash: 0 to 1
    for k, v in base.items():
        c[kind == k] = v
    r = np.hypot(y, z)
    disc = (part == 'ROA__far') & (np.abs(n[:, 0]) > 0.7) & (r < 0.205)                       # one piece far off: its disc is paint
    kind = np.where(disc, 'Wheel', kind)
    c[disc] = look.paint
    if make == 'africa':                                       # the cans came olive drab
        k = np.isin(piece, ('cans', 'cancaps'))
        c[k] = EUROPE.paint
    P = np.isin(kind, ('Paint', 'Wheel'))
    up = np.clip(n[:, 1], 0, 1)

    # ---- the paint: patches; the skin of the castings
    c[P] = (c * (0.90 + 0.12 * big + 0.10 * mid)[:, None])[P]
    k = P & np.isin(piece, CAST)
    lumps, grains, pits = noise(p, 46, 50), noise(p, 130, 51), noise(p, 60, 52)
    skin = 0.5 * lumps + 0.3 * grains + 0.2 * grit
    c[k] = (c * (1 + 0.42 * (skin - 0.5))[:, None])[k]
    c[k] = mix(c, look.dark, 0.35 * ss(0.36, 0.26, pits))[k]                                  # small hollows in it
    relief += k * (0.0024 * lumps + 0.0006 * grains - 0.0008 * ss(0.56, 0.14, pits))          # (softer than in the colours: under whitewash sharp ones show as rings)
    if make == 'africa':                                       # sprayed on by the crew: thin here and there
        thin = ss(0.62, 0.74, 0.6 * noise(p, 2.0, 63) + 0.4 * mid) * np.where(np.isin(piece, ('cans', 'cancaps')), 0, 1)
        c[P] = mix(c, np.array(EUROPE.paint, float) * 1.08, 0.45 * thin)[P]

    # ---- stars, numbers, the red triangle of the game's tanks
    worn = look.marks * (1 - 0.60 * ss(0.52, 0.75, 0.6 * mid + 0.4 * fine))
    hole = np.zeros(len(p))                                    # what the whitewash leaves out

    def on(k, mask, tone):
        k = np.flatnonzero(k)
        c[k] = mix(c[k], tone, worn[k] * mask[k])

    def write(k, text, u, v, tall, tone, high=0.0):            # (high: cast with the plate, metres)
        k = np.flatnonzero(k)
        if len(k):
            im = letters(text)
            wide = tall * im.shape[1] / im.shape[0]
            on_ = writing(im, u[k] + wide / 2, v[k] + tall / 2, wide, tall)
            c[k] = mix(c[k], tone, worn[k] * on_)
            relief[k] += high * on_
    ink = look.ink
    k, u, v = (part == 'telo__nose') & (n[:, 2] > 0.3), x, y - 0.815                            # the nose
    e = np.hypot(u, v)
    ring = (np.abs(e - 0.205) < 0.017) & (np.abs((np.arctan2(u, v) + np.pi / 5) % (2 * np.pi / 5) - np.pi / 5) > 0.10)
    on(k, (star(u, v, 0.180) | ring).astype(float), ink)
    hole = np.where(k, np.maximum(hole, ss(0.260, 0.225, e)), hole)
    if not look.white:
        for s in (-1, 1):
            write(k & (x * s > 0.33), look.number, (x - s * 0.425) * -1, y - 0.905, 0.125, ink)
    wall = np.isin(piece, ('cast',)) & turret & (np.abs(n[:, 0]) > 0.5)                         # the turret
    u, v = (z + 0.100) * np.sign(x), y - 2.235
    on(wall, star(u, v, 0.185).astype(float), ink)
    hole = np.where(wall, np.maximum(hole, ss(0.235, 0.200, np.hypot(u, v))), hole)
    if not look.white:
        write(wall, 'USA  W-60983', u, y - 1.980, 0.070, ink)
        k = (piece == 'applique') & (np.abs(n[:, 0]) > 0.7) & (z > 0.2)                          # the plates on the sides
        u, v = (z - 0.660) * np.sign(x), y - 1.405
        e = np.maximum.reduce([-(v + 0.115), 0.866 * np.abs(u) + 0.5 * v - 0.115])             # (a triangle, a corner up)
        on(k, (np.abs(e) < 0.013).astype(float), (134, 34, 28))
        write(k, look.number, u, v + 0.022, 0.135, ink)
        write(k, 'W-60983', u, y - 1.218, 0.062, ink)
        k = (part == 'telo__cast') & (n[:, 2] < -0.4)                                          # behind
        on(k, star(x - 0.860, y - 1.330, 0.095).astype(float), ink)
        write(k & (x < -0.3), look.number, x + 0.830, y - 1.290, 0.100, ink)
    write((part == 'telo__nose') & (n[:, 1] > 0.3) & (x > 0.31), 'E4151', -(x - 0.425), y - 1.035, 0.042, look.light, 0.0020)       # the foundry's numbers, raised
    write(wall & (x < 0), 'D 50878', -(z + 0.330), y - 2.420, 0.055, look.light, 0.0020)

    # ---- whitewash
    if look.white:
        there = ss(0.76, 0.56, 0.5 * noise(p, 2.2, 62) + 0.3 * mid + 0.2 * fine + 0.10 * ss(14, 0, mm) + 0.10 * (run - 0.5) * ss(0.60, 0.30, np.abs(n[:, 1])))
        there *= np.where(wheel | bogie, 0.55, 1 - 0.20 * ss(0.70, 1.0, n[:, 1])) * np.where(np.isin(frame, ('BARREL02_00',)), 0.85, 1.0) * (1 - 0.88 * hole)
        there *= np.where(np.isin(piece, ('lid', 'lids', 'hatchring', 'hatchrims', 'deckdoors', 'grille', 'slats')), 0.55, 1.0)
        q = np.array((236.0, 236, 228)) * (0.88 + 0.12 * mid + 0.10 * fine)[:, None] * (1 + 0.16 * (skin - 0.5) * np.isin(piece, CAST))[:, None]
        c = np.where(P[:, None], mix(c, q, 0.90 * there), c)

    sky = up ** 1.6 * (0.75 + 0.5 * big)
    c[P] = mix(c, look.light, 0.20 * sky)[P]
    steep = ss(0.60, 0.30, np.abs(n[:, 1])) * ~wheel * np.where(bogie, 0.5, 1.0)
    c[P] = mix(c, look.dark, 0.34 * ss(0.56, 0.86, run) * steep)[P]
    c[P] = mix(c, look.light, 0.18 * ss(0.60, 0.85, noise(p * (1, 0.10, 1), 34, 5)) * steep)[P]

    # ---- the engine's gratings: near, the bars stand on a dark ground; farther off they are painted
    k = (piece == 'grille') & (n[:, 1] > 0.6)
    bar = np.abs((x * 1e3 + 28.5) % 57 - 28.5) < 11
    c[k] = mix(c, (18, 18, 16), np.where(level == 0, 0.86, np.where(bar, 0.15, 0.80)))[k]
    slot += k * 0.9
    k = np.isin(piece, ('lampslit', 'rearslit'))
    c[k] = (30, 29, 26)
    slot += k
    # ---- what the crew carries
    k = np.isin(piece, ('crates', 'crateboards'))
    if k.any():
        grain, gap = noise(p * (0.10, 1, 1) + 3, 150, 8), ss(0.0045, 0.0015, np.abs((y + 0.004) % 0.086 - 0.043))
        c[k] = (c * (0.86 + 0.24 * grain)[:, None])[k]
        c[k] = mix(c, (58, 44, 28), 0.75 * gap)[k]        # (the joints of its boards)
        relief += k * (0.0009 * grain - 0.0030 * gap)
        for i, (x_, z_, w, deep, h) in enumerate(plan.CRATES[make]):
            y_ = float(shape.deck(0, z_)[0][1]) / 1e3 - DOWN + h / 2e3
            q = k & (np.abs(x - x_ / 1e3) < w / 2e3) & (np.abs(n[:, 2]) > 0.7)
            write(q, ('75 MM GUN', 'RATIONS')[i % 2], (x - x_ / 1e3) * -np.sign(n[:, 2]), y - y_ + 0.012, 0.042, (38, 32, 24))
    k = piece == 'cans'                                       # the cross pressed into a jerry can
    if k.any():
        u, v = np.min([np.abs(x - x_ / 1e3) for x_ in plan.CANS], 0) / 0.165, np.abs(y - (float(shape.deck(0, plan.CAN_Z)[0][1]) / 1e3 - DOWN + 0.178)) / 0.130
        e = np.where(np.maximum(u, v) < 1.05, np.minimum(np.abs(u - v), np.abs(np.maximum(u, v) - 1)) * 0.13, 9)
        k &= np.abs(n[:, 2]) > 0.7
        c[k] = mix(c, np.array(EUROPE.dark, float) * 0.7, 0.60 * ss(0.011, 0.003, e))[k]
        relief -= k * 0.0024 * ss(0.011, 0.003, e)
    k = kind == 'Canvas'                                      # a rolled sheet: folds along it
    fold = noise(p * (0.10, 1, 1) + 5, 60, 8)
    c[k] = (c * (0.70 + 0.48 * fold + 0.10 * (fine - 0.5))[:, None])[k]
    relief += k * 0.0030 * fold
    k = kind == 'Rope'                                        # its strands
    strand = np.sin((x + y * 1.3 - z) * 2 * np.pi / 0.017)
    c[k] = (c * (0.72 + 0.30 * strand + 0.25 * fine)[:, None])[k]
    relief += k * 0.0005 * strand

    # ---- wear: edges rubbed light, then through to what is beneath, bare steel at the sharpest
    rub = ss(8.0, 1.0, mm) * ss(0.28, 0.7, 0.6 * mid + 0.4 * fine)
    c[P] = mix(c, look.light, (0.40 if not look.white else 0.15) * rub)[P]
    chip = ss(0.60, 0.68, 0.40 * mid + 0.35 * fine + 0.25 * grit + 0.13 * ss(6, 0.6, mm)) * ss(9, 1.5, mm) * (0.15 + 0.85 * ss(0.42, 0.62, big))
    c[P] = mix(c, look.under, 0.70 * chip)[P]
    spot = ss(0.70, 0.76, 0.5 * mid + 0.35 * fine + 0.15 * grit) * (0.35 + 0.65 * up)
    c[P] = mix(c, look.under, 0.45 * spot)[P]
    relief -= P * 0.0011 * np.clip(chip + spot, 0, 1)
    worn_ += P * np.clip(chip + spot, 0, 1)
    trod = P & (n[:, 1] > 0.8) & (np.isin(piece, ('lid', 'lids', 'cover', 'fender', 'hatchring')) | (part == 'telo__cast'))
    c[trod] = mix(c, np.array(look.dark, float) * 1.25, 0.30 * ss(0.48, 0.72, 0.5 * mid + 0.5 * fine))[trod]
    k = kind == 'Steel'
    c[k] = (c * (0.86 + 0.16 * mid + 0.10 * fine)[:, None])[k]
    c[k] = mix(c, (112, 111, 108), 0.5 * ss(4.5, 0.4, mm) * ss(0.25, 0.6, mid))[k]
    metal += k * 0.6 * ss(4.5, 0.4, mm) * ss(0.25, 0.6, mid)
    c[k] = mix(c, (96, 66, 46), 0.35 * ss(0.55, 0.75, 0.5 * mid + 0.5 * fine))[k]
    k = np.isin(piece, ('cable', 'cableeyes'))                # twisted wire
    strand = np.sin(z * 2 * np.pi / 0.038 + (x - y) * 90)
    c[k] = (c * (0.80 + 0.34 * strand)[:, None])[k]
    relief += k * 0.0012 * strand
    k = kind == 'Track'
    c[k] = mix(mix(c, (84, 70, 58), 0.30 * ss(0.4, 0.7, 0.6 * mid + 0.4 * fine)), (108, 104, 97), 0.35 * ss(5, 0.6, mm) * ss(0.3, 0.6, mid))[k]
    metal += k * 0.5 * ss(5, 0.6, mm) * ss(0.3, 0.6, mid)
    relief += np.isin(kind, ('Track', 'Muffler')) * 0.0010 * (fine - 0.5)
    k = np.isin(piece, ('handles', 'hammer', 'log'))
    grain = noise(p * (1, 1, 0.12) + 3, 220, 8)
    c[k] = (c * (0.72 + 0.45 * grain)[:, None])[k]
    relief += k * 0.0005 * grain
    k = kind == 'Muffler'
    if k.any():
        c[k] = mix(mix(c, (116, 82, 60), 0.5 * ss(0.4, 0.7, 0.6 * mid + 0.4 * fine)), (40, 37, 35), 0.65 * ss(0.40, 0.70, noise(p, 7, 9)))[k]
    k = kind == 'Lens'
    c[k] = (c * (0.75 + 0.18 * np.sin(x * 700))[:, None])[k]
    relief += k * ~np.isin(piece, ('periscopeglass', 'scopeglass')) * 0.0005 * np.sin(x * 700)
    k = np.isin(piece, ('periscopeglass', 'scopeglass'))
    c[k] = (np.array((44.0, 52, 54)) * (0.7 + 0.7 * mid)[:, None])[k]

    # ---- the wheels
    pit = np.array((18.0, 18, 16))
    W = kind == 'Wheel'
    out = np.abs(n[:, 0]) > 0.6
    if wheel.any():
        a = np.arctan2(z, y)
        s_ = 2 * np.pi / 5
        k = W & out & (frame == 'ROA') & (level > 1)          # far off the wheel is one piece: five openings between its spokes, painted
        c[k] = mix(c, pit, 0.90 * ss(0.176, 0.168, r) * ss(0.066, 0.074, r) * ss(0.020, 0.028, r * np.abs((a - 0.2 + s_ / 2) % s_ - s_ / 2)))[k]
        s_ = np.pi / 3
        k = W & out & (frame == 'IDL') & (level > 0)          # and the idler has six ribs
        c[k] = mix(c, look.light, 0.55 * ss(0.235, 0.225, r) * ss(0.085, 0.095, r) * ss(0.017, 0.011, r * np.abs((a - 0.2 + s_ / 2) % s_ - s_ / 2)))[k]
        c[k] = mix(c, np.array(look.dark, float) * 0.6, 0.6 * ss(0.016, 0.004, np.abs(r - 0.240)))[k]
        for f_, rings in (('ROA', ((0.052, 5, 0.0090),)), ('SPR', ((0.146, 9, 0.0190), (0.240, 13, 0.0140))), ('IDL', ((0.072, 6, 0.0090),))):
            for i, (r_, many, size) in enumerate(rings):
                c = heads(c, y, z, r_, many, size, look, W & out & (frame == f_) & (level > 0), 0.12 * i)
        k = kind == 'Rubber'
        c[k] = mix(c, (92, 84, 72), 0.45 * ss(0.3, 0.7, 0.5 * mid + 0.5 * big))[k]
        relief += k * 0.0010 * (fine - 0.5)
        k = (frame == 'SPR') & (r > 0.318)                    # the teeth: the links polish them
        c[k] = mix(c, (128, 122, 112), 0.65 * ss(0.2, 0.5, mid))[k]
        metal += k * ss(0.2, 0.5, mid)
        k = (frame == 'IDL') & ~out & (r > 0.27) & (level < 2)
        c[k] = mix(c, (112, 106, 97), 0.55 * ss(0.2, 0.55, mid))[k]
        metal += k * 0.8 * ss(0.2, 0.55, mid)

    # ---- soot, oil
    x_, y_, z_ = (v / 1e3 for v in plan.PIPES)
    foot = np.sqrt((np.abs(x) - x_) ** 2 + (y - y_ + DOWN) ** 2 + (z - z_) ** 2)
    k = ~turret & ~wheel
    c[k] = mix(c, (32, 30, 27), 0.62 * ss(0.42, 0.08, foot) * (0.5 + 0.7 * mid))[k]
    soot += k * ss(0.42, 0.08, foot)
    k = frame == 'BARREL02_00'
    if k.any():
        c[k] = mix(c, (26, 25, 24), 0.55 * ss(z[k].max() - 0.26, z[k].max() - 0.02, z) * (0.6 + 0.5 * mid))[k]
        soot += k * 0.8 * ss(z[k].max() - 0.26, z[k].max() - 0.02, z)
    oil = (n[:, 1] > 0.8) & ~turret & (z < -1.0) & ~wheel & P
    wet = oil * ss(0.50, 0.85, 0.6 * noise(p, 5, 12) + 0.4 * mid)
    c[oil] = mix(c, (42, 37, 28), 0.36 * wet)[oil]

    # ---- dust and mud: thrown up by the tracks, lying on what is flat
    dust = np.array(look.dust, float)
    low = np.where(wheel, 0.62, ss(1.30, 0.50, y))
    much = np.where(turret, 0.45, 1.0) * np.where(np.isin(kind, ('Lens', 'Dark', 'Red')), 0.35, 1.0)
    amount = (0.05 + 0.52 * low * ss(0.10, 0.75, 0.5 * big + 0.5 * mid) + 0.20 * up * ss(0.30, 0.75, mid)) * much * look.dusty
    amount += 0.20 * look.dusty * (np.isin(piece, ('fender', 'strip', 'fenderlip')) | bogie) * ss(0.3, 0.7, mid)
    splash = ss(0.58, 0.72, 0.5 * noise(p, 36, 11) + 0.5 * fine) * low * much
    dusty = np.clip(amount + 0.30 * splash, 0, 0.88) * (0.5 + 0.5 * np.clip(ao, 0, 1))
    c = mix(c, dust * (0.86 + 0.25 * fine[:, None]), dusty)
    relief += np.where(wheel, 0.0004, 0.0012) * splash * fine
    under = ~turret & ~wheel & (n[:, 1] < -0.5)
    c = mix(c, (54, 47, 36), 0.55 * under)
    # ---- grime in the corners, light from above
    c = mix(c, np.array(look.dark, float) * 0.45, 0.50 * ss(0.55, 0.10, ao))
    c *= ((0.34 + 0.66 * ao ** 1.05) * (0.95 + 0.13 * n[:, 1]))[:, None]
    if keep is not None:
        shining(keep, p, kind, ao, noise, mid, fine, relief, np.zeros(len(p)), rub=rub, worn=worn_, metal=metal, soot=soot, there=there, slot=slot, wet=wet, dusty=dusty, under=under,
                skin=np.where(wheel, 0.35, np.where(np.isin(piece, CAST), 0.5, 1.0)))      # (wheels are pressed, and smooth; the castings have a skin of their own)
    return c


def burnt(p, n, ids, names, ao, d, noise, letters, look, keep=None):
    """The same after the fire: soot, bare rust, ash on top."""
    c = painted(p, n, ids, names, ao, d, noise, letters, look)
    noise = askew(noise)
    kind = np.array([x[1] for x in names])[ids]
    big, mid, fine = noise(p, 2.6, 20), noise(p, 13, 21), noise(p, 80, 22)
    soft = 0.5 * big + 0.3 * mid + 0.2 * fine
    c = c * 0.45
    rust = np.stack((92 + 30 * fine, 52 + 18 * fine, 30 + 8 * fine), 1) * (0.35 + 0.65 * ao)[:, None]
    metal = ~np.isin(kind, ('Canvas', 'Rubber', 'Wood', 'Rope'))
    c = mix(c, rust * 0.80, np.where(metal, 0.66 * ss(0.42, 0.64, soft), 0.10))
    c = mix(c, (15, 14, 13), 0.75 * ss(0.50, 0.68, 0.6 * noise(p, 4, 23) + 0.4 * mid))
    return mix(c, (96, 92, 86), 0.34 * np.clip(n[:, 1], 0, 1) * ss(0.52, 0.75, 0.5 * mid + 0.5 * fine) * ao)
