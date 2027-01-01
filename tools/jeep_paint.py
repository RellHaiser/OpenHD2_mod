"""What is painted where on the Jeeps (tools/build_jeep.py): paint, dust, wear, rust, dials, plates, the star and the number.

Places are in metres in the game's axes (x right, y up, z ahead), in the vehicle or about a moving part's own frame.
Colours are 0 to 255. The game has no light of its own for gloss or dirt, so all of it is in the texture. `keep` gets what the normal and
specular maps are made of, for every texel: relief in metres, the highlight's colour and its gloss (build_jeep.surface).
"""
import numpy as np

from surf import near, ss

MOVING = ('WHEEL', 'SWHEEL', 'AXLE', 'DIFF')
GAUGES = [(-0.100, 0.800, 0.046), (-0.176, 0.826, 0.027), (-0.166, 0.765, 0.027), (-0.024, 0.826, 0.027), (-0.034, 0.765, 0.027)]
NUMBER = 'U.S.A. 20187443'


class Look:
    """The colours of a paint and what is on it."""
    white, dusty, number, bumper, deep, emblem = 0.0, 1.0, NUMBER, None, 1.0, None        # deep: how much of `deeper` goes into the maps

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
# The Ardennes: whitewash over the olive drab, by brush and round the number, which boots, hands and rain take off again.
WINTER = Look(**{**US.__dict__, 'deep': 0.0, 'white': 1.0, 'dusty': 0.50, 'dust': (100.0, 91, 76), 'canvas': (112, 104, 76), 'number': 'U.S.A. 20394716', 'bumper': 'HQ-21'})
# The one with its hood up in summer (la_JeepK): the US Jeep's paint, cloth that sun and rain have bleached unevenly.
HOODED = Look(**{**US.__dict__, 'deep': 0.0, 'canvas': (108, 104, 76), 'number': 'U.S.A. 20215377', 'bumper': 'HQ-9'})
# The hood (source_models/JeepWinter.sculta): z, and the height of its lower edge at the sides
HOOD_EDGE = np.array([(-1.616, 1.598), (-1.500, 1.592), (-1.230, 1.566), (-1.080, 1.566), (-0.930, 1.578), (-0.780, 1.594), (-0.610, 1.558), (-0.450, 1.530), (-0.280, 1.505), (-0.110, 1.481),
                      (0.050, 1.465), (0.200, 1.447), (0.336, 1.434)])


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


def deeper(p, part, kind, fixed, mm, noise, white, splash, rust, mid, fine):
    """More relief for the maps, in metres: edges that are not knife sharp, sheet that is not quite flat, mud, seams, the tyres' sides."""
    od, r = np.isin(kind, ('OliveDrab', 'Inside')), np.hypot(p[:, 1], p[:, 2])
    hard = od | np.isin(kind, ('Chassis', 'Steel', 'Black'))
    out = -0.0006 * ss(3.5, 0.3, mm) * hard
    out += od * fixed * (0.0010 * (noise(p, 7, 81) - 0.5) + 0.0002 * (mid - 0.5))
    out += 0.00012 * white * ss(0.25, 0.45, 0.5 * mid + 0.5 * fine)
    out += 0.0007 * splash * (0.4 + 0.6 * fine) * np.where(fixed, 1.0, 0.4)
    out -= 0.0002 * hard * rust * fine
    k = kind == 'Canvas'                                        # a seam along the edges, and the edge drawn in
    out -= k * (0.0009 * ss(1.6, 0.3, np.abs(mm - 5.6)) + 0.0010 * ss(2.5, 0.0, mm))
    k = kind == 'Wood'
    out -= k * (0.0004 * noise(p * (1, 1, 0.05), 240, 8) + 0.0006 * ss(3.0, 0.3, mm))
    tyre = (kind == 'Rubber') & np.char.startswith(part.astype(str), 'WHEEL')
    for at in (0.247, 0.291, 0.300):
        out -= tyre * 0.0012 * ss(0.0030, 0.0008, np.abs(r - at))
    out += tyre * (0.0005 * (fine - 0.5) - 0.0008 * ss(4.0, 0.3, mm) * (r > 0.31))
    return out


