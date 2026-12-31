"""What is painted where on the ISU-152 (tools/build_isu152.py): the Red Army's dark green, castings and rolled plate, numbers and a slogan, rust on the engine's deck, soot, dust, wear.

Places are in metres in the game's axes (x right, y up, z ahead), in the vehicle or about a wheel's axle. Colours are 0 to 255. The picture has all its light and dirt in it and is complete without the other
two maps. `keep` gets what those are made of, for every texel: relief in metres, the highlight's colour and its gloss.
"""
import numpy as np

import isu152_parts as plan
import isu152_source as shape
from jeep_paint import Look, askew, mix, star, writing
from opel_paint import softened
from surf import ss

PAINT, UNDER, LIGHT, DARK, DUST = (82, 86, 60), (98, 66, 46), (128, 130, 98), (30, 32, 24), np.array((122.0, 106, 78))
CREAM, RED = np.array((206.0, 200, 176)), np.array((146.0, 34, 26))
LOOK = Look(paint=PAINT, camo=(), under=UNDER, light=LIGHT, dark=DARK, dust=tuple(DUST), dusty=0.55, zimmerit=0.0, white=0.0, number='102', ink=CREAM, edge=None, lens=(150, 150, 136))
BASE = {'Paint': PAINT, 'Wheel': (76, 79, 56), 'Rubber': (47, 45, 43), 'Steel': (72, 70, 66), 'Dark': (22, 22, 21), 'Track': (76, 61, 49), 'Muffler': (98, 62, 42), 'Lens': (168, 168, 152)}
NUMBER, SLOGAN = '102', 'ЗА РОДИНУ!'
at, low = (lambda z: (z + shape.SHIFT) / 1e3), (lambda y: (y - shape.DOWN) / 1e3)      # noqa: E731


