"""What is painted where on the M3 half-track (tools/build_halftrack.py): olive drab, the armour's joints and slotted bolts, stars and numbers, dials, tyres, dust, wear.

Places are in metres in the game's axes (x right, y up, z ahead), in the vehicle or about a moving part's own frame. Colours are 0 to 255. The picture has all its light
and dirt in it and is complete without the other two maps. `keep` gets what those are made of, for every texel: relief in metres (joints, bolts, chequered plate, seams),
the highlight's colour and its gloss.
"""
import numpy as np

import halftrack_source as shape
from jeep_paint import askew, mix, star, writing
from opel_paint import softened
from surf import ss

PAINT, UNDER, LIGHT, DARK, DUST = (88, 86, 62), (104, 74, 52), (134, 131, 102), (34, 33, 27), np.array((130.0, 116, 88))
WHITE = np.array((202, 200, 188.0))
BASE = {'Paint': PAINT, 'Inside': (90, 89, 66), 'Floor': (84, 82, 62), 'Wood': (122, 98, 66), 'Canvas': (124, 114, 82), 'Rope': (76, 71, 62), 'Chassis': (50, 48, 40), 'Rubber': (45, 43, 40),
        'Black': (32, 31, 30), 'Lens': (186, 182, 160), 'Red': (118, 22, 16), 'Rust': (92, 60, 42), 'Mine': (98, 93, 52), 'Seat': (96, 90, 62), 'Steel': (74, 72, 66), 'Dial': (20, 20, 21), 'Plate': (24, 24, 24)}
WHEELS = ('FWHEEL', 'ROADWHEEL', 'SPROCKET', 'IDLER')
SEATS = ('Rectangle26', 'Rectangle23', 'Rectangle24', 'Rectangle08', 'Rectangle01')
BOGIES = ('Rectangle17', 'Rectangle31')
CAB = SEATS + ('Rectangle12', 'Rectangle16', 'Loft50', 'Loft51', 'SWHEEL')
NUMBER, UNIT = 'U.S.A.  W-60983', 'LF 01'
RIBS = (-0.210, -0.900, -1.318, -1.732, -2.148, -2.562, -2.990)


