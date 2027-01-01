"""What is painted where on the Panther Ausf. G (tools/build_pantherg.py): the winter of 1944, a coat of whitewash that has worn off in many places, over dark yellow, olive green and much red-brown.
It is panther_paint.py with this tank's places; there is no Zimmerit.

Places are in metres in the game's axes (x right, y up, z ahead), in the tank or about a wheel's axle; Y and Z are the same as the shape has them (from the ground, from the road wheels' middle).
Colours are 0 to 255. The game has no light of its own for gloss or dirt, so all of it is in the texture. `keep` gets relief and highlights for OpenHD2's maps, as in tiger_paint.py.
"""
import numpy as np

import pantherg_parts as plan
import pantherg_source as shape
from jeep_paint import Look, askew, mix, spots, writing
from sdkfz222_paint import cross
from surf import ss
from tiger_paint import BASE as TIGER
from tiger_paint import heads, joint, seam, shining

# the last winter: where the white is gone one sees the camouflage, and the red primer that much of it was sprayed on
WINTER = Look(paint=(112, 99, 71), camo=((58, 62, 46), (84, 53, 40)), under=(96, 55, 41), light=(146, 135, 105), dark=(58, 50, 38), dust=(98.0, 84, 64), dusty=0.66, zimmerit=0.0, white=1.0,
              number='214', ink=(26, 26, 27), edge=(206, 203, 192), lens=(128, 126, 108))
BASE = dict(TIGER, Track=(70, 60, 50), Muffler=(92, 62, 46), Steel=(58, 58, 57), Wood=(108, 82, 54))
DOWN, SHIFT = shape.DOWN / 1e3, shape.SHIFT / 1e3
AXIS, ROOF = shape.AXIS / 1e3, shape.ROOF / 1e3
TURRET = ('vez', 'Celo_tankud', 'BARREL02_00', 'Cylinder04', 'Box12', 'Box13')
WHEELS = shape.WHEELS


def turning(Y, Z, p, n, frame, piece, ao):
    """The turret's shadow on the deck as a round one: the turret turns, its outline must not stay behind in the paint."""
    deck = np.isin(piece, ('upper', 'frontlid', 'hatches', 'enginelid', 'deckplates', 'frames')) & ~np.isin(frame, TURRET) & (n[:, 1] > 0.6) & (Y > ROOF - 0.05)
    r = np.hypot(p[:, 0], Z - AXIS)
    ao = np.where(deck & (r < 1.9), np.maximum(ao, 0.70), ao)
    return np.where(deck & (r < 1.18), 0.22 + 0.70 * ss(0.84, 1.16, r), ao)


def bolt_places():
    """Screws that are only painted: X, Y, Z of the shape."""
    q = [(s * x, ROOF, z) for s in (-1, 1) for x, z in ((1.22, 1.62), (1.22, 1.10), (1.21, 0.55), (1.19, -0.10), (1.17, -0.75), (1.15, -1.38), (0.98, 0.80), (0.60, 0.98), (0.20, 0.98))]
    q += [(s * x, shape.roof_y(z * 1e3) / 1e3, z) for s in (-1, 1) for x, z in ((0.70, 0.42), (0.78, 0.05), (0.35, 0.50))]
    q += [(x, shape.roof_y(0) / 1e3, -0.62 + 0.13 * i) for i in range(3) for x in (0.62, 0.70)]
    return np.array(q)


# where numbers and crosses stand the men left the white off: frame of the plate, side, Z (X on the hatch), Y, half the width and the height
NUMBER = 0.000, 2.290, 0.300                             # Z, Y, how tall it is, on the turret's sides
CROSS = {1: (-0.165, 1.712, 0.105), -1: (-1.560, 1.664, 0.066)}      # on the hull's sides: Z, Y, size; on the left the rods' tube leaves it little room
TOUCHED = ('hatches', 'lid', 'frontlid', 'enginelid', 'hatch', 'hatchhandles', 'lidhandles', 'lidhandle', 'lids', 'straps', 'caps', 'guard', 'hoods', 'rail', 'lamp')      # hands and boots


