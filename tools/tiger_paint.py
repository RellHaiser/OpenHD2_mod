"""What is painted where on the Tiger (tools/build_tiger_e.py): its three paints, Zimmerit, crosses and numbers, welds and bolts, gratings, dust, wear, soot.

Places are in metres in the game's axes (x right, y up, z ahead), in the tank or about a wheel's axle. Colours are 0 to 255.
The game has no light of its own for gloss or dirt, so all of it is in the texture. OpenHD2 can take relief and highlights from maps as well: `keep` gets, for every
texel, the relief in metres, the highlight's colour and its gloss, by the same lines that draw the colours, so that the two never disagree.
"""
import numpy as np

import tiger_parts as plan
import tiger_source as shape
from jeep_paint import Look, askew, lines, mix, spots, writing
from sdkfz222_paint import cross
from surf import ss
from surface_maps import gloss_of

# Tunisia: a brown sand over the red primer. Its number is red with a white edge.
AFRICA = Look(paint=(143, 119, 80), camo=(), under=(88, 62, 50), light=(182, 158, 116), dark=(92, 72, 46), dust=(160.0, 136, 97), dusty=0.95, zimmerit=0.0, white=0.0,
              number='142', ink=(142, 34, 28), edge=(200, 194, 176), lens=(168, 168, 156))
# Dark yellow, on which the crews sprayed red-brown and olive green; Zimmerit against magnetic mines on what stands upright.
EUROPE = Look(paint=(138, 123, 85), camo=((92, 60, 44), (78, 84, 55)), under=(86, 62, 50), light=(172, 158, 116), dark=(80, 70, 47), dust=(126.0, 110, 82), dusty=0.75,
              zimmerit=1.0, white=0.0, number='231', ink=(26, 26, 27), edge=(200, 196, 182), lens=(120, 112, 84))
# The same under whitewash, which rain, boots and hands take off again.
WINTER = Look(**{**EUROPE.__dict__, 'white': 1.0, 'number': '323', 'ink': (138, 32, 28), 'edge': None, 'dust': (104.0, 92, 72), 'dusty': 0.6})
BASE = {'Rubber': (47, 45, 43), 'Steel': (60, 60, 60), 'Wood': (118, 88, 56), 'Dark': (20, 20, 20), 'Track': (74, 58, 46), 'Muffler': (104, 66, 44), 'Canvas': (104, 94, 70)}
AXIS, ROOF, TOP = shape.AXIS / 1e3, shape.ROOF / 1e3, shape.TOP / 1e3
TURRET = ('vez', 'Cylinder05', 'Barr01', 'BARREL02_00')
WHEELS = ('WHO', 'WHI', 'SPR', 'IDL')


def turning(p, n, frame, piece, ao):
    """The turret's shadow on the deck as a round one: the turret turns, its outline must not stay behind in the paint."""
    deck = ~np.isin(frame, TURRET + WHEELS) & (n[:, 1] > 0.6) & (p[:, 1] > ROOF - 0.03)
    r = np.hypot(p[:, 0], p[:, 2] - AXIS)
    plain = deck & np.isin(piece, ('upper', 'enginehatch', 'gridframes', 'intakes', 'outlets', 'roofstrips', 'vanes'))
    ao = np.where(plain & (r < 1.7), np.maximum(ao, 0.72), ao)
    return np.where(plain & (r < 1.25), 0.20 + 0.72 * ss(0.96, 1.22, r), ao)


def round_wall(p):
    """The way along the turret's wall, ahead of the place beside its axis (m)."""
    r, t0 = shape.R / 1e3, float(np.arctan2(shape.SIDEWAY[0], shape.SIDEWAY[2]))
    ahead, across = p[:, 2] - AXIS, np.abs(p[:, 0])
    t = np.arctan2(across, ahead)
    return np.where(t > t0, r * (np.pi / 2 - t), r * (np.pi / 2 - t0) + (ahead - r * np.cos(t0)) / np.sin(t0))


