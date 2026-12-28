"""What is painted where on the Jeeps (tools/build_jeep.py): paint, dust, wear, rust, dials, plates, the star and the number.

Places are in metres in the game's axes (x right, y up, z ahead), in the vehicle or about a moving part's own frame.
Colours are 0 to 255. The game has no light of its own for gloss or dirt, so all of it is in the texture.
"""
import numpy as np

from surf import near, ss

MOVING = ('WHEEL', 'SWHEEL', 'AXLE', 'DIFF')
GAUGES = [(-0.100, 0.800, 0.046), (-0.176, 0.826, 0.027), (-0.166, 0.765, 0.027), (-0.024, 0.826, 0.027), (-0.034, 0.765, 0.027)]
NUMBER = 'U.S.A. 20187443'


class Look:
    """The colours of a paint and what is on it."""

    def __init__(self, **k):
        self.__dict__.update(k)


US = Look(paint=(90, 88, 63), inside=(84, 82, 59), chassis=(54, 52, 42), canvas=(122, 110, 78), bleached=(118, 114, 82), streak=(52, 50, 34),
          seam=(34, 33, 24), seam_lit=(128, 126, 94), screw=(36, 34, 25), rubbed=(134, 131, 98), chip=(72, 58, 44), scuff=(118, 112, 96),
          dust=(134.0, 118, 88), marks=1.0, under=0.0, grime=0.0, sprayed=(), bars=())
# Sand sprayed over the olive drab, which shows where it is worn; the old number is only just to be seen. `sprayed`: parts of another
# kind that got the paint too; `bars`: the grille's bars that are cut out (x of the first and the last one's edges).
DESERT = Look(paint=(137, 116, 84), inside=(124, 106, 77), chassis=(82, 71, 53), canvas=(128, 112, 78), bleached=(164, 143, 108), streak=(94, 76, 52),
              seam=(58, 47, 33), seam_lit=(168, 148, 114), screw=(62, 51, 36), rubbed=(166, 147, 114), chip=(70, 66, 45), scuff=(104, 92, 70),
              dust=(158.0, 136, 101), marks=0.16, under=1.0, grime=0.42, sprayed=('SWHEEL__column',), bars=((-0.200, 0.014),))


def mix(c, to, k):
    k = np.asarray(k, float)[:, None]
    return c * (1 - k) + np.asarray(to, float) * k


def spots(p, places, reach):
    """For every point the distance to the nearest of `places` and the way there."""
    q = np.asarray(places, float)
    d, s = near(p, q, q + 1e-5, reach)
    way = np.where((s >= 0)[:, None], p - q[np.maximum(s, 0)], 0)
    return d, way


def lines(p, pairs, reach):
    q = np.asarray(pairs, float)
    return near(p, q[:, 0], q[:, 1], reach)[0]


def star(u, v, r):
    """Inside a five pointed star about (0, 0), a point upwards (v)."""
    a = np.arctan2(u, v) % (2 * np.pi / 5)
    a = np.minimum(a, 2 * np.pi / 5 - a)
    d = np.hypot(u, v)
    x, y = d * np.cos(a), d * np.sin(a)
    tip, inner = r, r * 0.381966
    ix, iy = inner * np.cos(np.pi / 5), inner * np.sin(np.pi / 5)
    return (tip - x) * iy - (tip - ix) * y > 0


def writing(im, u, v, width, height):
    """The picture `im` read at u, v (metres from its lower left corner)."""
    hh, ww = im.shape
    x, y = (u / width * ww).astype(int), (v / height * hh).astype(int)
    ok = (x >= 0) & (x < ww) & (y >= 0) & (y < hh)
    out = np.zeros(len(u))
    out[ok] = im[y[ok], x[ok]]
    return out