def painted(p, n, ids, names, ao, d, noise, letters, look=US, keep=None):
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
    relief, wash, thin = (np.zeros(len(p)) for _ in range(3))   # (what only the maps, the winter and the desert need)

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
        im = letters(look.number)
        hh = 0.058
        ww = hh * im.shape[1] / im.shape[0]
        for s in (-1, 1):
            k = onhood & (s * n[:, 0] > 0.7)
            u = (z[k] - 1.065) * s + ww / 2
            white[k] = np.maximum(white[k], writing(im, u, y[k] - 0.772, ww, hh))
    spared = np.zeros(len(p))                                    # where the brush went round a number
    ragged = 0.030 * (noise(p, 26, 61) - 0.5)
    if look.white:
        white[top | side] *= 0.45                                  # the stars show through at most
        k = onhood & (np.abs(n[:, 0]) > 0.7)
        half = 0.029 * letters(look.number).shape[1] / 96.0
        spared[k] = ss(0.008, -0.004, np.maximum(np.abs(z[k] - 1.065) - half - 0.022, np.abs(y[k] - 0.801) - 0.040) + ragged[k])
    if look.bumper:
        k = (part == 'Box02__bar') & (n[:, 2] > 0.7)
        im = letters(look.bumper)
        ww = 0.066 * im.shape[1] / im.shape[0]
        white[k] = writing(im, ww / 2 - (x[k] + 0.50), y[k] - 0.323, ww, 0.066)
        spared[k] = ss(0.008, -0.004, np.abs(x[k] + 0.50) - ww / 2 - 0.030 + ragged[k])
    worn = ss(0.30, 0.55, 0.45 * mid + 0.35 * fine + 0.2 * grit) * 0.35 + 0.60
    c = mix(c, (190, 188, 172), white * worn * (0.75 + 0.25 * big) * look.marks)

    # ---- whitewash: thin, brushed on, washed off again by boots, hands and rain
    if look.white:
        within = (part == 'telo__tub') & (((np.abs(x) > 0.70) & (x * n[:, 0] < 0)) | ((z < -1.55) & (n[:, 2] > 0.2))) | np.isin(part, ('telo__dash', 'telo__brackets', 'SWHEEL__column', 'Vzpera01__bow', 'Vzpera02__bow')) | (part == 'telo__cowl') & (ao < 0.25)
        out = (kind == 'OliveDrab') & ~within
        strokes = noise(np.stack((x * 0.35, y, z * 0.25), 1), 60, 62)
        wash = ss(0.66, 0.50, 0.40 * noise(p, 3.1, 63) + 0.26 * mid + 0.20 * fine + 0.10 * strokes + 0.10 * ss(14, 0, mm) + 0.18 * (run - 0.5) * (up < 0.5))
        wash *= (0.80 + 0.20 * strokes) * (1 - spared) * out * np.where(np.char.startswith(part.astype(str), 'WHEEL'), 0.75, 0.94)
        c = mix(c, np.array((192.0, 192, 184)) * (0.87 + 0.12 * mid + 0.12 * fine)[:, None], 0.90 * wash)
        relief += 0.00016 * wash * (0.6 + 0.8 * strokes)

    # ---- joints, screws
    if fixed.any() and od.any():
        k = np.flatnonzero(od & fixed)
        s = lines(p[k], seams(), 0.012) * 1e3
        c[k] = mix(mix(c[k], look.seam, 0.62 * ss(2.4, 0.8, s)), look.seam_lit, 0.22 * ss(3, 4, s) * ss(7, 5, s))
        relief[k] -= 0.0012 * ss(2.8, 0.8, s)
        s, way = spots(p[k], bolt_places(), 0.016)
        s = s * 1e3
        c[k] = mix(c[k], look.screw, 0.55 * ss(10.5, 8, s) * ss(6, 7.5, s))
        lit = np.clip(way[:, 1] + 0.4 * way[:, 2], -0.006, 0.006) / 0.006
        c[k] = np.where((s < 7)[:, None], c[k] * (1.06 + 0.30 * lit)[:, None], c[k])
        relief[k] += 0.0022 * np.sqrt(np.clip(1 - (s / 7) ** 2, 0, 1))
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
    relief -= 0.00025 * od * chip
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
        relief[k] += 0.00035 * (weave - 0.5) + 0.0016 * (noise(p[k], 30, 64) - 0.5)
    k = np.char.startswith(part.astype(str), 'Roof__')
    if k.any():
        c[k], relief[k] = hood(p[k], n[k], part[k], np.array([v[2] for v in names])[ids[k]], noise, look)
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
    cloth = np.char.startswith(part.astype(str), 'Roof__')
    dust = np.array(look.dust)
    low = np.where(fixed, ss(0.66, 0.30, y), 0.62)
    outside = np.where(np.isin(kind, ('Lens', 'Black')), 0.35, 1.0) * np.where(part == 'telo__gauges', 0.2, 1.0) * np.where(part == 'telo__plates', 0.3, 1)
    amount = (0.10 + 0.42 * low * ss(0.15, 0.75, 0.5 * big + 0.5 * mid) + 0.16 * up * ss(0.35, 0.7, mid)) * outside
    amount += 0.30 * feet * ss(0.15, 0.85, 0.5 * mid + 0.5 * big)
    amount = np.where((kind == 'Rubber') & ~fixed, amount * np.where(np.hypot(y, z) > 0.334, 0.8, 1.05), amount)
    amount *= look.dusty * np.where(cloth, 0.3, 1.0)
    splash = ss(0.60, 0.74, 0.5 * noise(p, 45, 11) + 0.5 * fine) * low * outside
    c = mix(c, dust * (0.86 + 0.25 * fine[:, None]), np.clip(amount + 0.32 * splash, 0, 0.85) * (0.55 + 0.45 * np.clip(ao, 0, 1)))
    snow = np.zeros(len(p))
    if look.white:                                                 # snow: lying where nobody treads, thrown up by the wheels
        open_ = np.isin(part, ('Object03__bonnet', 'telo__cowl', 'telo__rim', 'Line40__wing', 'Line43__wing', 'Box02__bar', 'Roof__top', 'telo__can', 'telo__rearframe', 'telo__canrack', 'Line40__lamp', 'telo__lamprings'))
        snow = 0.90 * open_ * ss(0.55, 0.85, n[:, 1]) * ss(0.50, 0.66, 0.45 * noise(p, 6, 71) + 0.35 * mid + 0.2 * np.clip(ao, 0, 1)) * (1 - 0.6 * spared)
        thrown = np.char.startswith(part.astype(str), 'WHEEL') | fixed & ~cloth & (y < 0.52) & ~np.isin(kind, ('Inside', 'Canvas'))
        snow = np.maximum(snow, 0.42 * thrown * ss(0.47, 0.66, 0.35 * noise(p, 9, 73) + 0.35 * mid + 0.3 * fine))
        caught = (kind == 'Rubber') & ~fixed & (np.hypot(y, z) < 0.332) & (np.hypot(y, z) > 0.316)
        snow = np.maximum(snow, 0.55 * caught * ss(0.40, 0.60, mid))
        c = mix(c, np.array((212.0, 216, 220)) * (0.90 + 0.12 * fine)[:, None], snow)
        relief += 0.0014 * snow * (0.6 + 0.8 * mid)
    # ---- grime in the corners, light from above
    c = mix(c, (30, 27, 20), 0.50 * ss(0.55, 0.12, ao))
    c *= ((0.30 + 0.70 * ao ** 1.1) * (0.93 + 0.17 * n[:, 1]))[:, None]
    gloss = np.clip(n @ (np.array((-0.3, 0.85, 0.42)) / 1.0), 0, 1) ** 8 * ao
    c += (gloss * np.where(od, 15, np.where(steel, 26, 5)))[:, None] * np.array((1.0, 0.99, 0.93))
    if keep is not None:
        # The highlight, dark as the picture has one of its own: strength and roughness by what the texel is of
        light, rough = np.full(len(p), 0.10), np.full(len(p), 0.75)
        for k_, l, r in (('OliveDrab', 0.15, 0.62), ('Inside', 0.16, 0.58), ('Wood', 0.07, 0.80), ('Canvas', 0.045, 0.90), ('Rubber', 0.07, 0.72), ('Chassis', 0.10, 0.75),
                         ('Steel', 0.34, 0.45), ('Black', 0.24, 0.42), ('Red', 0.40, 0.28), ('Lens', 0.60, 0.20)):
            light[kind == k_], rough[kind == k_] = l, r
        for k_, l, r in (('Box09__mirrorglass', 0.70, 0.18), ('telo__gauges', 0.45, 0.24)):
            light[part == k_], rough[part == k_] = l, r
        light = np.where(od, light * (0.75 + 0.5 * mid) + 0.10 * rub, light * (0.80 + 0.4 * mid))
        light *= 1 - 0.65 * np.clip(chip + rust, 0, 1) * metal
        light += (0.55 - light) * 0.80 * bare * od
        light *= (1 - 0.55 * wash) * (1 - 0.35 * snow) * (1 - 0.80 * np.clip(amount * 1.2, 0, 1)) * np.clip(ao, 0, 1) ** 0.8
        rough = rough - 0.10 * rub * od + 0.18 * np.clip(rust + chip, 0, 1) * metal - 0.18 * bare * od + 0.22 * wash + 0.20 * np.clip(amount, 0, 1) + 0.14 * (fine - 0.5)
        if look.under:                                             # sprayed sand is dull; the olive drab under it has the older gloss
            sand = od * (1 - thin)
            light, rough = light * (1 - 0.40 * sand), rough + 0.14 * sand
            relief += 0.00010 * sand
        keep['light'] = np.repeat(light[:, None], 3, 1)
        keep['gloss'] = np.clip(-0.4 * np.log2(np.clip(rough, 0.16, 1)), 0, 1)      # docs/Weapon_Pipeline.md: the gloss for a roughness
        if look.deep:
            relief = relief + look.deep * deeper(p, part, kind, fixed, mm, noise, white * look.marks, splash, rust, mid, fine)
        keep['relief'] = relief + od * 0.00012 * (grit - 0.5)
    return c