def bolt_places():
    """What is no shape any more on the far levels."""
    q = []
    for a in np.arange(14) * 2 * np.pi / 14:             # round the engine's hatch
        x, z = 0.565 * np.sign(np.sin(a)) * abs(np.sin(a)) ** 0.45, -2.535 + 0.570 * np.sign(np.cos(a)) * abs(np.cos(a)) ** 0.45
        q.append((x, ROOF, z))
    x0, x1 = (v / 1e3 for v in plan.GRID_X)
    for s in (-1, 1):
        for z0, z1 in plan.GRIDS:
            q += [(s * x, ROOF + 0.012, z / 1e3 + d) for x in np.linspace(x0 + 0.022, x1 - 0.022, 6) for z, d in ((z0, 0.020), (z1, -0.020))]
        q += [(s * x, ROOF, z) for x in np.arange(0.12, 1.45, 0.19) for z in (0.55, -1.86)]
        q += [(s * 1.44, ROOF, z) for z in np.arange(0.62, 1.60, 0.16)]
    for v in (1.70, 1.46):                               # on the rear plate
        q += [(s * u, v, (shape.TAIL[0] - (v * 1e3 - shape.TAIL[1]) * shape.tan(9)) / 1e3) for s in (-1, 1) for u in (0.90, 1.18, 1.44)]
    c = plan.CUPOLA[0] / 1e3, AXIS + plan.CUPOLA[1] / 1e3
    q += [(c[0] + 0.475 * np.sin(a), TOP, c[1] + 0.475 * np.cos(a)) for a in np.arange(16) * np.pi / 8]
    q += [(s * (shape.WIDE + 8) / 1e3, 1.396, z / 1e3) for s in (-1, 1) for z in np.arange(-3500, 1600, 283)]
    return np.array(q)


def seam(c, way, look, mid):
    """A weld or a joint `way` metres off: a dark line, a lighter bead beside it."""
    c = mix(c, look.light, 0.30 * ss(0.016, 0.006, way) * ss(0.2, 0.6, mid))
    return mix(c, np.array(look.dark, float) * 0.5, 0.75 * ss(0.0062, 0.0022, way))


def joint(way):
    """The relief of a seam, in metres."""
    return 0.0012 * ss(0.016, 0.006, way) - 0.0032 * ss(0.0062, 0.0022, way)


def heads(c, y, z, r_, n, size, look, on, start=0.0):
    """n bolts on a circle about a wheel's axle."""
    a = np.arctan2(y, z) - start
    a = (a + np.pi / n) % (2 * np.pi / n) - np.pi / n
    r = np.hypot(y, z)
    e = np.hypot(r * np.cos(a) - r_, r * np.sin(a)) / size
    k = on & (e < 1.7)
    c[k] = mix(c, np.array(look.dark, float) * 0.5, 0.7 * ss(1.65, 1.1, e))[k]
    k = on & (e < 1.0)
    c[k] = mix(c, look.light, 0.55 * ss(1.0, 0.7, e))[k]
    return c