def bolt_places():
    """Heads of screws and rivets on the body (x, y, z)."""
    q = []
    for s in (-1, 1):
        q += [(s * 0.743, 0.325, z) for z in np.arange(-0.60, 0.13, 0.105)]
        q += [(s * 0.743, 0.885, z) for z in np.arange(-1.50, -0.70, 0.13)]
        q += [(s * 0.743, 0.425, z) for z in (-1.42, -1.50)]
        q += [(s * x, 0.892, 0.3245) for x in (0.10, 0.30, 0.50)] + [(s * x, 0.722, 0.3245) for x in (0.08, 0.28, 0.50)]
        q += [(s * 0.55, 0.687, z) for z in np.arange(0.80, 1.42, 0.12)]
        q += [(s * 0.60, y, 1.468) for y in ()]
        q += [(s * x, 0.36, 1.468) for x in (0.05, 0.17, 0.29)]
        q += [(s * 0.12, 0.427, z) for z in np.arange(-0.50, 0.30, 0.10)]
        q += [(s * x, 0.446, z) for x in (0.42,) for z in np.arange(-1.55, -0.55, 0.16)]
        q += [(s * 0.70, 0.713, z) for z in np.arange(-1.55, -0.62, 0.155)]
        q += [(s * x, 0.918, z) for x in (0.43,) for z in (0.66, 0.70)]
        q += [(s * x, y, -1.613) for x in (0.68,) for y in (0.45, 0.62, 0.86)]
        q += [(s * x, 0.355, 1.7975) for x in (0.46, 0.62)]
    return q


def seams():
    """Joints of the body's sheets."""
    q = []
    for s in (-1, 1):
        q += [((s * 0.744, 0.30, -0.44), (s * 0.744, 0.76, -0.44)), ((s * 0.744, 0.40, -1.505), (s * 0.744, 0.90, -1.505)),
              ((s * 0.744, 0.525, 0.155), (s * 0.744, 0.30, 0.155)), ((s * 0.744, 0.68, -0.72), (s * 0.744, 0.895, -0.72))]
        q += [((s * 0.14, 0.33, -0.54), (s * 0.14, 0.33, 0.60)), ((s * 0.45, 0.443, -0.56), (s * 0.45, 0.443, -1.59))]
        q += [((s * 0.36, 0.918, 0.615), (s * 0.30, 0.918, 1.49))]
        q += [((s * 0.47, 0.42, -1.614), (s * 0.47, 0.90, -1.614))]
    q += [((-0.6, 0.919, 0.609), (0.6, 0.919, 0.609)), ((-0.48, 0.725, 0.324), (-0.48, 0.70, 0.324)), ((-0.62, 0.327, -0.10), (0.62, 0.327, -0.10)),
          ((-0.44, 0.443, -1.02), (0.44, 0.443, -1.02)), ((0.0, 0.918, 0.62), (0.0, 0.918, 1.49))]
    return q


def askew(noise):
    """The noise turned out of the axes: along flat sheets its cells would show as a chequered pattern."""
    q = np.linalg.qr(np.array([(0.61, 0.34, 0.72), (-0.55, 0.83, 0.08), (0.57, 0.44, -0.69)]))[0]
    return lambda p, s, seed=0: noise(p @ q, s, seed)