def painted(p, n, ids, names, ao, d, noise, letters, look, keep=None):
    noise = askew(noise)
    part = np.array([x[0] for x in names])[ids].astype(str)
    kind = np.array([x[1] for x in names])[ids]
    split = np.char.partition(part, '__')
    frame, piece = split[:, 0], split[:, 2]
    level = np.array([v[2] for v in names])[ids]
    wheel = np.isin(frame, WHEELS)
    turret = np.isin(frame, TURRET)
    x, y, z = p.T
    Y, Z = y + DOWN, z - SHIFT
    ao = turning(Y, Z, p, n, frame, piece, ao)
    mm = d * 1e3
    big, mid, fine, grit = noise(p, 3, 0), noise(p, 17, 1), noise(p, 90, 2), noise(p, 420, 3)
    run = noise(p * (1, 0.07, 1), 52, 4)                       # what rain leaves on standing plates
    base = dict(BASE, Paint=look.paint, Wheel=look.paint, Lens=look.lens)
    c = np.zeros((len(p), 3))
    relief, slot, worn_, metal, soot, there = (np.zeros(len(p)) for _ in range(6))      # metres; dark openings, rubbed and bare places, soot, whitewash: 0 to 1
    for k, v in base.items():
        c[kind == k] = v
    P = np.isin(kind, ('Paint', 'Wheel'))
    up = np.clip(n[:, 1], 0, 1)
    flat = n[:, 1] > 0.9

    # ---- the paint: patches, camouflage with soft edges
    c[P] = (c * (0.90 + 0.12 * big + 0.10 * mid)[:, None])[P]
    shift = np.where(wheel, 7.0, 0.0)[:, None]
    for i, tone in enumerate(look.camo):
        f = noise(p * (0.8, 0.60, 1.25) + shift + 13.1 * i, 1.10, 40 + i) + 0.14 * (noise(p, 5, 44 + i) - 0.5) + 0.05 * (fine - 0.5)
        k = ss(0.500, 0.560, f) * np.where(kind == 'Wheel', 0.55, 1.0)
        c = np.where(P[:, None], mix(c, np.array(tone, float) * (0.92 + 0.16 * mid)[:, None], 0.92 * k), c)

    sky = up ** 1.6 * (0.75 + 0.5 * big)
    c[P] = mix(c, look.light, 0.14 * sky)[P]
    steep = ss(0.86, 0.50, np.abs(n[:, 1])) * ~wheel
    c[P] = mix(c, look.dark, 0.40 * ss(0.54, 0.86, run) * steep)[P]
    c[P] = mix(c, look.light, 0.15 * ss(0.60, 0.85, noise(p * (1, 0.10, 1), 34, 5)) * steep)[P]

    # ---- joints and bolts
    upper = part == 'telo__upper'
    k = upper & (n[:, 1] > 0.9)
    lid = np.maximum(np.abs(np.abs(x) - 0.60) - 0.27, np.abs(Z - 1.44) - 0.23)
    way = np.minimum.reduce([np.abs(Z + 1.605), np.abs(Z + 2.745), np.abs(Z - 1.075), np.where(level > 0, np.abs(lid), 9), np.where(Z < -1.605, np.abs(np.abs(x) - 0.62), 9)])
    c[k] = seam(c, way, look, mid)[k]
    relief += k * joint(way)
    k = (part == 'vez__walls') & (n[:, 1] > 0.9)
    way = np.minimum(np.abs(Z - 0.30), np.where(level > 0, np.abs(np.hypot(x + 0.306, Z + 0.765) - 0.47), 9))
    c[k] = seam(c, way, look, mid)[k]
    relief += k * joint(way)
    k = (part == 'telo__tub') & (np.abs(n[:, 0]) > 0.8)
    c[k] = seam(c, np.abs(Y - 0.62), look, mid)[k]
    relief += k * joint(np.abs(Y - 0.62))
    s = np.flatnonzero(np.isin(part, ('telo__upper', 'vez__walls')) & (n[:, 1] > 0.9))
    if len(s):
        e = spots(np.stack((x, Y, Z), 1)[s], bolt_places(), 0.03)[0] * 1e3
        c[s] = mix(c[s], np.array(look.dark, float) * 0.45, 0.75 * ss(20, 15, e))
        c[s] = mix(c[s], look.light, 0.45 * ss(13, 9, e))
        relief[s] += 0.0022 * ss(14, 8, e) - 0.0012 * ss(20, 15, e)

    # ---- far off: the engine's gratings and fans are plain pieces
    k = (piece == 'grilles') & (n[:, 1] > 0.6)
    open_ = (np.abs((x * 1e3) % 75 - 37.5) < 24) & (np.abs((Z * 1e3) % 95 - 47.5) < 38)
    c[k] = mix(c, (20, 19, 18), 0.80 * open_)[k]
    slot = np.maximum(slot, k * open_)
    k = (piece == 'fans') & (n[:, 1] > 0.3) & (level > 1)
    if k.any():
        u, v = np.abs(x) - plan.FANS[0] / 1e3, Z - plan.FANS[1] / 1e3
        r, a = np.hypot(u, v), np.arctan2(u, v)
        c[k] = mix(c, (20, 19, 18), 0.72 * ss(0.115, 0.13, r) * ss(0.315, 0.30, r) * (np.abs(((a / np.pi * 8) % 1) - 0.5) < 0.36) * (np.abs(r - 0.22) > 0.008))[k]

    # ---- whitewash, put on with brooms: rain, boots, hands and branches take it off again, in patches and in runs down the plates
    slope = 1 / np.sqrt(np.clip(1 - n[:, 1] ** 2, 0.1, 1))
    wall = (part == 'vez__walls') & (np.abs(n[:, 0]) > 0.6)
    side = upper & (np.abs(n[:, 0]) > 0.6)
    hatch = (part == 'vez__hatch') & (n[:, 2] < -0.6)
    nz, ny, tall_ = NUMBER
    bare = np.full(len(p), 9.0)                            # how far a place is from the patches that were left out, in metres
    bare = np.where(wall, np.maximum(np.abs(Z - nz) - 0.34, np.abs(Y - ny) * slope - 0.20), bare)
    for s_, (cz, cy, size) in CROSS.items():
        bare = np.where(side & (np.sign(x) == s_), np.maximum(np.abs(Z - cz) - 1.55 * size, np.abs(Y - cy) * slope - 1.45 * size), bare)
    if look.white:
        soft = noise(p, 2.1, 62)
        long_ = noise(p * (1, 0.12, 1), 21, 66)            # the runs
        worn_off = 0.42 * soft + 0.26 * mid + 0.16 * fine + 0.22 * (long_ - 0.35) * steep + 0.05 * grit
        worn_off += 0.13 * ss(16, 0, mm) + 0.09 * up * (piece != 'mantlet') + 0.10 * ss(1.15, 0.85, Y) * ~wheel + 0.16 * np.isin(piece, TOUCHED)
        worn_off += 0.03 * (piece == 'skirts') - 0.09 * (frame == 'Loft20') - 0.05 * (upper & (n[:, 2] > 0.5))
        there = (0.72 * ss(0.672, 0.560, worn_off) + 0.28 * ss(0.70, 0.52, worn_off + 0.30 * (grit - 0.5) + 0.20 * (fine - 0.5))) * np.where(wheel, 0.15 + 0.40 * soft, 1.0) * (0.80 + 0.28 * mid)
        there = np.clip(there, 0, 1) * ss(-0.012, 0.022, bare + 0.05 * (mid - 0.5) + 0.03 * (fine - 0.5)) * P
        chalk = np.array((188.0, 187, 179)) * (0.84 + 0.16 * mid + 0.12 * fine)[:, None]
        chalk = mix(chalk, (134, 118, 96), 0.40 * ss(0.50, 0.85, run) * steep + 0.16 * ss(0.45, 0.8, big))      # rust and mud that ran over it
        chalk = mix(chalk, (112, 80, 58), 0.30 * ss(0.56, 0.78, 0.55 * noise(p * (1, 0.3, 1), 9, 67) + 0.45 * mid))      # rust that comes through
        c = mix(c, chalk, 0.88 * there)
        thin = P * ss(0.02, 0.35, there) * ss(0.95, 0.45, there)      # its edges flake off and leave a grey film
        c = mix(c, chalk * 0.80, 0.22 * thin)
        relief += 0.0004 * there * (0.6 + 0.8 * fine)

    # ---- crosses, numbers
    worn = 0.90 - 0.50 * ss(0.50, 0.75, 0.6 * mid + 0.4 * fine)
    q = np.zeros(len(p), int)
    for s_, (cz, cy, size) in CROSS.items():
        k = side & (np.sign(x) == s_)
        q[k] = cross(Z - cz, (Y - cy) * slope, size)[k]
    c = mix(c, (200, 197, 186), worn * (q == 1))
    c = mix(c, (24, 24, 25), worn * (q == 2))
    im = np.pad(letters(look.number), 9)
    wide_ = im.copy()                                    # its edge
    for _ in range(6):
        wide_ = np.maximum.reduce([wide_] + [np.roll(wide_, s_, ax) for ax in (0, 1) for s_ in (-1, 1)])
    ratio = im.shape[1] / im.shape[0]
    for k, u, v, tall in ((wall, (Z - nz) * np.sign(x), (Y - ny) * slope, tall_), (hatch, x - shape.HATCH[0] / 1e3, (Y - shape.HATCH[1] / 1e3) * slope, 0.190)):
        s = np.flatnonzero(k)
        wide = tall * ratio
        for pic, tone in ((wide_, look.edge), (im, look.ink)):
            c[s] = mix(c[s], tone, worn[s] * writing(pic, u[s] + wide / 2, v[s] + tall / 2, wide, tall))

    # ---- wear: edges rubbed light, then through to the primer
    rub = ss(8.0, 1.0, mm) * ss(0.28, 0.7, 0.6 * mid + 0.4 * fine)
    c[P] = mix(c, look.light, 0.38 * rub)[P]
    chip = ss(0.60, 0.68, 0.40 * mid + 0.35 * fine + 0.25 * grit + 0.13 * ss(6, 0.6, mm)) * ss(9, 1.5, mm) * (0.15 + 0.85 * ss(0.42, 0.62, big))
    c[P] = mix(c, look.under, 0.70 * chip)[P]
    spot = ss(0.70, 0.76, 0.5 * mid + 0.35 * fine + 0.15 * grit) * (0.35 + 0.65 * up)
    c[P] = mix(c, look.under, 0.50 * spot)[P]
    relief -= P * 0.0011 * np.clip(chip + spot, 0, 1)
    worn_ += P * np.clip(chip + spot, 0, 1)
    trod = P & flat & np.isin(piece, ('lid', 'hatches', 'frontlid', 'enginelid'))
    c[trod] = mix(c, (88, 82, 72), 0.32 * ss(0.45, 0.7, 0.5 * mid + 0.5 * fine))[trod]
    k = kind == 'Steel'
    c[k] = (c * (0.86 + 0.16 * mid + 0.10 * fine)[:, None])[k]
    c[k] = mix(c, (108, 107, 104), 0.5 * ss(4.5, 0.4, mm) * ss(0.25, 0.6, mid))[k]
    metal += k * 0.6 * ss(4.5, 0.4, mm) * ss(0.25, 0.6, mid)
    c[k] = mix(c, (92, 64, 46), 0.35 * ss(0.55, 0.75, 0.5 * mid + 0.5 * fine))[k]
    k = piece == 'cable'                                  # twisted wire
    strand = np.sin(z * 2 * np.pi / 0.042 + (y + x) * 90)
    c[k] = (c * (0.78 + 0.34 * strand)[:, None])[k]
    relief += k * 0.0012 * strand
    k = kind == 'Track'
    c[k] = (c * (0.80 + 0.40 * mid)[:, None])[k]
    c[k] = mix(mix(c, (98, 68, 48), 0.45 * ss(0.4, 0.7, 0.6 * mid + 0.4 * fine)), (122, 115, 104), 0.45 * ss(5, 0.6, mm) * ss(0.3, 0.6, mid))[k]
    metal += k * 0.5 * ss(5, 0.6, mm) * ss(0.3, 0.6, mid)
    relief += np.isin(kind, ('Track', 'Muffler')) * 0.0010 * (fine - 0.5)
    k = kind == 'Wood'
    grain = noise(p * (1, 1, 0.12) + 3, 220, 8)
    c[k] = (c * (0.72 + 0.45 * grain)[:, None])[k]
    relief += k * 0.0005 * grain
    k = kind == 'Muffler'
    if k.any():
        c[k] = mix(mix(c, (124, 78, 50), 0.55 * ss(0.4, 0.7, 0.6 * mid + 0.4 * fine)), (40, 37, 35), 0.60 * ss(0.46, 0.75, noise(p, 7, 9)) + 0.40 * ss(1.72, 1.95, Y))[k]
    k = kind == 'Lens'
    c[k] = (c * (0.75 + 0.18 * np.sin(x * 700))[:, None])[k]
    relief += k * 0.0005 * np.sin(x * 700)

    # ---- the wheels
    if wheel.any():
        r = np.hypot(y, z)
        a = np.arctan2(z, y)
        pit = np.array((20.0, 19, 18))
        W = kind == 'Wheel'
        out = np.abs(n[:, 0]) > 0.6
        for f_, rings in (('WHO', ((0.348, 24, 0.0130), (0.097, 8, 0.0160))), ('WHI', ((0.348, 24, 0.0130), (0.095, 8, 0.0160))), ('SPR', ((0.322, 34, 0.0100), (0.190, 8, 0.0160))), ('IDL', ((0.092, 8, 0.0150),))):
            for r_, many, size in rings:
                c = heads(c, y, z, r_, many, size, look, W & out & (frame == f_) & ((level > 0) | (many == 34)))
        k = W & out & np.isin(frame, ('WHO', 'WHI'))      # the rim's ring, the dish's edge
        c[k] = mix(c, np.array(look.dark, float) * 0.6, 0.5 * ss(0.005, 0.002, np.abs(r - 0.318)) + 0.4 * ss(0.005, 0.002, np.abs(r - 0.134)))[k]
        relief -= k * 0.0015 * (ss(0.005, 0.002, np.abs(r - 0.318)) + 0.8 * ss(0.005, 0.002, np.abs(r - 0.134)))
        k = W & out & (frame == 'SPR') & (level > 1)      # far off the sprocket is one piece: the openings between its spokes are painted
        t = (a / (np.pi / 4)) % 1 - 0.5
        c[k] = mix(c, pit, 0.90 * ss(0.012, 0.0, np.maximum(np.abs(r - 0.224) - 0.066, (np.abs(t) * np.pi / 4 - 0.25) * r)))[k]
        k = W & out & (frame == 'IDL') & (level > 1)      # and the room between the idler's spokes
        t = (a / (np.pi / 5)) % 1 - 0.5
        c[k] = mix(c, pit, 0.90 * (np.abs(t) * np.pi / 5 * r < np.pi / 10 * r - 0.016) * ss(0.13, 0.145, r) * ss(0.252, 0.242, r))[k]
        k = kind == 'Rubber'
        c[k] = mix(c, (88, 80, 68), 0.42 * ss(0.3, 0.7, 0.5 * mid + 0.5 * big))[k]
        c[k] = mix(c, (24, 23, 22), 0.6 * ss(0.0045, 0.0015, np.abs(r - 0.398)))[k]
        relief += k * (0.0010 * (fine - 0.5) - 0.0020 * ss(0.0045, 0.0015, np.abs(r - 0.398)))
        k = (frame == 'SPR') & (r > 0.392)                # the teeth: the links polish them
        c[k] = mix(c, (126, 120, 110), 0.70 * ss(0.2, 0.5, mid))[k]
        metal += k * ss(0.2, 0.5, mid)
        k = (frame == 'IDL') & ~out & (r > 0.28)
        c[k] = mix(c, (112, 106, 97), 0.60 * ss(0.2, 0.55, mid))[k]
        metal += k * 0.8 * ss(0.2, 0.55, mid)

    # ---- soot, oil
    foot = np.min([np.sqrt((x - v[0] / 1e3) ** 2 + (Y - plan.MOUTH[0] / 1e3) ** 2 + (Z - plan.MOUTH[1] / 1e3) ** 2) for v in plan.PIPES[:2]], 0)
    k = ~turret & ~wheel
    c[k] = mix(c, (32, 30, 28), 0.62 * ss(0.50, 0.08, foot) * (0.5 + 0.7 * mid))[k]
    soot += k * ss(0.50, 0.08, foot)
    k = frame == 'BARREL02_00'
    if k.any():
        c[k] = mix(c, (26, 25, 24), 0.60 * ss(shape.MUZZLE / 1e3 - 0.50, shape.MUZZLE / 1e3 - 0.05, Z) * (0.6 + 0.5 * mid))[k]
        soot += k * 0.8 * ss(shape.MUZZLE / 1e3 - 0.50, shape.MUZZLE / 1e3 - 0.05, Z)
    oil = flat & ~turret & (Z < -1.6) & ~wheel
    wet = oil * ss(0.50, 0.85, 0.6 * noise(p, 5, 12) + 0.4 * mid)
    c[oil] = mix(c, (40, 35, 28), 0.40 * wet)[oil]

    # ---- dust and mud: thrown up by the tracks, lying on what is flat
    dust = np.array(look.dust, float)
    low = np.where(wheel, 0.95, ss(1.55, 0.70, Y))
    much = np.where(turret, 0.45, 1.0) * np.where(np.isin(kind, ('Lens', 'Dark')), 0.4, 1.0)
    amount = (0.05 + 0.52 * low * ss(0.10, 0.75, 0.5 * big + 0.5 * mid) + 0.18 * up * ss(0.30, 0.75, mid)) * much * look.dusty
    amount += 0.25 * look.dusty * (frame == 'Loft20') * ss(0.3, 0.7, mid)
    splash = ss(0.58, 0.72, 0.5 * noise(p, 36, 11) + 0.5 * fine) * low * much
    dusty = np.clip(amount + 0.30 * splash, 0, 0.88) * (0.5 + 0.5 * np.clip(ao, 0, 1))
    c = mix(c, dust * (0.86 + 0.25 * fine[:, None]), dusty)
    relief += np.where(wheel, 0.0004, 0.0012) * splash * fine
    under = ~turret & ~wheel & (n[:, 1] < -0.5)
    c = mix(c, (52, 45, 36), 0.55 * under)
    # ---- grime in the corners, light from above
    c = mix(c, np.array(look.dark, float) * 0.45, 0.50 * ss(0.55, 0.10, ao))
    c *= ((0.34 + 0.66 * ao ** 1.05) * (0.95 + 0.13 * n[:, 1]))[:, None]
    if keep is not None:
        cast = P & ((frame == 'Celo_tankud') | (part == 'vez__cupola'))
        shining(keep, p, kind, ao, noise, mid, fine, relief, cast, rub=rub, worn=worn_, metal=metal, soot=soot, there=there, slot=slot, wet=wet, dusty=dusty, under=under,
                skin=np.where(wheel, 0.35, 1.0))       # (wheels are pressed, and smooth)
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
    metal = ~np.isin(kind, ('Rubber', 'Wood'))
    c = mix(c, rust * 0.80, np.where(metal, 0.66 * ss(0.42, 0.64, soft), 0.10))
    c = mix(c, (15, 14, 13), 0.75 * ss(0.50, 0.68, 0.6 * noise(p, 4, 23) + 0.4 * mid))
    return mix(c, (96, 92, 86), 0.34 * np.clip(n[:, 1], 0, 1) * ss(0.52, 0.75, 0.5 * mid + 0.5 * fine) * ao)