def painted(p, n, ids, names, ao, d, noise, letters, keep=None):
    noise = askew(noise)
    part = np.array([x[0] for x in names])[ids].astype(str)
    kind = np.array([x[1] for x in names])[ids]
    level = np.array([x[2] for x in names])[ids]
    frame = np.char.partition(part, '__')[:, 0]
    piece = np.char.partition(part, '__')[:, 2]
    fixed = ~np.isin(frame, WHEELS + ('SWHEEL',))
    x, y, z = p.T
    ax = np.abs(x)
    mm = d * 1e3
    big, mid, fine, grit = noise(p, 3, 0), noise(p, 18, 1), noise(p, 100, 2), noise(p, 500, 3)
    run = noise(p * (1, 0.08, 1), 55, 4)                       # what rain leaves on standing sheets
    c = np.zeros((len(p), 3))
    for k, v in BASE.items():
        c[kind == k] = v
    ny = n[:, 1]
    up = np.clip(ny, 0, 1)
    side = np.abs(n[:, 0]) > 0.75
    begins = lambda *q: np.any([np.char.startswith(part, w) for w in q], 0)      # noqa: E731
    walls = begins('telo__room', 'telo__cab') & (piece != 'cabfloor')
    door = np.isin(part, ('DOOR01__leaf', 'Mesh06__leaf', 'Mesh05__leaf', 'meshik__leaf'))
    inner = (walls | begins('DOOR01__leaf', 'Mesh06__leaf', 'Mesh05__leaf')) & (n[:, 0] * x < 0.3) | np.isin(part, ('telo__rear', 'Mesh01__leaf')) & (n[:, 2] > -0.3) | (part == 'telo__screen') & (n[:, 2] < 0)
    room = np.isin(frame, CAB) | np.isin(kind, ('Inside',)) | np.isin(piece, ('cabfloor', 'toeboard', 'floor', 'stiff', 'ribsR', 'ribsL', 'jambR', 'jambL', 'rearrim', 'rimR', 'rimL')) | inner
    P = np.isin(kind, ('Paint', 'Inside', 'Floor'))
    out = P
    relief = np.zeros(len(p))
    slot = np.zeros(len(p))                                    # how much of a texel is a dark gap: no highlight there

    def groove(on, dist, wide, deep, much=0.85, tone=0.35):
        """A joint in the sheet, `dist` metres away: dark, and a groove in the relief."""
        k = on * ss(wide, wide * 0.45, dist) * np.where(level > 0, 0.8, 1.0)
        c[:] = mix(c, np.array(DARK) * tone, much * k)
        relief[:] -= deep * k
        slot[:] = np.maximum(slot, k)

    def screws(on, u, v, r=0.0100, slotted=True):
        """The armour's bolts: broad low heads with a slot, `u` and `v` from the nearest one's middle."""
        on = on & (level < 2)
        dist = np.hypot(u, v)
        c[:] = mix(c, LIGHT, 0.30 * on * ss(r, r * 0.6, dist))
        c[:] = mix(c, DARK, 0.62 * on * ss(r * 1.55, r * 1.10, dist) * (dist > r * 0.97))
        relief[:] += 0.0024 * on * np.sqrt(np.clip(1 - (dist / r) ** 2, 0, 1))
        if slotted:
            t = 8 * noise(p, 3, 77)                         # (nearly the same all over one head)
            cut = on * (dist < r * 0.92) * ss(r * 0.24, r * 0.12, np.abs(u * np.cos(t) + v * np.sin(t)))
            c[:] = mix(c, DARK, 0.75 * cut)
            relief[:] -= 0.0014 * cut

    def row(u, u0, u1, step):
        """How far the nearest of a row's evenly spread bolts is, along the row."""
        k = max(int(round(abs(u1 - u0) / step)), 1)
        w = (u1 - u0) / k
        return u - u0 - np.clip(np.round((u - u0) / w), 0, k) * w

    # ---- the paint, uneven: a little greener, a little browner
    c[out] = (c * (0.88 + 0.14 * big + 0.12 * mid)[:, None])[out]
    f = noise(p * (0.9, 0.7, 1.1) + 5, 2.1, 40)
    c = np.where((P & ~room)[:, None], mix(c, (100, 92, 68), 0.40 * ss(0.48, 0.64, f)), c)
    c = np.where((P & ~room)[:, None], mix(c, (78, 83, 62), 0.30 * ss(0.50, 0.32, f)), c)

    # ---- the armour: its joints and bolts
    k = begins('telo__room') & side
    if k.any():
        groove(k & ~inner, np.abs(z + 1.150), np.where(level > 0, 0.0070, 0.0042), 0.003, 0.8)
        for z0 in RIBS + (-1.120, -1.180):
            on = k & (y > 0.99) & (~inner | (z0 in RIBS))
            screws(on, z - z0, row(y, 1.030, 1.860, 0.166))
        for y0 in (1.030, 1.860):
            screws(k & ~inner, row(z, -0.210, -3.050, 0.20), y - y0)
        screws(k & ~inner & (y < 0.97), z + 0.215, row(y, 0.52, 0.92, 0.13))
    k = begins('telo__cab') & (piece != 'cabfloor') & side & ~inner
    if k.any():
        groove(k, np.abs(y - 0.902), np.where(level > 0, 0.0070, 0.0042), 0.003, 0.8)
        for y0 in (0.880, 0.530):
            screws(k, row(z, -0.150, 0.590, 0.148), y - y0)
        screws(k & (y > 0.9), z - 0.590, row(y, 0.940, 1.330, 0.13))
        screws(k & (y > 0.9), z + 0.150, row(y, 0.960, 1.860, 0.15))
        screws(k & (y < 0.9), z - 0.590, row(y, 0.530, 0.880, 0.117))
    k = begins('telo__hood') & side & (n[:, 0] * x > 0)
    if k.any():
        crown = np.interp(z, (0.615, 2.215), (1.365, 1.165))
        flap = (z > 0.650) & (z < 2.120)
        groove(k & flap & (y < crown), np.abs(crown - y - 0.075), np.where(level > 0, 0.0070, 0.0042), 0.003, 0.8)
        groove(k & (y < crown - 0.075), np.minimum(np.abs(z - 0.650), np.abs(z - 2.120)), np.where(level > 0, 0.0070, 0.0042), 0.003, 0.8)
        groove(k & (z > 0.650) & (z < 2.12), np.abs(y - 0.800), 0.0042, 0.003, 0.7)
        screws(k, row(z, 0.700, 2.150, 0.207), crown - y - 0.036)
        screws(k & (y < crown - 0.08), z - 2.160, row(y, 0.70, 1.08, 0.127))
    k = (part == 'telo__bonnet') & (up > 0.6)
    if k.any():
        half = np.interp(z, (0.615, 2.215), (0.905, 0.550))
        groove(k & (level > 1), np.abs(ax - 0.33 * half), 0.006, 0.002, 0.7)
        groove(k & (level > 1), np.where(ax > 0.33 * half, np.minimum(np.abs(z - 0.872), np.abs(z - 2.192)), 9), 0.006, 0.002, 0.7)
        screws(k, row(ax, 0.10, 0.82, 0.18), z - 0.660)
        screws(k, row(ax, 0.10, 0.50, 0.20), z - 2.204)
    k = np.isin(part, ('telo__nose', 'Box09__slats')) & (n[:, 2] > 0.3)
    if k.any():
        long = 0.5712
        v = np.hypot(y - 0.640, z - 2.440)                     # up along the face
        nose = k & (piece == 'nose')
        half = np.interp(v, (0, long), (0.500, 0.550))
        screws(nose, ax - half + 0.034, row(v, 0.04, 0.53, 0.098))
        screws(nose, row(ax, 0.02, 0.46, 0.22), v - 0.538)
        screws(nose, row(ax, 0.02, 0.44, 0.21), v - 0.032)
        s = k & (piece == 'slats')
        screws(s, ax - 0.395, (v - 0.044) % 0.108 - 0.054)
    k = (part == 'telo__screen') & (n[:, 2] > 0.3)
    if k.any():
        v = np.hypot(y - 1.388, z - 0.600)
        screws(k, row(x, -0.86, 0.86, 0.172), v - 0.028)
        screws(k, x, row(v, 0.09, 0.40, 0.103), 0.008)
        screws(k, ax - np.interp(v, (0, 0.48), (0.872, 0.855)), row(v, 0.09, 0.40, 0.103), 0.008)
    k = begins('Mesh04__plate') & (np.abs(ny) > 0.6)
    if k.any():
        for x0 in (0.66, 0.22):
            screws(k, np.abs(ax - x0) - 0.026, row(z, 0.452, 0.490, 0.038), 0.0085)
    rear = np.isin(part, ('telo__rear', 'telo__rearbeam')) & (np.abs(n[:, 2]) > 0.7)
    if rear.any():
        screws(rear, np.abs(ax - 0.76) - 0.310, row(y, 1.03, 1.86, 0.166))
        screws(rear & (n[:, 2] < 0), row(x, -0.60, 0.60, 0.15), y - 0.952)
        screws(rear & (n[:, 2] < 0) & (y > 0.99), row(x, -1.05, 1.05, 0.175), y - 1.012)
    k = (part == 'Mesh01__leaf') & (np.abs(n[:, 2]) > 0.7)
    if k.any():
        screws(k, ax - 0.336, row(y, 1.10, 1.86, 0.152))
        for y0 in (1.094, 1.876, 1.490):
            screws(k, row(ax, 0.056, 0.336, 0.14), y - y0)
    if door.any():
        k = door & side
        screws(k & np.isin(frame, ('DOOR01', 'Mesh06')), np.where(np.abs(z + 0.079) < np.abs(z - 0.440), z + 0.079, z - 0.440), row(y, 0.985, 1.375, 0.13))
        screws(k & np.isin(frame, ('DOOR01', 'Mesh06')), row(z, -0.079, 0.440, 0.173), np.where(y < 1.18, y - 0.954, y - 1.410))
        screws(k & (frame == 'Mesh05'), row(z, -0.08, 0.40, 0.16), y - 1.475)
        screws(k & (frame == 'meshik'), row(z, -0.08, 0.40, 0.16), y - 1.395)
        groove(k & (frame == 'Mesh05') & (level > 1), np.maximum(np.abs(z - 0.150) - 0.080, np.abs(y - 1.646) - 0.016), 0.004, 0.0, 0.95, 0.2)
        groove(k & (frame == 'meshik') & (level > 1), np.maximum(np.abs(z - 0.150) - 0.080, np.abs(y - 1.228) - 0.016), 0.004, 0.0, 0.95, 0.2)
    k = begins('Rectangle13', 'LOD02') & (piece == 'plate') & (n[:, 2] < -0.7)
    screws(k, np.abs(ax - 0.863) - 0.190, row(y, 0.50, 0.93, 0.143))
    k = np.char.endswith(part, '__wing')
    if k.any():                                                 # the rolled edge
        relief += k * 0.0020 * ss(0.022, 0.006, np.abs(ax - 1.100)) * (np.abs(n[:, 0]) < 0.75)
        screws(k & (ny > 0.2), row(z, 0.98, 2.20, 0.203), ax - np.interp(z, (0.615, 2.215), (0.930, 0.575)), 0.0085, False)
    k = (part == 'Loft06__bumper') & (n[:, 2] > 0.4)
    screws(k, ax - 0.30, y - 0.735, 0.011, False)
    k = np.isin(frame, BOGIES) & (piece == 'casting')
    if k.any():                                                 # cast iron: rough, with a raised edge
        relief += k * 0.0007 * noise(p, 160, 61)
        groove(k & side, np.abs(y - 0.408), 0.004, 0.002, 0.5)
        screws(k & side, np.abs(z + 1.650) - 0.084, row(y, 0.33, 0.55, 0.11), 0.010, False)
    k = np.isin(frame, BOGIES) & np.isin(piece, ('arms', 'pads', 'fork', 'hanger'))
    relief += k * 0.0006 * noise(p, 160, 61)

    # ---- chequered plate: the steps and the floors
    k = (kind == 'Floor') & (ny > 0.5)
    if k.any():
        u, v = (x + z) / 0.027, (x - z) / 0.027
        flip = (np.floor(u) + np.floor(v)) % 2 == 0
        a_, b_ = np.where(flip, u % 1, v % 1) - 0.5, np.where(flip, v % 1, u % 1) - 0.5
        lug = ss(0.46, 0.34, np.abs(a_)) * ss(0.17, 0.09, np.abs(b_)) * (level < 2)
        c[k] = mix(c * 0.86, (142, 138, 118), 0.60 * lug * ss(0.25, 0.6, mid))[k]
        relief += k * 0.0014 * lug
        groove(k & (piece == 'floor'), np.minimum(np.abs(x), np.abs((z + 0.404) % 0.90 - 0.45)), 0.0035, 0.0015, 0.8)
        for x0 in (0.06, 0.52):
            screws(k & (piece == 'floor'), row(z, -0.46, -3.02, 0.32), ax - x0, 0.0095)
        groove(k & (piece == 'cabfloor'), np.minimum(np.abs(x - 0.475), np.abs(z - 0.34)), 0.0035, 0.0015, 0.8)

    # ---- canvas: the roll, straps
    cloth = kind == 'Canvas'
    if cloth.any():
        k = part == 'loft07__roll'
        turn = np.arctan2(y - 1.047, x + 1.160)
        round_ = np.stack((np.cos(turn), np.sin(turn)), 1)
        wind = noise(np.stack((z + 0.05 * round_[:, 0], round_[:, 0] * 0.09, round_[:, 1] * 0.09), 1), 21, 52)
        to = np.min([np.abs(z - q) for q in (-1.960, -2.360, -2.760)], 0)
        pinch = ss(0.13, 0.03, to) * (0.5 + 0.5 * np.sin(turn * 11 + 5 * noise(p, 9, 56)))
        lap = np.abs((turn - 0.9 + 0.25 * noise(np.stack((z, z * 0, z * 0), 1), 5, 57) + np.pi) % (2 * np.pi) - np.pi) * 0.057
        q = np.array(BASE['Canvas'], float) * (0.84 + 0.14 * grit + 0.14 * noise(p, 60, 58))[:, None]
        q = mix(q, (96, 96, 70), 0.40 * ss(0.45, 0.65, noise(p, 5, 55)))
        q = mix(q, (56, 51, 37), k * (0.50 * ss(0.46, 0.30, wind) + 0.45 * pinch) + 0.20 * ss(0.5, 0.75, noise(p, 9, 53)))
        q = mix(q, (30, 28, 20), 0.80 * k * ss(0.011, 0.003, lap))
        c[cloth] = q[cloth]
        relief += k * (0.0035 * wind - 0.0040 * pinch + 0.0030 * ss(0.004, 0.010, lap)) + cloth * 0.0004 * (grit - 0.5)

    # ---- wood: helves, the two crates with their boards and writing
    k = kind == 'Wood'
    if k.any():
        crate = part == 'Rectangle12__crates'
        grain = noise(np.where(crate[:, None], p * (0.10, 1, 1), p * (1, 1, 0.08)) + 3, 220, 8)
        c[k] = (c * (0.74 + 0.40 * grain)[:, None])[k]
        c[k] = mix(c, (64, 50, 34), 0.40 * ss(0.45, 0.70, 0.5 * mid + 0.5 * big))[k]
        relief += k * 0.0007 * (grain - 0.5)
        groove(crate & (np.abs(ny) < 0.5), np.minimum(np.abs(y - 1.070), np.abs(y - 1.215)), 0.0030, 0.002, 0.8)
        groove(crate & (ny > 0.5), np.abs((z + 0.59) % 0.072 - 0.036), 0.0030, 0.002, 0.8)

    # ---- light and rain on the paint
    sky = up ** 1.6 * (0.75 + 0.5 * big)
    o = P & ~room
    c[o] = mix(c, LIGHT, 0.20 * sky)[o]
    steep = ss(0.60, 0.30, np.abs(ny)) * fixed
    c[o] = mix(c, DARK, 0.15 * ss(0.56, 0.90, run) * steep)[o]
    c[o] = mix(c, LIGHT, 0.08 * ss(0.60, 0.85, noise(p * (1, 0.10, 1), 40, 5)) * steep)[o]

    # ---- stars and numbers
    fade = np.clip(0.95 - 0.65 * ss(0.56, 0.76, 0.6 * mid + 0.4 * fine) - 0.25 * ss(0.5, 0.75, run), 0, 1)

    def words(s, what, u, v, tall, tone=WHITE, wide=None):
        """`what` with its middle at u, v = 0, `tall` metres high."""
        im = softened(letters(what), tall, 0.0018)
        wide = wide or tall * im.shape[1] / im.shape[0]
        c[s] = mix(c[s], tone, fade[s] * writing(im, u + wide / 2, v + tall / 2, wide, tall))
    s = np.flatnonzero(np.isin(part, ('telo__bonnet', 'telo__leaves', 'telo__hinges')) & (up > 0.5))
    if len(s):                                                  # on the bonnet, its point ahead, in a broken ring
        u, v = -x[s], z[s] - 1.500
        r, t = np.hypot(u, v), np.degrees(np.arctan2(v, u)) % 90
        ring = (np.abs(r - 0.415) < 0.034) & (np.abs(t - 45) < 41.5)
        c[s] = mix(c[s], WHITE, fade[s] * (star(u, v, 0.350) | ring))
    s = np.flatnonzero(begins('telo__room') & side & ~inner)
    if len(s):
        c[s] = mix(c[s], WHITE, fade[s] * star(z[s] + 1.780, y[s] - 1.600, 0.235))
    s = np.flatnonzero(begins('telo__hood') & side & (n[:, 0] * x > 0))
    if len(s):
        words(s, NUMBER, np.sign(x[s]) * (z[s] - 1.330), y[s] - 1.090, 0.066)
    s = np.flatnonzero((part == 'telo__rear') & (n[:, 2] < -0.7))
    if len(s):
        c[s] = mix(c[s], WHITE, fade[s] * star(x[s] - 0.760, y[s] - 1.600, 0.120))
        words(s, 'W-60983', x[s] + 0.760, y[s] - 1.560, 0.060)
        words(s, 'U.S.A.', x[s] + 0.760, y[s] - 1.650, 0.060)
    s = np.flatnonzero((part == 'telo__rearbeam') & (n[:, 2] < -0.7))
    if len(s):
        words(s, UNIT, x[s] + 0.24, y[s] - 0.880, 0.050)
    s = np.flatnonzero((part == 'Loft06__bumper') & (n[:, 2] > 0.3))
    if len(s):
        words(s, UNIT, -(x[s] + 0.560), y[s] - 0.766, 0.056)
        words(s, 'HT 14', -(x[s] - 0.560), y[s] - 0.766, 0.056)

    # ---- wear: edges rubbed light, chips to the primer and to steel, rust that runs
    use = P & ~room
    rub = ss(6.0, 0.8, mm) * ss(0.28, 0.7, 0.6 * mid + 0.4 * fine)
    c[use] = mix(c, LIGHT, 0.36 * rub)[use]
    chip = ss(0.60, 0.68, 0.40 * mid + 0.35 * fine + 0.25 * grit + 0.13 * ss(4, 0.4, mm)) * ss(6, 1, mm) * (0.15 + 0.85 * ss(0.42, 0.62, big))
    c[use] = mix(c, UNDER, 0.66 * chip)[use]
    spot = ss(0.70, 0.77, 0.5 * mid + 0.35 * fine + 0.15 * grit) * (0.35 + 0.65 * up)
    c[use] = mix(c, UNDER, 0.50 * spot)[use]
    rust = ss(0.62, 0.76, 0.5 * mid + 0.5 * fine) * (ss(5, 0.5, mm) * ss(0.45, 0.65, big) + 0.45 * ss(1.05, 0.50, y) * fixed)
    rust = np.maximum(rust, 0.40 * ss(0.66, 0.84, noise(p * (1, 0.10, 1), 34, 12)) * ss(0.50, 0.68, big) * steep)
    c[use] = mix(c, (110, 68, 42), 0.48 * rust)[use]
    relief -= use * 0.00025 * np.clip(chip + spot, 0, 1)
    metal = use * ss(0.74, 0.84, 0.40 * mid + 0.35 * fine + 0.25 * grit + 0.22 * ss(2.5, 0.3, mm)) * ss(3.0, 0.4, mm)
    c = mix(c, (136, 133, 122), 0.60 * metal)
    for k_, to, much in (('Steel', (132, 128, 118), 0.55), ('Black', (92, 89, 82), 0.40), ('Chassis', (92, 70, 50), 0.35), ('Mine', (128, 122, 82), 0.40)):
        k = kind == k_
        c[k] = (c * (0.86 + 0.16 * mid + 0.10 * fine)[:, None])[k]
        c[k] = mix(c, to, much * ss(3.6, 0.4, mm) * ss(0.25, 0.6, mid))[k]
    k = np.isin(kind, ('Chassis', 'Rust')) | (kind == 'Steel') & ~np.isin(frame, CAB)
    c[k] = mix(c, (104, 68, 44), 0.42 * ss(0.45, 0.72, 0.6 * mid + 0.4 * fine))[k]
    relief += k * 0.0005 * (fine - 0.5)
    k = begins('loft07__mines')
    if k.any():
        r = np.hypot(y - 1.093, np.min([np.abs(z - q / 1e3) for q in sorted({w for v in shape.MINES.values() for w in v})], 0))
        groove(k & side, np.abs(r - 0.058), 0.0035, 0.002, 0.7)
        c[k] = mix(c, (168, 146, 52), 0.60 * (np.abs(ax - 1.150) < 0.007) * (np.abs(n[:, 0]) < 0.6) * fade)[k]
    k = np.isin(part, ('navijak__cable', 'navijak__rope', 'loft07__lacing'))
    if k.any():                                                 # wire rope: greasy strands
        q = np.where(part == 'navijak__cable', x * 4.2 + np.arctan2(y - 0.868, z - 2.744) * 0.0087, (x + y + z) * 3.4) / 0.055
        strand = 0.5 + 0.5 * np.cos(2 * np.pi * q)
        c[k] = (c * (0.62 + 0.55 * strand)[:, None])[k]
        c[k] = mix(c, (98, 72, 50), np.where(part == 'navijak__cable', 0.12, 0.35) * ss(0.5, 0.72, mid))[k]
        relief += k * 0.0012 * strand

    # ---- inside: worn by hands and boots; seats of canvas; dials
    k = room & P
    if k.any():
        c[k] = mix(c, (60, 54, 42), 0.40 * ss(0.50, 0.78, 0.6 * mid + 0.4 * big))[k]
        c[k] = mix(c, UNDER, 0.50 * ss(0.60, 0.70, 0.45 * mid + 0.35 * fine + 0.2 * ss(5, 0.5, mm)))[k]
        dash = (part == 'telo__dash') & (n[:, 2] < -0.6)
        r = np.maximum(np.abs(x + 0.535) - 0.355, np.abs(y - 1.300) - 0.066)
        groove(dash, np.abs(r), 0.0028, 0.0015, 0.7)
        screws(dash, row(x, -0.92, 0.92, 0.23), y - 1.218, 0.0075)
        k = begins('telo__tank') & ~begins('telo__tankbands')
        relief += k * 0.004 * ss(0.012, 0.0, np.abs(np.abs(ax - 0.864) - 0.160))
    k = kind == 'Seat'
    if k.any():
        weave = 0.5 + 0.25 * np.sin((x + y) * 2 * np.pi / 0.0042) + 0.25 * np.sin((z - y) * 2 * np.pi / 0.0042)
        c[k] = (c * (0.84 + 0.10 * weave + 0.14 * mid + 0.08 * grit)[:, None])[k]
        c[k] = mix(c, (54, 49, 34), 0.45 * ss(0.45, 0.72, 0.5 * big + 0.5 * mid))[k]
        c[k] = mix(c, (138, 130, 98), 0.35 * ss(6.0, 0.8, mm) * ss(0.35, 0.7, mid))[k]
        crease = np.abs(noise(p, 14, 16) - 0.5)
        c[k] = mix(c, (54, 49, 34), 0.08 * ss(0.045, 0.0, crease) * ss(0.4, 0.6, big))[k]
        relief += k * (0.0003 * weave - 0.0003 * ss(0.045, 0.0, crease) + 0.0030 * noise(p, 11, 17))
    s = np.flatnonzero((part == 'telo__dials') & (n[:, 2] < -0.6))
    if len(s):
        q = np.full((len(s), 3), 19.0)
        for (X, Y, r), first, last, marks, hand in zip([[v / 1e3 for v in d_] for d_ in shape.DIALS], (-130, -130, -130, -60, -60), (130, 130, 130, 60, 60), (7, 9, 7, 5, 5), (-128, -118, -60, 18, -34)):
            u, v = x[s] - X, y[s] - Y                              # the driver looks ahead: his right is x
            e, t = np.hypot(u, v), np.degrees(np.arctan2(u, v))
            on = e < r * 1.05
            q[on & (e > r * 0.94)] = (112, 111, 106)
            step = (last - first) / (marks - 1)
            near = np.abs((t - first + step / 2) % step - step / 2) * np.radians(1) * e
            q[on & (t > first - 4) & (t < last + 4) & (e < r * 0.84) & (e > r * 0.58) & (near < r * 0.032)] = (208, 204, 186)
            near = np.abs((t - first + step / 4) % (step / 2) - step / 4) * np.radians(1) * e
            q[on & (t > first - 2) & (t < last + 2) & (e < r * 0.84) & (e > r * 0.72) & (near < r * 0.020)] = (180, 176, 160)
            w = np.radians(hand)
            q[on & (np.abs(u * np.cos(w) - v * np.sin(w)) < r * 0.034) & (u * np.sin(w) + v * np.cos(w) > -r * 0.15) & (e < r * 0.76)] = (214, 206, 182)
            q[e < r * 0.09] = (84, 82, 76)
            q[on] = mix(q[on], (150, 154, 152), 0.13 * ss(0.0, r, (v - u)[on]))
        c[s] = q
    k = part == 'telo__data'
    if k.any():
        lines = (np.abs((y - 1.225) % 0.012 - 0.006) < 0.0019) & (noise(np.stack((x, np.floor((y - 1.225) / 0.012), 0 * x), 1) * (1, 3.7, 1), 90, 71) > 0.42) & (np.abs(y - 1.276) < 0.043)
        c[k] = mix(np.array((26.0, 27, 27)) * (0.80 + 0.35 * mid)[:, None], (176, 174, 160), 0.85 * lines)[k]

    # ---- wheels
    r, a = np.hypot(y, z), np.arctan2(y, z)
    k = (kind == 'Rubber') & (frame == 'FWHEEL')
    if k.any():
        for ring in (0.262, 0.300, 0.412):
            groove(k, np.abs(r - ring), 0.0030, 0.0015, 0.6, 0.6)
        wall = k & (r < 0.434)
        c[wall] = mix(c, DUST, 0.20 * ss(0.32, 0.7, 0.5 * mid + 0.5 * big))[wall]
        im = softened(letters('MILITARY  8.25-20'), 0.032, 0.0022)
        for turn in (0, np.pi):
            t = (a - turn - np.pi / 2 + np.pi) % (2 * np.pi) - np.pi      # (read from outside: ahead is on the left at x > 0)
            w_ = 0.032 * im.shape[1] / im.shape[0]
            ink = writing(im, np.where(x > 0, -t, t) * 0.36 + w_ / 2, r - 0.342, w_, 0.032) * wall * (level == 0)
            relief += 0.0012 * ink
            c = mix(c, (76, 73, 66), 0.55 * ink)
        tread = k & (level > 0) & (r >= 0.430)
        w = (a / (2 * np.pi) * 26 + np.where(x > 0, 0, 0.5) + ax * 1.6) % 1
        c[tread] = np.where((np.abs(w - 0.5) > 0.24)[:, None], c * 0.40, mix(c, (94, 87, 75), 0.50 * ss(0.3, 0.65, 0.5 * mid + 0.5 * fine)))[tread]
        k = piece == 'lugs'
        c[k] = mix(c, (98, 90, 76), 0.55 * ss(0.3, 0.65, 0.5 * mid + 0.5 * fine))[k]
        c[(part == 'FWHEEL__tire') & (level == 0) & (r > 0.452)] *= 0.60
    k = P & (frame == 'FWHEEL')
    if k.any():
        k = k & (piece == 'disc')
        turn = lambda count, at=0.0: np.abs((np.degrees(a) - at + 180 / count) % (360 / count) - 180 / count) * np.radians(1) * r      # noqa: E731
        t16 = (np.degrees(a) - 7.45 + 11.25) % 22.5 - 11.25
        screws(k & (x > 0), t16 * np.radians(1) * r, r - 0.203, 0.0090, False)
        c[k & (level > 0) & (np.hypot(turn(6), r - 0.150) < 0.017)] = np.array(LIGHT) * 0.95
        groove(k, np.abs(r - 0.112), 0.0030, 0.002, 0.5)
        c[k & (level > 2) & (r < 0.085)] = np.array(LIGHT) * 0.80
    k = (kind == 'Rubber') & (frame == 'ROADWHEEL')
    if k.any():
        c[k] = mix(c, DUST * 0.8, 0.35 * ss(0.30, 0.7, 0.5 * mid + 0.5 * fine) * (r < 0.143))[k]
        rim = k & (level > 1) & (r < 0.115)                      # far off tyre and rim are one
        c[rim] = (np.array(PAINT, float) * (0.75 + 0.4 * mid)[:, None])[rim]
        groove(k & (level > 1), np.abs(r - 0.118), 0.006, 0, 0.8)
        chunk = ss(0.70, 0.76, 0.5 * mid + 0.5 * fine) * (r > 0.135)
        c[k] = mix(c, (24, 23, 22), 0.6 * chunk)[k]
        relief -= k * 0.0015 * chunk
    k = P & (frame == 'ROADWHEEL')
    if k.any():
        t6 = (np.degrees(a) + 30) % 60 - 30
        screws(k & (x > 0) & (piece == 'rims'), t6 * np.radians(1) * r, r - 0.082, 0.0085, False)
    k = P & np.isin(frame, ('SPROCKET', 'IDLER'))
    if k.any():                                                 # the track keeps the rims bare; where the farthest levels have no holes, they are painted
        big_ = np.where(frame == 'SPROCKET', shape.SPROCKET, shape.IDLER) / 1e3
        bare = ss(big_ - 0.012, big_ - 0.002, r) * ss(0.25, 0.6, mid)
        c[k] = mix(c, (134, 128, 116), 0.70 * bare)[k]
        count = np.where(frame == 'SPROCKET', 12, 10)
        w = np.abs((np.degrees(a) + 180 / count) % (360 / count) - 180 / count) / (180 / count)
        hole = k & ((level > 1) | (frame == 'SPROCKET') & (x < -0.05)) & (np.abs(n[:, 0]) > 0.6) & (np.abs(r - np.where(frame == 'SPROCKET', 0.208, 0.180)) < 0.040) & (w < 0.66)
        c[hole] = (c * 0.22)[hole]

    # ---- lamps
    k = kind == 'Lens'
    c[k] = mix(c * (0.85 + 0.2 * mid)[:, None], (70, 66, 56), 0.5 * ss(0.5, 0.8, 0.5 * mid + 0.5 * fine))[k]
    k = np.isin(part, ('svetlo__lens', 'svetlo03__lens'))
    if k.any():                                                 # pressed glass with ribs
        u, v = ax - shape.LAMP[0] / 1e3, y - shape.LAMP[1] / 1e3
        r, rib = np.hypot(u, v), 0.5 + 0.5 * np.cos(u * 2 * np.pi / 0.0105)
        q = c * (0.70 + 0.38 * rib + 0.10 * ss(-0.1, 0.1, v))[:, None]
        q = mix(q, (92, 94, 92), 0.55 * ss(0.024, 0.012, np.abs(r - 0.024)) + 0.60 * ss(0.066, 0.082, r))
        c[k] = q[k]
        relief += k * 0.0010 * rib
    k = kind == 'Red'
    c[k] = mix(c * (0.8 + 0.3 * mid)[:, None], (190, 82, 66), 0.30 * ss(0.62, 0.8, fine))[k]

    # ---- dust: thrown up by wheels and tracks, lying on what is flat
    low = np.where(fixed, ss(1.05, 0.40, y), 0.62)
    much = np.where(room, 0.30, 1.0) * np.where(np.isin(kind, ('Plate', 'Lens', 'Red', 'Dial')), 0.4, 1.0) * np.where(cloth, 0.6, 1.0)
    amount = (0.05 + 0.46 * low * ss(0.10, 0.75, 0.5 * big + 0.5 * mid) + 0.16 * up * ss(0.30, 0.75, mid)) * much
    amount += 0.20 * np.where(fixed & ~room & ~cloth, ss(0.60, 0.0, np.abs(z - 1.80)) + ss(1.6, 0.8, np.abs(z + 1.65)), 0) * ss(1.1, 0.5, y) * ss(0.2, 0.7, mid)
    amount += 0.22 * ((kind == 'Floor') & (ny > 0.5)) * ss(0.3, 0.7, 0.5 * big + 0.5 * mid)
    splash = ss(0.60, 0.74, 0.5 * noise(p, 45, 11) + 0.5 * fine) * low * much
    dust = np.clip(amount + 0.25 * splash, 0, 0.85) * (0.5 + 0.5 * np.clip(ao, 0, 1))
    c = mix(c, DUST * (0.86 + 0.25 * fine[:, None]), dust)
    c = mix(c, (50, 45, 36), 0.45 * (fixed & (ny < -0.5) & ~room & (y < 1.0)))

    # ---- grime in the corners, light from above; the crew's room is deep: lift its light
    c = mix(c, np.array(DARK, float) * 0.45, 0.48 * ss(0.55, 0.10, ao))
    open_ = np.where(room, np.clip(ao * 1.2 + 0.18, 0, 1), ao)
    c *= ((0.34 + 0.66 * open_ ** 1.05) * (0.95 + 0.13 * ny))[:, None]
    gloss = np.clip(n @ np.array((-0.3, 0.85, 0.42)), 0, 1) ** 9 * ao
    c += (gloss * np.where(P & ~room, 7, 2))[:, None] * np.array((1.0, 0.99, 0.94))

    if keep is not None:
        # The highlight, dark as the picture has one of its own: strength and roughness by what the texel is of
        light, rough = np.full(len(p), 0.10), np.full(len(p), 0.75)
        for k_, l, r in (('Paint', 0.12, 0.68), ('Inside', 0.13, 0.62), ('Wood', 0.10, 0.65), ('Canvas', 0.045, 0.90), ('Rope', 0.20, 0.55), ('Rubber', 0.07, 0.72), ('Chassis', 0.10, 0.75), ('Rust', 0.06, 0.85),
                         ('Steel', 0.32, 0.46), ('Black', 0.24, 0.42), ('Seat', 0.05, 0.85), ('Red', 0.40, 0.28), ('Lens', 0.60, 0.20), ('Dial', 0.45, 0.22), ('Plate', 0.20, 0.50), ('Floor', 0.14, 0.62), ('Mine', 0.14, 0.62)):
            k = kind == k_
            light[k], rough[k] = l, r
        light = np.where(P, light * (0.75 + 0.5 * mid) + 0.10 * rub * use, light * (0.80 + 0.4 * mid))
        light = light * (1 - 0.65 * np.clip(chip + spot + rust, 0, 1) * use)
        light += (0.55 - light) * 0.85 * metal
        rough = rough - 0.12 * rub * use + 0.18 * np.clip(rust + chip, 0, 1) * use - 0.18 * metal + 0.14 * (fine - 0.5)
        light *= (1 - 0.85 * np.clip(dust * 1.3, 0, 1)) * (1 - 0.95 * slot) * np.clip(ao, 0, 1) ** 0.8
        rough += 0.25 * dust
        keep['light'] = np.repeat(light[:, None], 3, 1)
        keep['gloss'] = np.clip(-0.4 * np.log2(np.clip(rough, 0.16, 1)), 0, 1)      # docs/Weapon_Pipeline.md: the gloss for a roughness
        keep['relief'] = relief + P * 0.00012 * (grit - 0.5)
    return c


def burnt(p, n, ids, names, ao, d, noise, letters, keep=None):
    """The same after the fire: soot, bare rust, ash on top."""
    c = painted(p, n, ids, names, ao, d, noise, letters)
    noise = askew(noise)
    kind = np.array([x[1] for x in names])[ids]
    big, mid, fine = noise(p, 4, 20), noise(p, 17, 21), noise(p, 95, 22)
    soft = 0.5 * big + 0.3 * mid + 0.2 * fine
    c = c * 0.42
    rust = np.stack((92 + 30 * fine, 52 + 18 * fine, 30 + 8 * fine), 1) * (0.35 + 0.65 * ao)[:, None]
    metal = ~np.isin(kind, ('Canvas', 'Rubber', 'Seat', 'Wood'))
    c = mix(c, rust * 0.80, np.where(metal, 0.72 * ss(0.42, 0.64, soft), 0.10))
    c = mix(c, (15, 14, 13), 0.70 * ss(0.50, 0.68, 0.6 * noise(p, 6, 23) + 0.4 * mid))
    c = mix(c, (96, 92, 86), 0.34 * np.clip(n[:, 1], 0, 1) * ss(0.52, 0.75, 0.5 * mid + 0.5 * fine) * ao)
    return c