def hood(p, n, part, level, noise, look):
    """The hood's cloth: hems and seams with their stitches, folds, whitewash outside, bare canvas inside. Returns colours and relief."""
    x, y, z = p.T
    big, mid, fine, grit = noise(p, 4, 80), noise(p, 22, 81), noise(p, 105, 82), noise(p, 520, 83)
    top, back, strap = part == 'Roof__top', part == 'Roof__back', part == 'Roof__straps'
    inner = ((n * (p - (0, 1.25, -0.62))).sum(1) < 0) & ~strap
    relief = np.zeros(len(p))
    # ---- folds: across between the bows, down from the bows' corners, and slack ones at the back
    along = noise(np.stack((x * 0.5, y, z * 3.0), 1), 7, 84)                    # runs across the car
    down = noise(np.stack((x * 3.2, y * 0.45, z * 3.2), 1), 6, 85)             # runs down
    slack = noise(np.stack((x + 0.5 * y, y * 1.6 - 0.3 * np.abs(x), z), 1), 6, 86)
    fold = np.where(top & (np.abs(n[:, 1]) > 0.6), along, np.where(back, 0.55 * down + 0.45 * slack, down))
    at = np.minimum(np.hypot(np.abs(x) - 0.74, z + 0.78), np.hypot(np.abs(x) - 0.72, z + 1.59))
    turn = np.arctan2(np.abs(x) - 0.76, np.minimum(np.abs(z + 0.78), np.abs(z + 1.59)) + 1e-3)
    pull = top * ss(0.42, 0.04, at) * (0.5 + 0.5 * np.sin(turn * 13 + 5 * noise(p, 6, 87)))
    # ---- hems and seams: the distance to the nearest one's middle, and where they are doubled
    edge = np.where(top, y - np.interp(z, HOOD_EDGE[:, 0], HOOD_EDGE[:, 1]), 9.0)
    edge = np.where(top & (np.abs(x) < 0.70), 9.0, edge)
    edge = np.minimum(edge, np.where(top & (z > 0.2), 0.336 - z, 9.0))
    window = np.hypot(np.maximum(np.abs(x) - 0.176, 0), np.maximum(np.abs(y - 1.304) - 0.084, 0)) - 0.042
    edge = np.where(back, np.minimum(window, y - 0.872), edge)
    band = ss(0.036, 0.034, edge) * ~strap                                        # the hem: cloth laid double
    seam = np.where(top, np.minimum(np.minimum(np.abs(z + 0.779), np.abs(z + 1.560)), np.abs(np.abs(x) - 0.470) + 9 * (np.abs(n[:, 1]) < 0.6)), 9.0)
    seam = np.where(back, np.abs(np.abs(x) - 0.470), seam)
    run_ = np.where(np.abs(n[:, 0]) > 0.6, z, x)
    run_ = np.where(back & (np.abs(np.abs(x) - 0.470) < 0.03) | back & (np.abs(x) > 0.18) & (np.abs(x) < 0.26), y, run_)
    run_ = np.where(top & (np.abs(np.abs(x) - 0.470) < 0.03), z, run_)
    stitch = np.zeros(len(p))
    for middle in (np.abs(edge - 0.007), np.abs(edge - 0.028), np.abs(seam - 0.010)):
        stitch = np.maximum(stitch, ss(0.0022, 0.0008, middle) * (np.sin(run_ * 2 * np.pi / 0.0085) > -0.35))
    stitch *= (level == 0) * ~strap
    lap = ss(0.0030, 0.0008, seam) + ss(0.0030, 0.0008, np.abs(edge - 0.036))
    # ---- the cloth
    weave = 0.5 + 0.25 * np.sin((x + z * 0.6) * 2900) + 0.25 * np.sin((y + z * 0.8) * 2500)
    c = np.array(look.canvas, float) * (0.80 + 0.16 * mid + 0.10 * grit + 0.10 * weave)[:, None]
    stains, light = (0.40, 0.28) if look.white else (0.17, 0.13)               # (bare cloth with all of it looks like a camouflage print)
    c = mix(c, (86, 88, 62), stains * ss(0.42, 0.66, big))                      # greener where the sun has not bleached it
    c = mix(c, (62, 56, 40), stains * ss(0.52, 0.74, 0.6 * mid + 0.4 * noise(p, 9, 88)))
    # ---- whitewash: thinner on cloth than on sheet, cracked off along the folds, seams and hems
    crease = np.exp(-((fold - 0.5) / 0.035) ** 2)
    strokes = noise(np.stack((x * 0.30, y, z), 1), 55, 89)
    wash = ss(0.66, 0.46, 0.42 * noise(p, 3.4, 90) + 0.26 * mid + 0.18 * fine + 0.14 * strokes + 0.12 * crease)
    wash *= (0.78 + 0.22 * strokes) * ~inner * np.where(strap, 0.45, 0.95) * (1 - 0.35 * lap) * (look.white > 0)
    c = mix(c, np.array((196.0, 195, 185)) * (0.88 + 0.10 * mid + 0.10 * fine)[:, None], 0.86 * wash)
    c = mix(c, (78, 72, 56), 0.30 * ss(0.62, 0.84, noise(np.stack((x * 2, y * 0.12, z * 2), 1), 24, 91)) * back * ~inner)       # rain that ran down
    # ---- light on the folds, dark below laps, thread
    c *= (1 - light / 2 + light * ss(0.30, 0.70, fold) - 0.13 * pull)[:, None]
    c = mix(c, (44, 40, 30), 0.50 * np.clip(lap, 0, 1) * ~strap)
    c = mix(c, np.where(inner[:, None], (96.0, 90, 66), (150.0, 145, 122)), 0.75 * stitch)
    c[inner] *= (0.86, 0.83, 0.75)                          # (and the shade under it comes on top)
    c[strap] *= (0.88 + 0.16 * np.sin(y[strap] * 2600))[:, None]
    # ---- the snaps along the windscreen
    snap = np.hypot((x + 0.08) % 0.16 - 0.08, y - 1.464) * (top & (z > 0.330)) + 9 * ~(top & (z > 0.330))
    c = mix(c, (40, 36, 28), 0.7 * ss(0.0095, 0.0080, snap))
    c = mix(c, (138, 122, 84), 0.85 * ss(0.0072, 0.0060, snap))
    relief += 0.0075 * (fold - 0.5) - 0.0040 * pull + 0.0009 * band - 0.0006 * stitch + 0.00030 * (weave - 0.5) + 0.0004 * (fine - 0.5) + 0.0020 * np.sqrt(np.clip(1 - (snap / 0.007) ** 2, 0, 1))
    relief[strap] = 0.0003 * (weave[strap] - 0.5)
    return c, relief


def burnt(p, n, ids, names, ao, d, noise, letters, look=US, keep=None):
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