def shining(keep, p, kind, ao, noise, mid, fine, relief, cast, rub, worn, metal, soot, there, slot, wet, dusty, under, skin=1.0):
    """Fills `keep` for the normal and the specular map. `relief` in metres; `cast`: where the skin is rougher than rolled plate, `skin`: how uneven the rest is; all the others
    say where something is, 0 to 1: rubbed edges, primer, bare steel, soot, whitewash, dark openings, oil, dust, the hull's underside."""
    P = np.isin(kind, ('Paint', 'Wheel'))
    light, rough = np.full(len(p), 0.10), np.full(len(p), 0.75)
    for k_, l, r_ in (('Paint', 0.12, 0.68), ('Wheel', 0.12, 0.70), ('Track', 0.24, 0.52), ('Muffler', 0.07, 0.85), ('Steel', 0.32, 0.46), ('Dark', 0.05, 0.80), ('Rubber', 0.07, 0.72), ('Lens', 0.60, 0.20),
                      ('Wood', 0.08, 0.66), ('Canvas', 0.05, 0.85)):
        light[kind == k_], rough[kind == k_] = l, r_
    light = np.where(P, light * (0.75 + 0.5 * mid) + 0.10 * rub, light * (0.80 + 0.4 * mid))
    light *= (1 - 0.65 * np.clip(worn, 0, 1)) * (1 - 0.8 * np.clip(soot, 0, 1)) * (1 - 0.35 * there * P)       # (primer, soot and whitewash are dull)
    light += (0.50 - light) * 0.85 * np.clip(metal, 0, 1) + (0.30 - light) * 0.6 * wet
    rough += 0.14 * (fine - 0.5) - 0.12 * rub * P + 0.14 * np.clip(worn, 0, 1) + 0.10 * there * P - 0.18 * np.clip(metal, 0, 1) - 0.25 * wet
    light *= (1 - 0.85 * np.clip(dusty * 1.3, 0, 1)) * (1 - 0.95 * slot) * np.clip(ao, 0, 1) ** 0.8 * (1 - 0.55 * under)
    rough += 0.25 * dusty
    # A texel is 4 to 6 mm on the plates: what shall tilt it by some degrees has to be deeper than on the real tank.
    relief = relief + P * skin * (0.0016 * noise(p, 14, 63) + 0.0008 * noise(p, 40, 64)) + cast * (0.0018 * noise(p, 38, 61) + 0.0008 * noise(p, 90, 62))
    keep['light'], keep['gloss'], keep['relief'] = np.repeat(light[:, None], 3, 1), gloss_of(rough), relief