def painted(p, n, ids, names, ao, d, noise, letters, look=US):
    noise = askew(noise)
    part = np.array([x[0] for x in names])[ids]
    kind = np.array(['OliveDrab' if x[0] in look.sprayed else x[1] for x in names])[ids]
    fixed = ~np.isin(np.char.partition(part.astype(str), '__')[:, 0], MOVING)
    x, y, z = p.T
    mm = d * 1e3
    big, mid, fine, grit = noise(p, 5, 0), noise(p, 24, 1), noise(p, 110, 2), noise(p, 520, 3)
    run = noise(p * (1, 0.09, 1), 70, 4)                       # what rain leaves on standing sheets
    c = np.zeros((len(p), 3))
    base = {'OliveDrab': look.paint, 'Inside': look.inside, 'Chassis': look.chassis, 'Steel': (86, 83, 78), 'Canvas': look.canvas,
            'Rubber': (45, 43, 40), 'Wood': (122, 90, 56), 'Lens': (168, 170, 158), 'Red': (112, 20, 15), 'Black': (38, 37, 35)}
    for k, v in base.items():
        c[kind == k] = v
    od = np.isin(kind, ('OliveDrab', 'Inside'))
    metal = od | np.isin(kind, ('Chassis', 'Steel', 'Black'))
    up = np.clip(n[:, 1], 0, 1)

    # ---- the paint itself: uneven, bleached above, darker where hands and water were
    c *= (0.86 + 0.20 * big + 0.12 * mid + 0.05 * (grit - 0.5))[:, None]
    c[od] = mix(c, look.bleached, 0.30 * up * ss(0.35, 0.75, 0.6 * big + 0.4 * mid))[od]
    streak = ss(0.62, 0.9, run) * (1 - up) * (np.abs(n[:, 1]) < 0.5)
    c[od] = mix(c, look.streak, 0.34 * streak)[od]

    if look.under:                                              # thin places, where the olive drab comes through
        c[od] = mix(c, (84, 66, 44), look.grime * ss(0.46, 0.80, 0.50 * noise(p, 8, 14) + 0.35 * mid + 0.15 * fine))[od]
        thin = ss(0.56, 0.70, 0.55 * noise(p, 13, 12) + 0.30 * mid + 0.15 * fine) * np.where(kind == 'Inside', 0.65, 0.40)
        c[od] = mix(c, (88, 84, 59), thin)[od]

    # ---- number, stars
    onhood = part == 'Object03__bonnet'
    white = np.zeros(len(p))
    top = onhood & (n[:, 1] > 0.75)
    r = np.hypot(x, z - 1.06)
    gap = np.abs(((np.degrees(np.arctan2(x, z - 1.06)) + 30) % 60) - 30) < 3.2
    white[top & (star(x, z - 1.06, 0.205) | ((r > 0.222) & (r < 0.262) & ~gap))] = 1
    side = (np.abs(x) > 0.735) & fixed & (part == 'telo__tub') & (np.abs(n[:, 0]) > 0.8)
    white[side & (np.sign(x) * n[:, 0] > 0) & star(z + 1.33, y - 0.790, 0.085)] = 1
    if onhood.any():
        im = letters(NUMBER)
        hh = 0.058
        ww = hh * im.shape[1] / im.shape[0]
        for s in (-1, 1):
            k = onhood & (s * n[:, 0] > 0.7)
            u = (z[k] - 1.065) * s + ww / 2
            white[k] = np.maximum(white[k], writing(im, u, y[k] - 0.772, ww, hh))
    worn = ss(0.30, 0.55, 0.45 * mid + 0.35 * fine + 0.2 * grit) * 0.35 + 0.60
    c = mix(c, (190, 188, 172), white * worn * (0.75 + 0.25 * big) * look.marks)

    # ---- joints, screws
    if fixed.any() and od.any():
        k = np.flatnonzero(od & fixed)
        s = lines(p[k], seams(), 0.012) * 1e3
        c[k] = mix(mix(c[k], look.seam, 0.62 * ss(2.4, 0.8, s)), look.seam_lit, 0.22 * ss(3, 4, s) * ss(7, 5, s))
        s, way = spots(p[k], bolt_places(), 0.016)
        s = s * 1e3
        c[k] = mix(c[k], look.screw, 0.55 * ss(10.5, 8, s) * ss(6, 7.5, s))
        lit = np.clip(way[:, 1] + 0.4 * way[:, 2], -0.006, 0.006) / 0.006
        c[k] = np.where((s < 7)[:, None], c[k] * (1.06 + 0.30 * lit)[:, None], c[k])
    # pressed ribs of the rear floor and bars of the seats are shape; the grille's slots are open

    # ---- wear on the edges: rubbed paint, then chips to primer and steel
    rub = ss(6.5, 1.0, mm) * ss(0.25, 0.7, 0.6 * mid + 0.4 * fine)
    c[od] = mix(c, look.rubbed, 0.42 * rub)[od]
    chip = ss(0.60, 0.70, 0.40 * mid + 0.35 * fine + 0.25 * grit + 0.16 * ss(4.5, 0.4, mm)) * ss(5.5, 1.2, mm)
    c[od] = mix(c, look.chip, 0.85 * chip)[od]
    bare = chip * ss(0.45, 0.65, grit) * ss(2.2, 0.6, mm)
    c[od] = mix(c, (138, 134, 126), 0.65 * bare)[od]
    steel = np.isin(kind, ('Steel', 'Black'))
    c[steel] = mix(c, (142, 138, 130), 0.55 * ss(3.2, 0.5, mm) * ss(0.3, 0.6, mid))[steel]
    # places hands, boots and stores rub: door sills, tops of the wheel boxes, floor
    feet = np.isin(part, ('telo__floor', 'telo__toe', 'telo__tunnel', 'telo__rearfloor', 'telo__ribs', 'telo__lids', 'telo__step'))
    sill = (part == 'telo__tub') & (y > 0.47) & (y < 0.56) & (z < 0.2) & (z > -0.3)
    scuff = ss(0.45, 0.80, 0.5 * noise(p * (1, 1, 0.35), 60, 6) + 0.5 * fine) * (feet * 0.40 + sill * 0.8)
    c = mix(c, look.scuff, 0.55 * scuff)
    # rust where water stands and stones hit
    rust = ss(0.66, 0.80, 0.55 * mid + 0.45 * fine) * (0.15 + 0.5 * ss(0.62, 0.32, y) * fixed + 0.35 * ss(4, 0.5, mm))
    c[metal] = mix(c, (94, 58, 34), 0.50 * rust)[metal]

    # ---- cloth, wood, rubber
    k = kind == 'Canvas'
    if k.any():
        weave = 0.5 + 0.25 * np.sin(p[k] @ (2900, 0, 0)) + 0.25 * np.sin(p[k] @ (0, 2100, 2100))
        q = c[k] * (0.90 + 0.14 * weave)[:, None]
        q = mix(q, (74, 62, 42), 0.45 * ss(0.5, 0.75, 0.6 * mid[k] + 0.4 * big[k]))
        q = mix(q, (150, 138, 104), 0.35 * ss(9, 2, mm[k]) * ss(0.3, 0.6, fine[k]))
        c[k] = q
    k = kind == 'Wood'
    c[k] = (c * (0.72 + 0.5 * noise(p * (1, 1, 0.05), 240, 8))[:, None])[k]
    c[k] = mix(c, (70, 58, 42), 0.35 * mid)[k]
    k = kind == 'Rubber'
    if k.any():
        r = np.hypot(y, z)
        tyre = np.char.startswith(part.astype(str), 'WHEEL') & k
        for at in (0.247, 0.291, 0.300):
            c[tyre] = mix(c, (24, 23, 21), 0.55 * ss(0.0022, 0.0008, np.abs(r - at)))[tyre]
        tread = tyre & (r > 0.334)
        c[tread] = mix(c, (92, 86, 76), 0.55 * ss(0.3, 0.6, 0.5 * mid + 0.5 * fine))[tread]
        ditch = tyre & (r <= 0.331) & (r > 0.318)
        c[ditch] *= 0.62
        flat = tyre & (np.array([v[2] for v in names])[ids] > 0) & (r > 0.318)      # far levels: the lugs are paint
        a = np.arctan2(y, z) / (2 * np.pi) * 24 + 0.5 * (x > -0.0135)
        c[flat] = np.where(((a % 1) < 0.42)[:, None], c * 0.45, c * 1.15)[flat]

    # ---- glass: headlights with their flutes, red lamps, mirror
    k = part == 'telo__lenses'
    if k.any():
        u, v = np.abs(x[k]) - 0.400, y[k] - 0.783
        r = np.hypot(u, v) / 0.076
        q = np.full((k.sum(), 3), (150.0, 153, 142)) * (0.80 + 0.20 * np.sin(u * 900))[:, None]
        q = mix(q, (232, 232, 218), 0.75 * ss(0.42, 0.10, np.hypot(u + 0.018, v - 0.022) / 0.076))
        q = mix(q, (66, 66, 60), 0.75 * ss(0.62, 1.0, r))
        q = mix(q, (212, 212, 198), 0.45 * ss(0.10, 0.0, np.abs(r - 0.66)) * (v < -0.01))
        c[k] = q
    k = part == 'Line40__lampglass'
    c[k] = mix(c, (52, 52, 47), 0.75 * ss(0.02, 0.055, np.hypot(x + 0.640, y - 0.762)))[k]
    k = part == 'Box09__mirrorglass'
    c[k] = np.stack((116 + 500 * (y[k] - 1.01), 124 + 520 * (y[k] - 1.01), 128 + 560 * (y[k] - 1.01)), 1)
    k = kind == 'Red'
    c[k] = mix(c * (0.8 + 0.35 * np.sin(y * 1500))[:, None], (205, 96, 80), 0.35 * ss(0.62, 0.8, mid))[k]

    # ---- the far levels' grille is one plate: its slots and lamps painted where the near ones have their openings
    k = part == 'telo__grille'
    if k.any():
        far = np.array([v[2] for v in names])[ids[k]] > 1
        u = np.abs((x[k] + 0.031) % 0.062 - 0.031)
        slot = np.hypot(u, np.maximum(np.abs(y[k] - 0.652) - 0.164, 0)) < 0.0185
        for low, high in look.bars:
            slot |= (x[k] > low) & (x[k] < high) & (np.abs(y[k] - 0.656) < 0.134) & far
        c[k] = np.where((slot & (np.abs(x[k]) < 0.27))[:, None], 14.0, c[k])
        r = np.hypot(np.abs(x[k]) - 0.400, y[k] - 0.783)
        c[k] = np.where((r < 0.0835)[:, None], mix(np.full((k.sum(), 3), (150.0, 152, 142)), (40, 40, 36), ss(0.035, 0.080, r)), c[k])

    # ---- dashboard
    k = part == 'telo__gauges'
    if k.any():
        G = np.array(GAUGES)
        which = np.argmin(np.hypot(x[k, None] - G[:, 0], y[k, None] - G[:, 1]) / G[:, 2], 1)
        u, v, R = x[k] - G[which, 0], y[k] - G[which, 1], G[which, 2] - 0.0072
        r, a = np.hypot(u, v) / R, np.degrees(np.arctan2(u, v))
        q = np.full((k.sum(), 3), 20.0)
        q[r > 1.02] = (112, 109, 100)
        face = r < 1
        tick = (np.abs((a + 12) % 24 - 12) < 2.2 * (1 + (which > 0))) & (r > 0.72) & (r < 0.93) & (np.abs(a) < 132)
        q[tick & face] = (214, 212, 196)
        hand = np.array([-104, -38, -62, 20, -24.0])[which]
        ha = np.radians(hand)
        across, along = np.abs(u * np.cos(ha) - v * np.sin(ha)) / R, (u * np.sin(ha) + v * np.cos(ha)) / R
        q[(across < 0.045 + 0.03 * (which > 0)) & (along > -0.16) & (along < 0.70)] = (226, 224, 208)
        q[(r < 0.11)] = (60, 58, 54)
        window = (which == 0) & (np.abs(u) < 0.34 * R) & (np.abs(v + 0.40 * R) < 0.10 * R)
        q[window] = np.where(((u[window] * 1e3 + 100) % 5.2 < 1.4)[:, None], 20, 176)
        c[k] = mix(q, (150, 154, 150), 0.16 * ss(0.1, 0.9, v / R + u / R) * face)
    k = part == 'telo__plates'
    if k.any():
        u, v = x[k], y[k]
        row = (v * 1e3) % 7.2
        ink = (row > 2.4) & (row < 4.8) & (noise(np.stack((u, np.floor(v * 1e3 / 7.2), 0 * u), 1) * (1, 0.71, 1), 330, 9) > 0.46)
        q = np.where(ink[:, None], (176, 170, 148), (30, 29, 27)).astype(float)
        q = mix(q, (156, 150, 132), 0.9 * ss(2.6, 1.6, mm[k]))
        c[k] = q
    k = part == 'telo__radiator'
    front = k & (np.abs(n[:, 2]) > 0.8) & (y < 0.83)
    c[front] = np.where((np.sin(x * 1500) * np.sin(y * 700) > 0)[:, None], c * 0.55, c * 1.05)[front]

    k = (part == 'telo__compass') & (n[:, 1] > 0.8) & (y < 0.94)
    if k.any():
        u, v = x[k] + 0.176, z[k] - 0.520
        r, a = np.hypot(u, v), np.degrees(np.arctan2(u, v))
        ink = ((np.abs((a + 5) % 10 - 5) < 1.4) & (r > 0.026)) | (np.abs(r - 0.026) < 0.0008) | (np.abs(r - 0.0345) < 0.0008)
        c[k] = np.where(((r < 0.035) & ~ink)[:, None], (186.0, 180, 160), c[k])

    # ---- dirt: dust from the road below, on what lies flat, mud behind the wheels
    dust = np.array(look.dust)
    low = np.where(fixed, ss(0.66, 0.30, y), 0.62)
    outside = np.where(np.isin(kind, ('Lens', 'Black')), 0.35, 1.0) * np.where(part == 'telo__gauges', 0.2, 1.0) * np.where(part == 'telo__plates', 0.3, 1)
    amount = (0.10 + 0.42 * low * ss(0.15, 0.75, 0.5 * big + 0.5 * mid) + 0.16 * up * ss(0.35, 0.7, mid)) * outside
    amount += 0.30 * feet * ss(0.15, 0.85, 0.5 * mid + 0.5 * big)
    amount = np.where((kind == 'Rubber') & ~fixed, amount * np.where(np.hypot(y, z) > 0.334, 0.8, 1.05), amount)
    splash = ss(0.60, 0.74, 0.5 * noise(p, 45, 11) + 0.5 * fine) * low * outside
    c = mix(c, dust * (0.86 + 0.25 * fine[:, None]), np.clip(amount + 0.32 * splash, 0, 0.85) * (0.55 + 0.45 * np.clip(ao, 0, 1)))
    # ---- grime in the corners, light from above
    c = mix(c, (30, 27, 20), 0.50 * ss(0.55, 0.12, ao))
    c *= ((0.30 + 0.70 * ao ** 1.1) * (0.93 + 0.17 * n[:, 1]))[:, None]
    gloss = np.clip(n @ (np.array((-0.3, 0.85, 0.42)) / 1.0), 0, 1) ** 8 * ao
    c += (gloss * np.where(od, 15, np.where(steel, 26, 5)))[:, None] * np.array((1.0, 0.99, 0.93))
    return c


def burnt(p, n, ids, names, ao, d, noise, letters, look=US):
    """The same after the fire: soot, bare rust, ash on top, a rest of paint low on the sides."""
    c = painted(p, n, ids, names, ao, d, noise, letters, look)
    noise = askew(noise)
    kind = np.array([x[1] for x in names])[ids]
    big, mid, fine = noise(p, 4, 20), noise(p, 17, 21), noise(p, 95, 22)
    soft = 0.5 * big + 0.3 * mid + 0.2 * fine
    c = c * 0.26
    rust = np.stack((92 + 30 * fine, 52 + 18 * fine, 30 + 8 * fine), 1) * (0.35 + 0.65 * ao)[:, None]
    metal = ~np.isin(kind, ('Canvas', 'Rubber', 'Wood'))
    c = mix(c, rust * 0.62, np.where(metal, 0.70 * ss(0.42, 0.66, soft), 0.04))
    c = mix(c, (15, 14, 13), 0.80 * ss(0.50, 0.68, 0.6 * noise(p, 6, 23) + 0.4 * mid))
    c = mix(c, (96, 92, 86), 0.34 * np.clip(n[:, 1], 0, 1) * ss(0.52, 0.75, 0.5 * mid + 0.5 * fine) * ao)
    return c