def painted(p, n, ids, names, ao, d, noise, letters, look=LOOK, keep=None):
    noise = askew(noise)
    part = np.array([x[0] for x in names])[ids].astype(str)
    kind = np.array([x[1] for x in names])[ids]
    level = np.array([x[2] for x in names])[ids]
    frame = np.char.partition(part, '__')[:, 0]
    piece = np.char.partition(part, '__')[:, 2]
    fixed = ~np.isin(frame, shape.WHEELS)
    rolling = ~fixed | np.char.startswith(frame, 'Cylinder')
    x, y, z = p.T
    ax, mm = np.abs(x), d * 1e3
    big, mid, fine, grit = noise(p, 3, 0), noise(p, 18, 1), noise(p, 100, 2), noise(p, 500, 3)
    run = noise(p * (1, 0.08, 1), 55, 4)                       # what rain leaves on standing plates
    c = np.zeros((len(p), 3))
    for k, v in BASE.items():
        c[kind == k] = v
    ny = n[:, 1]
    up = np.clip(ny, 0, 1)
    P = np.isin(kind, ('Paint', 'Wheel'))
    relief, slot = np.zeros(len(p)), np.zeros(len(p))
    cast = np.isin(piece, ('collar', 'shield', 'rim', 'hub', 'hooks', 'rearhooks', 'arm', 'boss')) & P

    def groove(on, dist, wide, deep, much=0.85, tone=0.35):
        """A joint, `dist` metres away: dark, and a groove in the relief."""
        k = on * ss(wide, wide * 0.45, dist) * np.where(level > 0, 0.85, 1.0)
        c[:] = mix(c, np.array(DARK) * tone, much * k)
        relief[:] -= deep * k
        slot[:] = np.maximum(slot, k)

    def bead(on, dist, wide=0.011):
        """A weld: rough, a little lighter, a dark line on both sides."""
        k = on * ss(wide, wide * 0.55, dist)
        q = noise(p, 150, 31)
        c[:] = mix(c, LIGHT, 0.28 * k * ss(0.3, 0.7, q))
        c[:] = mix(c, DARK, 0.55 * on * ss(wide * 1.5, wide * 1.05, dist) * (dist > wide * 0.9))
        relief[:] += k * (0.0028 + 0.0030 * (q - 0.5))

    # ---- the paint, uneven: greener, browner, thinly sprayed
    c[P] = (c * (0.86 + 0.16 * big + 0.14 * mid)[:, None])[P]
    f = noise(p * (0.9, 0.7, 1.1) + 5, 1.7, 40)
    c = np.where(P[:, None], mix(c, (92, 84, 58), 0.42 * ss(0.50, 0.68, f)), c)
    c = np.where(P[:, None], mix(c, (66, 76, 54), 0.40 * ss(0.48, 0.30, f)), c)
    # rolled armour has shallow waves, castings are rough and have a seam
    relief += cast * (0.0016 * noise(p, 38, 61) + 0.0011 * noise(p, 120, 62)) + (P & ~cast) * 0.0004 * noise(p, 9, 63)
    c[cast] = mix(c, DARK, 0.13 * ss(0.50, 0.26, noise(p, 90, 62)) + 0.14 * ss(0.52, 0.30, noise(p, 30, 66)))[cast]
    k = part == 'Mesh01__shield'
    if k.any():
        bead(k & (n[:, 2] > -0.3), np.abs(y - low(1770) + 0.03 * (noise(p, 5, 64) - 0.5)) + 9 * (ax < 0), 0.006)
    # flame cuts: the edges of the thick plates and of the opening over the recoil gear
    k = (part == 'Mesh01__rim') & (n[:, 2] < 0.7)
    relief += k * 0.0025 * noise(p * (1, 1, 0.12), 90, 65)

    # ---- joints and welds that are not modelled
    k = (part == 'telo__casemate') & (ny < 0.6)
    if k.any() and (level[k] > 0).any():
        far = k & (level > 0)
        lines = []
        for a_, b_ in ((shape.A1, shape.A0), (shape.B1, shape.B0), (shape.C1, shape.C0)):
            a0, b0 = [np.array((q[0] / 1e3, low(q[1]), at(q[2]))) for q in (a_, b_)]
            t = np.clip(((np.stack((ax, y, z), 1) - a0) @ (b0 - a0)) / ((b0 - a0) @ (b0 - a0)), 0, 1)
            lines.append(np.linalg.norm(np.stack((ax, y, z), 1) - a0 - t[:, None] * (b0 - a0), axis=1))
        c[:] = mix(c, DARK, 0.5 * far * ss(0.024, 0.008, np.min(lines, 0)))
    k = (part == 'telo__casemate') & (ny > 0.7)
    if k.any():                                                 # the roof is bolted on in three pieces
        groove(k, np.abs(z - at(330)), 0.0045, 0.003)
        groove(k & (z > at(330)), np.abs(x - 0.250), 0.0045, 0.003)
        for z0 in (290, 370):
            u = np.hypot((x + 0.06) % 0.12 - 0.06, z - at(z0))
            c[k] = mix(c, DARK, 0.55 * ss(0.017, 0.012, u) * (u > 0.0105))[k]
            c[k] = mix(c, LIGHT, 0.25 * ss(0.0105, 0.006, u))[k]
            relief += k * 0.0025 * np.sqrt(np.clip(1 - (u / 0.011) ** 2, 0, 1))
    k = (part == 'telo__engine') & (ny > 0.7)
    if k.any():
        groove(k, np.abs(z - at(-1645)), 0.0045, 0.003)
        groove(k & (z > at(-1645)), np.min([np.abs(ax - q) for q in (0.440, 0.935)], 0), 0.0045, 0.003)
    k = (part == 'telo__wing') & (ny > 0.7)
    groove(k, np.min([np.abs(z - at(q)) for q in (2175, 420, -1240)], 0), 0.0045, 0.003)
    k = (part == 'telo__engine') & (np.abs(n[:, 0]) > 0.7)
    groove(k, np.abs(z - at(-1420)), 0.004, 0.002)
    k = (part == 'telo__tub') & (np.abs(n[:, 0]) > 0.8)
    groove(k, np.min([np.abs(z - at(q)) for q in (2560, -2380)], 0), 0.004, 0.002)
    k = np.isin(part, ('telo__casemate', 'telo__foot')) & (n[:, 2] > 0.6)      # the driver's flap far off
    q = np.maximum(np.abs(x - shape.VISOR[0] / 1e3) - 0.075, np.abs(y - low(shape.VISOR[1] - 42)) - 0.012)
    k = (piece == 'visor') & (n[:, 2] > 0.5)
    c[k & (q < 0)] = (20, 20, 19)
    relief[k & (q < 0)] -= 0.006
    q = np.hypot(np.abs(x - shape.VISOR[0] / 1e3) - 0.134, np.abs(y - low(shape.VISOR[1])) - 0.060)
    groove(k, np.abs(q - 0.0145), 0.0035, 0.001)
    relief += k * 0.004 * ss(0.014, 0.006, q)
    c[:] = mix(c, LIGHT, 0.30 * k * ss(0.012, 0.004, q))
    # gratings, the hood's slats and the brake's slots where they are only painted
    k = (piece == 'frames') & (level > 1) & (ny > 0.7)
    if k.any():
        a0, a1, z0, z1 = [v / 1e3 for v in plan.GRILLES[0]]
        inside = k & (np.abs(ax - (a0 + a1) / 2) < (a1 - a0) / 2 - 0.045) & (np.abs(z - (at(z0 * 1e3) + at(z1 * 1e3)) / 2) < (z1 - z0) / 2 - 0.045) & (np.abs(z - (at(z0 * 1e3) + at(z1 * 1e3)) / 2) > 0.02)
        c[inside] = np.where((z % 0.055 < 0.030)[:, None], c * 0.18, c * 0.65)[inside]
    k = (piece == 'hood') & (ny > 0.7) & (level > 1) & (np.abs(z - at(sum(plan.HOOD[1:]) / 2)) > 0.09) & (ax > 0.02) & (ax < plan.HOOD[0] / 1e3 - 0.04)
    c[k] = np.where((z % 0.050 < 0.022)[:, None], c * 0.30, c)[k]
    gx, gy = shape.GUN[0] / 1e3, low(shape.GUN[1])
    b0 = shape.MUZZLE - 800
    k = (part == 'BARREL01_00__brake') & (z > at(b0 + 135)) & (z < at(shape.MUZZLE - 100))
    if k.any():
        t = np.abs(np.arctan2(y - gy, np.abs(x - gx)))
        w = (z - at(b0 + 135)) / 0.565 * 12 % 1
        c[k & (t < np.radians(52)) & (np.abs(w - 0.5) < 0.30)] = (18, 18, 17)

    # ---- light and rain on the paint
    sky = up ** 1.6 * (0.75 + 0.5 * big)
    c[P] = mix(c, LIGHT, 0.20 * sky)[P]
    steep = ss(0.60, 0.30, np.abs(ny)) * fixed
    c[P] = mix(c, DARK, 0.22 * ss(0.56, 0.90, run) * steep)[P]
    c[P] = mix(c, LIGHT, 0.10 * ss(0.60, 0.85, noise(p * (1, 0.10, 1), 40, 5)) * steep)[P]

    # ---- numbers: put on by hand with a wide brush
    fade = np.clip(0.98 - 0.70 * ss(0.56, 0.76, 0.6 * mid + 0.4 * fine) - 0.30 * ss(0.5, 0.75, run), 0, 1)

    def words(s, what, u, v, tall, tone=CREAM, squeeze=1.0, much=1.0):
        im = softened(letters(what), tall, 0.0022)
        wide = tall * im.shape[1] / im.shape[0] * squeeze
        hand = 0.012 * tall / 0.4
        u = u + hand * (noise(p[s], 7, 71) - 0.5) * 2
        v = v + hand * (noise(p[s], 7, 72) - 0.5) * 2
        c[s] = mix(c[s], tone, much * fade[s] * writing(im, u + wide / 2, v + tall / 2, wide, tall))
    outside = (part == 'telo__casemate') & (np.abs(n[:, 0]) > 0.6)
    joint = np.interp(y, (low(shape.B0[1]), low(shape.B1[1])), (at(shape.B0[2]), at(shape.B1[2])))
    s = np.flatnonzero(outside & (z > joint))
    if len(s):
        words(s, NUMBER, np.sign(x[s]) * (z[s] - at(1905)) * 1.06, y[s] - low(1800), 0.385, squeeze=0.92)
    s = np.flatnonzero(outside & (z < joint))
    if len(s):
        words(s, SLOGAN, np.sign(x[s]) * (z[s] - at(560)), y[s] - low(1545), 0.135, much=0.80)
    s = np.flatnonzero((part == 'telo__casemate') & (n[:, 2] > 0.6))
    if len(s):
        words(s, NUMBER, -(x[s] + 0.745), y[s] - low(2050), 0.135)
    s = np.flatnonzero((part == 'telo__casemate') & (n[:, 2] < -0.6))
    if len(s):
        words(s, NUMBER, x[s] - 0.660, y[s] - low(2050), 0.150)
    for name in ('nadrz', 'nadrz02'):
        s = np.flatnonzero((part == name + '__drum') & (np.abs(n[:, 0]) > 0.4) & (n[:, 0] * x > 0))
        if len(s):
            round_ = np.arcsin(np.clip((y[s] - low(plan.DRUM[1])) / (plan.DRUM[2] / 1e3), -1, 1)) * plan.DRUM[2] / 1e3
            c[s] = mix(c[s], RED, 0.92 * fade[s] * star(z[s] - at(-1000), round_ - 0.01, 0.125))

    # ---- wear: edges rubbed light, chips to the primer and to steel, rust that runs
    use = P
    behind = ss(at(-300), at(-900), z) * fixed                 # the engine's deck and the rear are the rustiest
    rub = ss(6.0, 0.8, mm) * ss(0.28, 0.7, 0.6 * mid + 0.4 * fine)
    c[use] = mix(c, LIGHT, 0.36 * rub)[use]
    chip = ss(0.60, 0.68, 0.40 * mid + 0.35 * fine + 0.25 * grit + 0.13 * ss(4, 0.4, mm)) * ss(6, 1, mm) * (0.15 + 0.85 * ss(0.42, 0.62, big))
    c[use] = mix(c, UNDER, 0.66 * chip)[use]
    spot = ss(0.70, 0.77, 0.5 * mid + 0.35 * fine + 0.15 * grit) * (0.35 + 0.65 * up)
    c[use] = mix(c, UNDER, 0.50 * spot)[use]
    rust = ss(0.62, 0.76, 0.5 * mid + 0.5 * fine) * (ss(5, 0.5, mm) * ss(0.45, 0.65, big) + 0.35 * ss(1.0, 0.5, y) * fixed)
    rust = np.maximum(rust, behind * (0.16 + 0.34 * ss(0.40, 0.70, 0.35 * mid + 0.40 * fine + 0.25 * noise(p, 50, 13))))
    rust = np.maximum(rust, 0.42 * ss(0.66, 0.84, noise(p * (1, 0.10, 1), 34, 12)) * ss(0.50, 0.68, big) * steep)
    c[use] = mix(c, (104, 72, 48), 0.50 * rust)[use]
    relief -= use * 0.00030 * np.clip(chip + spot, 0, 1)
    metal = use * ss(0.74, 0.84, 0.40 * mid + 0.35 * fine + 0.25 * grit + 0.22 * ss(2.5, 0.3, mm)) * ss(3.0, 0.4, mm)
    # boots and hands: round the hatches, on the fenders where the crew climbs up
    worn = fixed * up * (ss(0.55, 0.30, np.min([np.hypot(x - a_ / 1e3, z - at(b_)) for a_, b_, _ in plan.HATCHES] + [np.hypot(ax - 1.25, z - at(2350))], 0))) * ss(0.42, 0.66, 0.5 * mid + 0.5 * fine)
    metal = np.maximum(metal, 0.35 * worn * use)
    c = mix(c, (132, 128, 116), 0.60 * metal)
    k = np.isin(kind, ('Track', 'Muffler', 'Steel'))
    c[k] = (c * (0.72 + 0.34 * mid + 0.24 * fine)[:, None])[k]
    c[k] = mix(c, (118, 72, 44), 0.42 * ss(0.45, 0.72, 0.6 * mid + 0.4 * fine))[k]
    c[k] = mix(c, (122, 118, 108), 0.40 * ss(4.0, 0.5, mm) * ss(0.3, 0.65, mid) * (kind == 'Track'))[k]
    relief += k * 0.0009 * (fine - 0.5)
    # oil under the caps, fuel down the drums, soot behind the exhausts
    oil = fixed * ss(0.52, 0.72, 0.6 * noise(p * (1, 0.3, 1), 24, 14) + 0.4 * mid) * behind * up * 0.32
    k = np.char.startswith(frame, 'nadrz')
    if k.any():
        cap = np.min([np.abs(z - at(b_ + 90)) for _, _, b_ in plan.DRUMS.values()], 0)
        oil = np.maximum(oil, k * ss(0.13, 0.02, cap + 0.05 * (run - 0.5)) * 0.60)
        c[k] = mix(c, DARK, 0.25 * ss(0.60, 0.30, noise(p, 7, 15)))[k]
        relief += k * 0.004 * noise(p, 6, 16)                   # dents
    c = mix(c, (36, 32, 25), oil * use)
    ex, ey, ez = plan.STUBS
    soot = fixed * ss(0.55, 0.05, np.hypot(np.hypot(ax - ex / 1e3, y - low(ey)), np.maximum(z - at(ez), 0) * 3 + np.maximum(at(ez - 190) - z, 0) * 0.55))
    c = mix(c, (26, 25, 23), 0.80 * soot * (0.6 + 0.6 * mid).clip(0, 1))
    k = np.char.startswith(part, 'BARREL01_00__brake')          # powder on the muzzle brake
    c[k] = mix(c, (38, 36, 32), 0.60 * ss(0.25, 0.65, 0.5 * mid + 0.5 * fine))[k]
    r0, r1 = plan.BRAKE                                          # and all black within
    k &= np.hypot(x - shape.GUN[0] / 1e3, y - low(shape.GUN[1])) < (r0 + 0.35 * (r1 - r0)) / 1e3
    k &= z < at(shape.MUZZLE - 12)
    c = mix(c, (17, 16, 15), 0.88 * k)

    # ---- wheels: the rims bare from the track, ribs and bolts that the far levels have not
    r, a = np.hypot(y, z), np.arctan2(y, z)
    k = np.char.startswith(frame, 'Cylinder')
    if k.any():
        near = np.min([np.abs(z - at(q)) for q in shape.ROLLERS[0]], 0)
        r = np.where(k, np.hypot(y - low(shape.ROLLERS[1]), near), r)
    size = np.select([k, frame == 'SPR', frame == 'IDL'], [shape.ROLLER, shape.SPROCKET, shape.IDLER], shape.WHEEL) / 1e3
    bare = rolling & P & (r > size - 0.014) & (r > 0.1)
    c[bare] = mix(c, (126, 118, 104), 0.72 * ss(0.2, 0.55, 0.5 * mid + 0.5 * fine))[bare]
    for f_, count, r0, r1 in (('ROA', 24, 0.128, 0.236), ('IDL', 12, 0.128, 0.236)):
        k = (frame == f_) & (piece == 'rim') & (level > 0) & (np.abs(n[:, 0]) > 0.6) & (r > r0) & (r < r1)
        w = np.abs((np.degrees(a) * count / 360) % 1 - 0.5) * 2 * np.pi * r / count
        c[k] = np.where((w < 0.012)[:, None], c * 1.10, c * 0.52)[k]
    k = (frame == 'SPR') & (piece == 'rings') & (level > 1) & (r > 0.30)
    c[k] = np.where((np.abs((np.degrees(a) * 14 / 360) % 1 - 0.5) > 0.27)[:, None], c * 0.45, c)[k]
    k = ~fixed & (piece == 'hub') & P                           # grease and dust on the caps
    c[k] = mix(c, (44, 39, 30), 0.35 * ss(0.5, 0.7, mid))[k]
    k = kind == 'Lens'
    c[k] = mix(c * (0.80 + 0.25 * mid)[:, None], (66, 62, 52), 0.5 * ss(0.5, 0.8, 0.5 * mid + 0.5 * fine))[k]

    # ---- dust and mud: thrown up by the tracks, lying on what is flat
    lowly = np.where(fixed, ss(1.10, 0.35, y), 0.62)
    much = np.where(np.isin(kind, ('Lens', 'Dark')), 0.4, 1.0) * np.where(frame == 'BARREL01_00', 0.4, 1.0)
    amount = (0.05 + 0.50 * lowly * ss(0.10, 0.75, 0.5 * big + 0.5 * mid) + 0.18 * up * ss(0.30, 0.75, mid)) * much
    amount += 0.20 * np.isin(piece, ('wing', 'flap', 'lips')) * ss(0.25, 0.7, 0.5 * big + 0.5 * mid)
    splash = ss(0.60, 0.74, 0.5 * noise(p, 45, 11) + 0.5 * fine) * lowly * much
    dust = np.clip(amount + 0.28 * splash, 0, 0.85) * (0.5 + 0.5 * np.clip(ao, 0, 1))
    c = mix(c, DUST * (0.84 + 0.25 * fine[:, None]), dust)
    relief += 0.0012 * splash * fine
    c = mix(c, (48, 42, 33), 0.50 * (fixed & (ny < -0.5) & (y < 1.2)))

    # ---- grime in the corners, light from above
    c = mix(c, np.array(DARK, float) * 0.45, 0.50 * ss(0.55, 0.10, ao))
    c *= ((0.34 + 0.66 * ao ** 1.05) * (0.95 + 0.13 * ny))[:, None]
    shine = np.clip(n @ np.array((-0.3, 0.85, 0.42)), 0, 1) ** 9 * ao
    c += (shine * np.where(P, 7, 2))[:, None] * np.array((1.0, 0.99, 0.94))

    if keep is not None:
        light, rough = np.full(len(p), 0.10), np.full(len(p), 0.75)
        for k_, l, r_ in (('Paint', 0.12, 0.68), ('Wheel', 0.12, 0.70), ('Track', 0.24, 0.52), ('Muffler', 0.07, 0.85), ('Steel', 0.32, 0.46), ('Dark', 0.05, 0.80), ('Rubber', 0.07, 0.72), ('Lens', 0.60, 0.20)):
            light[kind == k_], rough[kind == k_] = l, r_
        light = np.where(P, light * (0.75 + 0.5 * mid) + 0.10 * rub, light * (0.80 + 0.4 * mid))
        light = light * (1 - 0.65 * np.clip(chip + spot + rust, 0, 1) * use) * (1 - 0.8 * soot)
        light += (0.55 - light) * 0.85 * metal + (0.40 - light) * 0.6 * bare + (0.30 - light) * 0.7 * oil * use
        rough = rough - 0.12 * rub * use + 0.18 * np.clip(rust + chip, 0, 1) * use - 0.18 * metal - 0.15 * bare - 0.25 * oil * use + 0.14 * (fine - 0.5)
        light *= (1 - 0.85 * np.clip(dust * 1.3, 0, 1)) * (1 - 0.95 * slot) * np.clip(ao, 0, 1) ** 0.8
        rough += 0.25 * dust
        keep['light'] = np.repeat(light[:, None], 3, 1)
        keep['gloss'] = np.clip(-0.4 * np.log2(np.clip(rough, 0.16, 1)), 0, 1)      # docs/Weapon_Pipeline.md: the gloss for a roughness
        keep['relief'] = relief + P * 0.00012 * (grit - 0.5)
    return c


def burnt(p, n, ids, names, ao, d, noise, letters, look=LOOK, keep=None):
    """The same after the fire: soot, bare rust, ash on top."""
    c = painted(p, n, ids, names, ao, d, noise, letters)
    noise = askew(noise)
    big, mid, fine = noise(p, 4, 20), noise(p, 17, 21), noise(p, 95, 22)
    soft = 0.5 * big + 0.3 * mid + 0.2 * fine
    c = c * 0.42
    rust = np.stack((92 + 30 * fine, 52 + 18 * fine, 30 + 8 * fine), 1) * (0.35 + 0.65 * ao)[:, None]
    c = mix(c, rust * 0.80, 0.72 * ss(0.42, 0.64, soft))
    c = mix(c, (15, 14, 13), 0.70 * ss(0.50, 0.68, 0.6 * noise(p, 6, 23) + 0.4 * mid))
    c = mix(c, (96, 92, 86), 0.34 * np.clip(n[:, 1], 0, 1) * ss(0.52, 0.75, 0.5 * mid + 0.5 * fine) * ao)
    return c