def painted(p, n, ids, names, ao, d, noise, letters, look, keep=None):
    noise = askew(noise)
    part = np.array([x[0] for x in names])[ids].astype(str)
    kind = np.array([x[1] for x in names])[ids]
    split = np.char.partition(part, '__')
    frame, piece = split[:, 0], split[:, 2]
    ao = turning(p, n, frame, piece, ao)
    wheel = np.isin(frame, WHEELS)
    turret = np.isin(frame, TURRET)
    x, y, z = p.T
    mm = d * 1e3
    level = np.array([v[2] for v in names])[ids]
    # (the front and the rear plate end in pieces of their own, with the teeth in them: that joint is none)
    mm = np.where(np.isin(piece, ('frontplate', 'rearplate')) & (np.abs(np.abs(x) - (shape.WIDE - 62) / 1e3) < 0.012), 25.0, mm)
    big, mid, fine, grit = noise(p, 3, 0), noise(p, 17, 1), noise(p, 90, 2), noise(p, 420, 3)
    run = noise(p * (1, 0.07, 1), 52, 4)                       # what rain leaves on standing plates
    base = dict(BASE, Paint=look.paint, Wheel=look.paint, Lens=look.lens)
    c = np.zeros((len(p), 3))
    relief, slot, worn_, metal, soot, there = (np.zeros(len(p)) for _ in range(6))      # metres; dark openings, rubbed and bare places, soot, whitewash: 0 to 1
    for k, v in base.items():
        c[kind == k] = v
    disc = np.isin(part, ('WHO__middle', 'telo__lastwheel')) & (np.abs(n[:, 0]) > 0.7)       # one piece far off: its disc is paint
    disc &= np.hypot(y - np.where(wheel, 0, shape.EIGHTH[0] / 1e3), z - np.where(wheel, 0, shape.EIGHTH[1] / 1e3)) < 0.372
    kind = np.where(disc, 'Wheel', kind)
    c[disc] = look.paint
    P = np.isin(kind, ('Paint', 'Wheel'))
    up = np.clip(n[:, 1], 0, 1)
    flat, side = n[:, 1] > 0.9, np.abs(n[:, 1]) < 0.45

    # ---- the paint: patches, camouflage with soft edges
    c[P] = (c * (0.90 + 0.12 * big + 0.10 * mid)[:, None])[P]
    shift = np.where(wheel, 7.0, 0.0)[:, None]
    for i, tone in enumerate(look.camo):
        f = noise(p * (0.8, 0.60, 1.25) + shift + 13.1 * i, 1.05, 40 + i) + 0.14 * (noise(p, 5, 44 + i) - 0.5) + 0.05 * (fine - 0.5)
        k = ss(0.545, 0.600, f) * np.where(kind == 'Wheel', 0.35, 1.0)
        c = np.where(P[:, None], mix(c, np.array(tone, float) * (0.92 + 0.16 * mid)[:, None], 0.92 * k), c)

    # ---- Zimmerit: a paste drawn with a comb, in short strokes side by side; it breaks off in pieces
    if look.zimmerit:
        k = np.isin(part, ('telo__sides', 'telo__frontplate', 'telo__rearplate', 'vez__walls')) & side | (part == 'telo__tub') & side & (np.abs(n[:, 2]) > 0.4) | (part == 'Barr01__plate') & (n[:, 2] > 0.7)
        along = np.where(np.abs(n[:, 0]) > np.abs(n[:, 2]), z, x)
        w = along + 0.02 * (noise(p, 6, 60) - 0.5)
        stroke = np.floor(w / 0.115)
        edge = np.abs(w / 0.115 - stroke - 0.5) * 2
        turn = 2 * np.pi * (y / 0.0285 + 0.37 * (stroke % 3) + 0.35 * (mid - 0.5))
        wave = np.sin(turn) + 0.30 * np.sin(2 * turn + 0.8)          # (steep above, flat below: the comb was drawn upwards)
        gone = ss(0.655, 0.675, 0.6 * noise(p, 2.6, 61) + 0.25 * mid + 0.15 * fine + 0.05 * ss(20, 0, mm))
        lit = (0.18 * wave - 0.20 * ss(0.90, 0.99, edge)) * (0.7 + 0.5 * fine) + 0.05 * np.sin(stroke * 2.4)
        q = c * (1 + lit)[:, None]
        q = mix(q, np.array(look.under, float) * 1.12, 0.62 * gone)
        q = mix(q, np.array(look.dark, float) * 0.5, 0.6 * ss(0.30, 0.5, gone) * ss(0.75, 0.5, gone))
        c[k] = q[k]
        # a ridge is bright on its upper side: this is the height whose slope `wave` is
        relief += k * ((0.0012 * (np.cos(turn) + 0.15 * np.cos(2 * turn + 0.8)) + 0.0030 - 0.0014 * ss(0.90, 0.99, edge)) * (1 - gone) + 0.0005 * (fine - 0.5))
        worn_ += k * 0.6 * gone

    # ---- whitewash
    if look.white:
        there = ss(0.70, 0.50, 0.5 * noise(p, 2.2, 62) + 0.3 * mid + 0.2 * fine + 0.10 * ss(14, 0, mm) + 0.10 * (run - 0.5) * side)
        there *= np.where(wheel, 0.55, np.where(flat, 0.80, 1.0)) * np.where(np.isin(frame, ('BARREL02_00',)), 0.85, 1.0)
        there *= np.where(np.isin(piece, ('hatches', 'lid', 'lidfittings', 'hatchhinges', 'hatchhandles', 'enginehatch')), 0.55, 1.0)
        q = np.array((190.0, 190, 183)) * (0.88 + 0.12 * mid + 0.10 * fine)[:, None]
        c = np.where(P[:, None], mix(c, q, 0.90 * there), c)
        if look.zimmerit:
            c[k] = (c * (1 + 0.6 * lit)[:, None])[k]

    sky = up ** 1.6 * (0.75 + 0.5 * big)
    c[P] = mix(c, look.light, 0.20 * sky)[P]
    steep = ss(0.60, 0.30, np.abs(n[:, 1])) * ~wheel
    c[P] = mix(c, look.dark, 0.36 * ss(0.56, 0.86, run) * steep)[P]
    c[P] = mix(c, look.light, 0.18 * ss(0.60, 0.85, noise(p * (1, 0.10, 1), 34, 5)) * steep)[P]

    # ---- joints and bolts
    k = (part == 'telo__sides') & (np.abs(n[:, 0]) > 0.8) & (level > 1)
    fz = (shape.FOOT[0] - (y * 1e3 - shape.FOOT[1]) * shape.tan(9)) / 1e3
    rz = (shape.TAIL[0] - (y * 1e3 - shape.TAIL[1]) * shape.tan(9)) / 1e3
    way = np.minimum(np.abs(z - fz + 0.104), np.abs(z - rz - 0.084))
    c[k] = seam(c, way, look, mid)[k]
    relief += k * joint(way)
    k = (part == 'telo__upper') & flat
    way = np.minimum.reduce([np.abs(z - 0.50), np.abs(z + 1.86), np.where(z < -1.86, np.abs(np.abs(x) - 0.532), 9)])
    c[k] = seam(c, way, look, mid)[k]
    relief += k * joint(way)
    k = (part == 'vez__walls') & (n[:, 1] > 0.6) & (level > 0)
    way = np.minimum(np.abs(z - AXIS - 0.39), np.abs(z - AXIS - 1.30))
    c[k] = seam(c, way, look, mid)[k]
    relief += k * joint(way)
    k = (part == 'telo__tub') & (n[:, 2] > 0.4)
    way = np.minimum(np.abs(np.abs(x) - 0.88), np.abs(y - 0.664))
    c[k] = seam(c, way, look, mid)[k]
    relief += k * joint(way)
    use = np.isin(part, ('telo__upper', 'telo__gridframes', 'telo__enginehatch', 'telo__intakes', 'telo__outlets', 'telo__rearplate', 'telo__skirtrail', 'vez__walls')) & (level > 0) & ((n[:, 1] > 0.6) | side & ~turret)
    use |= np.char.endswith(part, '__skirt') & side & (level > 0)
    s = np.flatnonzero(use)
    if len(s):
        e = spots(p[s], bolt_places(), 0.03)[0] * 1e3
        c[s] = mix(c[s], np.array(look.dark, float) * 0.45, 0.75 * ss(20, 15, e))
        c[s] = mix(c[s], look.light, 0.50 * ss(13, 9, e))

    s = np.flatnonzero((part == 'telo__sides') & (level > 1))                        # far off the ropes are paint
    if len(s):
        X = -(shape.WIDE - 3) / 1e3
        q = np.array([((X, a_[1] / 1e3, a_[0] / 1e3), (X, b_[1] / 1e3, b_[0] / 1e3)) for a_, b_ in zip(plan.THIN, plan.THIN[1:])])
        c[s] = mix(c[s], (62, 62, 60), 0.8 * ss(0.017, 0.008, lines(p[s], q, 0.03)))
        c[s] = mix(c[s], (58, 58, 56), 0.8 * ((level[s] > 2) & (y[s] > plan.TOP_EDGE / 1e3 - 0.030)))

    # ---- the engine's gratings: slats under a wire mesh
    k = np.isin(piece, ('intakes', 'outlets')) & (n[:, 1] > 0.6)
    if k.any():
        w = (z + 2.696) / 0.0438
        slat = np.abs(w - np.floor(w) - 0.5) * 2
        q = np.where((slat > 0.52)[:, None], (22.0, 21, 19), np.array(look.paint, float) * (0.62 - 0.30 * slat[:, None]))
        wire = np.minimum(np.abs((x * 1e3) % 40 - 20), np.abs((z * 1e3) % 40 - 20))
        q = mix(q, np.array(look.paint, float) * 0.80, 0.42 * ss(4.4, 1.4, wire))
        g0, g1 = (v / 1e3 for v in plan.GRIDS[1])                                    # the rear ones: bars laid like bricks
        row = (z - g0 - 0.044) / ((g1 - g0 - 0.088) / 5)
        u = (np.abs(x) - plan.GRID_X[0] / 1e3 - 0.046) / ((plan.GRID_X[1] - plan.GRID_X[0] - 92) / 6e3) + 0.5 * (np.floor(row) % 2)
        bar = np.minimum(np.abs(row - np.round(row)) * 73, np.abs(u - np.round(u)) * 140)
        q = np.where((piece == 'outlets')[:, None], mix(np.array(look.paint, float) * np.ones_like(q) * 0.82, (22.0, 21, 19), ss(9, 13, bar)), q)
        rim = np.minimum(np.minimum(np.abs(x) - plan.GRID_X[0] / 1e3, plan.GRID_X[1] / 1e3 - np.abs(x)), np.min([np.where((z > a_ / 1e3) & (z < b_ / 1e3), np.minimum(z - a_ / 1e3, b_ / 1e3 - z), 9) for a_, b_ in plan.GRIDS], axis=0))
        q = np.where((rim < 0.044)[:, None], c, q)
        c[k] = mix(q, look.dust, 0.22 * ss(0.4, 0.7, mid))[k]
        inner = k & (rim >= 0.044)
        open_ = np.where(piece == 'outlets', ss(9, 13, bar), ss(0.46, 0.58, slat))
        relief -= inner * 0.009 * open_
        relief += inner * (piece == 'intakes') * 0.004 * ss(4.4, 1.4, wire)
        slot = np.maximum(slot, inner * open_ * (1 - 0.6 * (piece == 'intakes') * ss(4.4, 1.4, wire)))

    # ---- crosses and numbers
    worn = 0.92 - 0.55 * ss(0.52, 0.75, 0.6 * mid + 0.4 * fine)
    q = np.zeros(len(p), int)
    early = not look.zimmerit
    k = (part == 'telo__sides') & (np.abs(n[:, 0]) > 0.8)
    q[k] = cross(z + 0.52, y - 1.565, 0.165)[k]
    k = (part == 'telo__rearplate') & (n[:, 2] < -0.7) & (not early)               # (in Tunisia the air cleaners hang there)
    q[k] = cross(x + 1.09, (y - 1.585), 0.125)[k]
    c = mix(c, (208, 204, 192), worn * (q == 1))
    c = mix(c, (30, 30, 31), worn * (q == 2))
    im = letters(look.number)
    pad = 9
    im = np.pad(im, pad)
    wide_ = im.copy()                                    # its edge
    for _ in range(6):
        wide_ = np.maximum.reduce([wide_] + [np.roll(wide_, s_, ax) for ax in (0, 1) for s_ in (-1, 1)])
    ratio = im.shape[1] / im.shape[0]
    way = round_wall(p)
    for k, u, v, tall in (((part == 'vez__walls') & side & (np.abs(x) > 0.4) & (z > AXIS - 0.75), (way - (0.03 if early else 0.565)) * np.sign(x), y - (2.215 if early else 2.05), 0.44 if early else 0.205),
                          (np.isin(part, ('vez__bin', 'vez__binstraps')) & (n[:, 2] < -0.5), x, y - 2.13, 0.34)):
        s = np.flatnonzero(k)
        wide = tall * ratio
        # (seen from outside: ahead is to the right on the right hand wall, x grows to the right behind)
        for pic, tone in ((wide_, look.edge), (im, look.ink)):
            if tone is not None:
                c[s] = mix(c[s], tone, worn[s] * writing(pic, u[s] + wide / 2, v[s] + tall / 2, wide, tall))

    # ---- wear: edges rubbed light, then through to the primer, bare steel at the sharpest
    rub = ss(8.0, 1.0, mm) * ss(0.28, 0.7, 0.6 * mid + 0.4 * fine)
    c[P] = mix(c, look.light, (0.42 if not look.white else 0.15) * rub)[P]
    chip = ss(0.60, 0.68, 0.40 * mid + 0.35 * fine + 0.25 * grit + 0.13 * ss(6, 0.6, mm)) * ss(9, 1.5, mm) * (0.15 + 0.85 * ss(0.42, 0.62, big))
    c[P] = mix(c, look.under, 0.70 * chip)[P]
    spot = ss(0.70, 0.76, 0.5 * mid + 0.35 * fine + 0.15 * grit) * (0.35 + 0.65 * up)
    c[P] = mix(c, look.under, 0.50 * spot)[P]
    relief -= P * 0.0011 * np.clip(chip + spot, 0, 1)
    worn_ += P * np.clip(chip + spot, 0, 1)
    trod = P & flat & (np.hypot(np.abs(x) - 0.87, z - 1.1) < 0.55) | np.isin(piece, ('lid', 'hatches')) & flat
    c[trod] = mix(c, (92, 86, 76), 0.35 * ss(0.45, 0.7, 0.5 * mid + 0.5 * fine))[trod]
    k = kind == 'Steel'
    c[k] = (c * (0.86 + 0.16 * mid + 0.10 * fine)[:, None])[k]
    c[k] = mix(c, (112, 111, 108), 0.5 * ss(4.5, 0.4, mm) * ss(0.25, 0.6, mid))[k]
    metal += k * 0.6 * ss(4.5, 0.4, mm) * ss(0.25, 0.6, mid)
    c[k] = mix(c, (96, 66, 46), 0.35 * ss(0.55, 0.75, 0.5 * mid + 0.5 * fine))[k]
    k = np.isin(piece, ('rope', 'ropeeyes', 'thinrope'))  # six strands twisted
    strand = np.sin(6 * np.arctan2(n[:, 0], n[:, 1]) + z * 2 * np.pi / np.where(piece == 'thinrope', 0.030, 0.060))
    c[k] = (c * (0.80 + 0.36 * strand)[:, None])[k]
    relief += k * strand * np.where(piece == 'thinrope', 0.0005, 0.0014)
    k = kind == 'Track'
    c[k] = mix(mix(c, (104, 74, 54), 0.5 * ss(0.4, 0.7, 0.6 * mid + 0.4 * fine)), (128, 122, 112), 0.45 * ss(5, 0.6, mm) * ss(0.3, 0.6, mid))[k]
    metal += k * 0.5 * ss(5, 0.6, mm) * ss(0.3, 0.6, mid)
    relief += np.isin(kind, ('Track', 'Muffler')) * 0.0010 * (fine - 0.5)
    k = kind == 'Wood'
    grain = noise(p * (0.12, 1, 1) + 3, 220, 8)
    c[k] = (c * (0.72 + 0.45 * grain)[:, None])[k]
    relief += k * 0.0005 * grain
    k = kind == 'Muffler'
    if k.any():
        c[k] = mix(mix(c, (134, 84, 52), 0.6 * ss(0.4, 0.7, 0.6 * mid + 0.4 * fine)), (44, 40, 38), 0.60 * ss(0.46, 0.75, noise(p, 7, 9)) + 0.35 * ss(1.6, 1.95, y))[k]
    k = kind == 'Canvas'                                  # the air hoses: ribbed
    rib = np.sin(np.hypot(x, z) * 2 * np.pi / 0.038)
    c[k] = (c * (0.86 + 0.16 * rib + 0.12 * (mid - 0.5))[:, None])[k]
    relief += k * 0.0016 * rib
    k = kind == 'Lens'
    c[k] = (c * (0.75 + 0.18 * np.sin(x * 700))[:, None])[k]
    relief += k * 0.0005 * np.sin(x * 700)

    # ---- the wheels
    r = np.hypot(y, z)
    if wheel.any():
        W = kind == 'Wheel'
        out = np.abs(n[:, 0]) > 0.6
        out &= level > 0                                   # (near to, they are shapes)
        road = ((0.132, 6, 0.020),) if early else ((0.358, 24, 0.010), (0.139, 12, 0.013), (0.062, 6, 0.008))
        for f_, rings in (('WHO', road), ('WHI', road[:2]), ('SPR', ((0.350, 20, 0.0130), (0.118, 5, 0.0210), (0.176, 10, 0.0110))), ('IDL', ((0.106, 8, 0.0120),))):
            for i, (r_, many, size) in enumerate(rings):
                c = heads(c, y, z, r_, many, size, look, W & out & (frame == f_), 0.13 * i)
        out = np.abs(n[:, 0]) > 0.6
        k = W & out & np.isin(frame, ('WHO', 'WHI'))
        c[k] = mix(c, np.array(look.dark, float) * 0.6, 0.55 * ss(0.0055, 0.002, np.abs(r - 0.188)))[k]
        relief -= k * 0.0015 * ss(0.0055, 0.002, np.abs(r - 0.188))
        k = (kind == 'Rubber')
        c[k] = mix(c, (92, 84, 72), 0.45 * ss(0.3, 0.7, 0.5 * mid + 0.5 * big))[k]
        c[k] = mix(c, (24, 23, 22), 0.6 * ss(0.0045, 0.0015, np.abs(r - 0.396)))[k]
        relief += k * (0.0010 * (fine - 0.5) - 0.0020 * ss(0.0045, 0.0015, np.abs(r - 0.396)))
        k = (frame == 'SPR') & (r > 0.40)                  # the teeth: the links polish them
        c[k] = mix(c, (134, 128, 118), 0.75 * ss(0.2, 0.5, mid))[k]
        metal += k * ss(0.2, 0.5, mid)
        k = np.isin(frame, ('IDL',)) & ~out & (r > 0.27)
        c[k] = mix(c, (120, 114, 104), 0.65 * ss(0.2, 0.55, mid))[k]
        metal += k * 0.8 * ss(0.2, 0.55, mid)

    # ---- soot, oil
    foot = np.minimum(np.hypot(x - 0.38, z + 3.86), np.hypot(x + 0.38, z + 3.86))
    k = (y > 1.35) & ~turret & ~wheel
    c[k] = mix(c, (34, 31, 29), 0.62 * ss(0.55, 0.12, foot) * ss(1.35, 1.9, y) * (0.5 + 0.7 * mid))[k]
    soot += k * ss(0.55, 0.12, foot) * ss(1.35, 1.9, y)
    k = frame == 'BARREL02_00'
    c[k] = mix(c, (26, 25, 24), 0.62 * ss(4.05, 4.45, z) * (0.6 + 0.5 * mid))[k]
    soot += k * 0.8 * ss(4.05, 4.45, z)
    oil = flat & ~turret & (z < -1.9) & ~wheel
    wet = oil * ss(0.50, 0.85, 0.6 * noise(p, 5, 12) + 0.4 * mid)
    c[oil] = mix(c, (44, 38, 30), 0.38 * wet)[oil]

    # ---- dust and mud: thrown up by the tracks, lying on what is flat
    dust = np.array(look.dust, float)
    low = np.where(wheel, 0.62, ss(1.50, 0.70, y))
    much = np.where(turret, 0.45, 1.0) * np.where(np.isin(kind, ('Lens', 'Dark')), 0.4, 1.0)
    amount = (0.05 + 0.52 * low * ss(0.10, 0.75, 0.5 * big + 0.5 * mid) + 0.20 * up * ss(0.30, 0.75, mid)) * much * look.dusty
    amount += 0.20 * look.dusty * (np.char.startswith(frame, 'blatnik') | np.isin(piece, ('guards', 'flap'))) * ss(0.3, 0.7, mid)
    splash = ss(0.58, 0.72, 0.5 * noise(p, 36, 11) + 0.5 * fine) * low * much
    dusty = np.clip(amount + 0.30 * splash, 0, 0.88) * (0.5 + 0.5 * np.clip(ao, 0, 1))
    c = mix(c, dust * (0.86 + 0.25 * fine[:, None]), dusty)
    relief += 0.0012 * splash * fine
    under = ~turret & ~wheel & (n[:, 1] < -0.5)
    c = mix(c, (56, 48, 38), 0.55 * under)
    # ---- grime in the corners, light from above
    c = mix(c, np.array(look.dark, float) * 0.45, 0.50 * ss(0.55, 0.10, ao))
    c *= ((0.34 + 0.66 * ao ** 1.05) * (0.95 + 0.13 * n[:, 1]))[:, None]

    if keep is not None:
        cast = np.isin(part, ('Barr01__plate', 'Barr01__collars', 'Cylinder05__drum'))
        shining(keep, p, kind, ao, noise, mid, fine, relief, cast, rub=rub, worn=worn_, metal=metal, soot=soot, there=there, slot=slot, wet=wet, dusty=dusty, under=under)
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
    metal = ~np.isin(kind, ('Canvas', 'Rubber', 'Wood'))
    c = mix(c, rust * 0.80, np.where(metal, 0.66 * ss(0.42, 0.64, soft), 0.10))
    c = mix(c, (15, 14, 13), 0.75 * ss(0.50, 0.68, 0.6 * noise(p, 4, 23) + 0.4 * mid))
    return mix(c, (96, 92, 86), 0.34 * np.clip(n[:, 1], 0, 1) * ss(0.52, 0.75, 0.5 * mid + 0.5 * fine) * ao)
