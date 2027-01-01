"""What is painted where on the Opel Blitz (tools/build_opel.py): three paints, canvas, boards, crosses, plates and writing, dials, tyres, dust, wear.

Places are in metres in the game's axes (x right, y up, z ahead), in the lorry (its middle is SHIFT to the right) or about a moving part's own frame.
Colours are 0 to 255. The original game has no light of its own for gloss or dirt, so all of it is in the texture; for OpenHD2's normal and specular maps `painted` also keeps how deep and how
glossy each place is.
"""
import numpy as np

import opel_source as shape
from insignia import africa_corps, dabbed, panzer_15, panzer_3
from jeep_paint import Look, askew, mix, writing
from surf import near as nearest, ss
from tiger_paint import shining

SHIFT = 0.016                                            # the wheels of the game's Opels stand so far to the right
# The dark grey of the war's first half, with a plain canvas
GREY = Look(paint=(66, 69, 73), camo=(), under=(96, 74, 58), light=(104, 109, 114), dark=(38, 36, 33), canvas=(166, 154, 124), patch=None, inside=(121, 113, 90),
            dust=(128.0, 113, 87), dusty=0.8, white=0.0, number='WH-138417', cross=('gate',), wood=(74, 72, 68), lens=(188, 184, 160), text=(196, 196, 188), emblem='panzer 3')
# Sand, on which patches of olive and brown were sprayed; the canvas has patches as well
CAMO = Look(paint=(152, 128, 88), camo=((92, 87, 56), (110, 78, 53)), under=(74, 74, 72), light=(184, 162, 120), dark=(92, 74, 49), canvas=(172, 158, 122), patch=(112, 110, 72),
            inside=(140, 124, 90), dust=(158.0, 136, 99), dusty=1.0, white=0.0, number='WH-220545', cross=(), wood=(132, 112, 78), lens=(186, 180, 152), text=(46, 42, 36), emblem='palm')
# The grey under whitewash, snow on what lies flat
WINTER = Look(**{**GREY.__dict__, 'white': 1.0, 'number': 'WH-604912', 'canvas': (150, 153, 137), 'dust': (104.0, 96, 82), 'dusty': 0.45, 'cross': ('door', 'gate')})
LOOKS = {'e': GREY, 'd': CAMO, 'w': WINTER}

BASE = {'Rubber': (43, 41, 39), 'Steel': (62, 62, 62), 'Chassis': (45, 43, 40), 'Chrome': (134, 133, 128), 'Black': (33, 32, 32), 'Seat': (72, 53, 39), 'Red': (112, 20, 15),
        'Plate': (204, 201, 188), 'Rope': (150, 132, 96), 'Dial': (20, 20, 21)}
WHEELS = ('FWHEEL', 'RWHEEL')
CAB = ('Object01', 'palubka', 'Box08', 'Mesh02', 'Line02', 'Object02', 'Mesh03', 'Mesh04', 'sajtr', 'pedals', 'pedals03', 'pedals04', 'SWHEEL')


def cross(u, v, r):
    """The bar cross: 0 nothing, 1 white, 2 black."""
    a, b = np.abs(u), np.abs(v)
    w = r * 0.36
    arm = ((a < w) & (b < r)) | ((b < w) & (a < r))
    black = ((a < w * 0.56) & (b < r)) | ((b < w * 0.56) & (a < r))
    return arm.astype(int) + (arm & black)


def sign(u, v, r):
    """The tactical sign of a motorised supply column: a box on two wheels."""
    frame = (np.abs(u) < r) & (np.abs(v) < 0.62 * r) & ~((np.abs(u) < 0.84 * r) & (np.abs(v) < 0.46 * r))
    wheels = np.zeros(len(u), bool)
    for s in (-1, 1):
        wheels |= np.abs(np.hypot(u - s * 0.55 * r, v + 0.86 * r) - 0.17 * r) < 0.075 * r
    return frame | wheels | (np.abs(u) < 0.08 * r) & (np.abs(v) < 0.5 * r)


def softened(im, tall, dot):
    """Letters `tall` metres high with edges as soft as a texture of `dot` metres can show them: otherwise thin strokes fall between the dots."""
    k = max(int(round(dot / tall * im.shape[0])), 1)
    im = np.pad(im, k).astype(float)
    for ax in (0, 1):
        s = np.cumsum(im, ax)
        im = (s - np.roll(s, k, ax)) / k
        im = np.roll(im, -(k // 2), ax)
    return im[k:-k, k:-k].clip(0, 1)


def painted(p, n, ids, names, ao, d, noise, letters, look, keep=None):
    noise = askew(noise)
    part = np.array([x[0] for x in names])[ids].astype(str)
    kind = np.array([x[1] for x in names])[ids]
    level = np.array([x[2] for x in names])[ids]
    frame = np.char.partition(part, '__')[:, 0]
    piece = np.char.partition(part, '__')[:, 2]
    fixed = ~np.isin(frame, WHEELS + ('SWHEEL',))
    p = p - np.where(fixed, SHIFT, 0)[:, None] * (1, 0, 0)
    x, y, z = p.T
    mm = d * 1e3
    big, mid, fine, grit = noise(p, 3, 0), noise(p, 18, 1), noise(p, 100, 2), noise(p, 500, 3)
    run = noise(p * (1, 0.08, 1), 55, 4)                       # what rain leaves on standing sheets
    c = np.zeros((len(p), 3))
    relief, slots, worn_, metal, white_, snow = (np.zeros(len(p)) for _ in range(6))      # for the maps only: metres; openings, primer and rust, bare steel, whitewash, snow, 0 to 1
    for k, v in dict(BASE, Paint=look.paint, Inside=look.inside, Wood=look.wood, Canvas=look.canvas, Lens=look.lens, Badge=np.array(look.paint) * 0.96).items():
        c[kind == k] = v
    up = np.clip(n[:, 1], 0, 1)
    P = np.isin(kind, ('Paint', 'Badge'))
    W, room = kind == 'Wood', np.isin(frame, CAB)
    out = P | W
    cloth = kind == 'Canvas'
    inner = cloth & ((n[:, 0] * x + n[:, 1] * (y - 1.7)) < 0) & ~np.isin(piece, ('roll',)) & (np.abs(n[:, 2]) < 0.8) | (piece == 'front') & (n[:, 2] < 0)

    # ---- the paint and its camouflage
    c[out] = (c * (0.90 + 0.12 * big + 0.10 * mid)[:, None])[out]
    shift = np.where(frame == 'RWHEEL', 7.0, np.where(frame == 'FWHEEL', 3.0, 0.0))[:, None]
    for i, tone in enumerate(look.camo):
        f = noise(p * (0.9, 0.7, 1.1) + shift + 13.1 * i, 1.7, 40 + i) + 0.12 * (noise(p, 7, 44 + i) - 0.5) + 0.05 * (fine - 0.5)
        k = ss(0.530, 0.600, f) * np.where(np.isin(frame, WHEELS), 0.35, 1.0)
        c = np.where(out[:, None], mix(c, np.array(tone, float) * (0.92 + 0.16 * mid)[:, None], 0.88 * k), c)
    # ---- boards: the grain, the paint worn off where things are loaded, the joints of planks that are one piece
    if W.any():
        far = np.isin(piece, ('sides', 'front', 'boards')) & (level > 0)
        lie = np.where((np.abs(n[:, 2]) > 0.6)[:, None], p * (0.10, 1, 1), p * (1, 1, 0.10))
        grain = noise(lie + 3, 220, 8)
        c[W] = (c * (0.82 + 0.30 * grain)[:, None])[W]
        bare = np.array((126.0, 108, 84)) * (0.62 + 0.55 * grain)[:, None]
        trodden = np.where(np.isin(piece, ('floor',)), 0.78, 0.0) + np.where(np.isin(piece, ('sides', 'front', 'boards')) & (np.abs(x) < 1.112) & (z > -3.055), 0.22, 0.0)
        worn = ss(0.62, 0.42, 0.55 * mid + 0.45 * noise(lie, 40, 9)) * np.clip(trodden + 0.8 * ss(5, 0.5, mm), 0, 1)
        c[W] = mix(c, bare, 0.85 * worn)[W]
        gap = np.where(piece == 'floor', np.abs((x + 1.10) % 0.157 - 0.0785) - 0.0750, -1.0)
        gap = np.where(far, 0.0598 - np.abs((y - 1.062) % 0.1196 - 0.0598), gap)
        k = np.where(piece == 'floor', ss(0.0, 0.0018, gap), np.where(far, ss(0.0045, 0.0022, gap), 0)) * W
        c = mix(c, (20, 18, 15), np.maximum(0.85 * k, 0.9 * (piece == 'joints')))
        nail = (piece == 'floor') & (np.abs((z + 0.02) % 0.52 - 0.26) < 0.0045) & (np.abs(np.abs((x + 1.10) % 0.157 - 0.0785) - 0.045) < 0.0045)
        c[nail] = (48, 40, 33)
        relief += W * (0.0010 * (grain - 0.5) - 0.0025 * k)
    # ---- canvas: weave, seams, folds between the bows, stains below; its inside is dim
    if cloth.any():
        q = c * (0.86 + 0.08 * grit + 0.10 * mid + 0.12 * big)[:, None]
        if look.patch:
            f = noise(p * (1, 1.0, 1.0), 3.1, 50) + 0.18 * (noise(p, 11, 51) - 0.5) + 0.05 * (fine - 0.5)
            q = mix(q, np.array(look.patch, float) * (0.86 + 0.2 * mid)[:, None], 0.86 * ss(0.535, 0.560, f) * np.where(inner, 0.35, 1))
            f = noise(p * (1, 1.0, 1.0) + 9, 3.7, 52) + 0.18 * (noise(p, 11, 53) - 0.5)
            q = mix(q, (112, 84, 56), 0.70 * ss(0.60, 0.625, f) * np.where(inner, 0.3, 1))
        fold = noise(np.stack((x * 0.5, y * 0.22, z), 1), 9, 54)
        q = q * (0.86 + 0.28 * fold)[:, None]
        if keep is not None:
            relief += cloth * (0.0100 * fold + 0.0028 * noise(p * (1, 0.6, 1), 34, 58) + 0.0008 * (fine - 0.5))
        q = mix(q, np.array(look.canvas) * 0.50, 0.22 * ss(0.50, 0.85, noise(p * (1, 0.16, 1), 24, 55)) * (np.abs(n[:, 1]) < 0.6))
        q = mix(q, np.array(look.canvas) * 0.42, 0.55 * ss(1.75, 1.34, y) * ss(0.25, 0.75, 0.5 * mid + 0.5 * big))
        seam = np.abs((z + 3.06) % 0.945 - 0.4725)
        q = mix(q, np.array(look.canvas) * 0.34, 0.55 * ss(0.0045, 0.0015, np.abs(seam - 0.02)) + 0.18 * (seam < 0.02))
        relief -= cloth * (0.0020 * ss(0.0060, 0.0010, np.abs(seam - 0.02)) - 0.0010 * ss(0.021, 0.018, seam))
        # the hem: its seam, the eyelets (painted far off, near they are parts), and the creases that the rope draws into the cloth
        side = piece == 'canvas'
        low = np.where(side, np.where(level > 0, shape.HEM + 9, shape.hem(z * 1e3)), shape.HEM) / 1e3
        hem = (side | (piece == 'front')) & (y < low + 0.30)
        q = mix(q, np.array(look.canvas) * 0.40, 0.62 * hem * ss(0.0095, 0.0010, np.abs(y - low - shape.STITCH / 1e3)) * np.where(level > 0, 0.8, 0.62 + 0.38 * np.cos(np.where(side, z, x) * 2 * np.pi / 0.032)))      # (soft: a line thinner than a texel gets steps)
        gap = np.where(side, *[np.min([np.abs(q_ - v / 1e3) for v in k], 0) for q_, k in ((z, shape.EYES), (x, shape.FRONT_EYES))])
        r, turn = np.hypot(gap, y - low - shape.EYE / 1e3), np.arctan2(gap, y - low - shape.EYE / 1e3)
        crease = (0.5 + 0.5 * np.cos(9 * turn + 2.5 * (mid - 0.5))) ** 2 * np.exp(-r / 0.085) * (turn < 2.0)
        q = mix(q, np.array(look.canvas) * 0.34, hem * (0.42 * crease * (r > 0.017) + 0.40 * ss(0.030, 0.018, r)))
        q = mix(q, np.minimum(np.array(look.canvas) * 1.12, 235), 0.16 * hem * (0.5 - 0.5 * np.cos(9 * turn + 2.5 * (mid - 0.5))) ** 2 * np.exp(-r / 0.085) * (turn < 2.0))
        relief -= cloth * hem * (0.0020 * ss(0.0085, 0.0010, np.abs(y - low - shape.STITCH / 1e3)) + 0.0050 * crease * (r > 0.017) + 0.0030 * ss(0.034, 0.018, r))
        eye = hem & (level > 0) & (r < 0.018)
        q[eye] = np.where(r[eye, None] < 0.009, 22, np.array((112, 98, 66)))
        q[inner] = (q * np.array((0.60, 0.57, 0.50)))[inner]
        c[cloth] = q[cloth]

    # ---- joints of the bonnet, the louvres
    s = np.flatnonzero(np.isin(part, ('telo__bonnet', 'telo__shell')) & (n[:, 1] < 0.98))
    if len(s):
        front = 2.7425 + shape.LEAN * (1.05 - y[s])
        thick = np.where(level[s] > 0, 1.8, 1.0)
        slope = n[s] @ np.array((0, shape.LEAN, 1.0)) / np.hypot(1, shape.LEAN)
        gap = np.abs(z[s] - front) * 1e3 / np.sqrt(np.maximum(1 - slope ** 2, 0.02))
        gap = np.minimum(gap, np.where((z[s] < front) & (np.abs(n[s, 0]) > 0.6), np.abs(y[s] - 1.012) * 1e3, 99))
        c[s] = mix(c[s], np.array(look.dark) * 0.35, 0.9 * ss(3.4 * thick, 1.8 * thick, gap))
        relief[s] -= 0.0030 * ss(6.0, 1.5, gap)
        t = (np.interp(z[s] * 1e3, shape._B[:, 0], shape._B[:, 2]) / 1e3 - 0.052 - y[s]) / 0.172
        q = (z[s] - 0.026 * t - 1.880) / 0.0272
        on = (t > 0.03) & (t < 0.97) & (q > -0.3) & (q < 26.6) & (part[s] == 'telo__bonnet')
        slot = on & (np.abs((q % 1) - 0.5) < 0.22)
        c[s] = mix(c[s], np.array(look.dark) * 0.30, np.where(level[s] == 0, 0.65, 0.80) * slot)
        slots[s] = slot

    # ---- whitewash: thin, brushed on, washed off again by boots, hands and rain
    if look.white:
        there = ss(0.68, 0.48, 0.45 * noise(p, 2.4, 62) + 0.3 * mid + 0.25 * fine + 0.10 * ss(14, 0, mm) + 0.16 * (run - 0.5) * (up < 0.5))
        there *= np.where(np.isin(frame, WHEELS), 0.75, np.where(W, 0.62, 0.92)) * np.where(piece == 'floor', 0.25, 1.0) * np.where(np.isin(frame, ('Box54',)) | (piece == 'joints'), 0, 1)
        q = np.array((188.0, 189, 183)) * (0.88 + 0.12 * mid + 0.10 * fine)[:, None]
        c = np.where(out[:, None], mix(c, q, 0.88 * there), c)
        white_ = out * there
    sky = up ** 1.6 * (0.75 + 0.5 * big)
    o = out & ~room
    c[o] = mix(c, look.light, 0.20 * sky)[o]
    steep = ss(0.60, 0.30, np.abs(n[:, 1])) * fixed
    c[o] = mix(c, look.dark, 0.34 * ss(0.56, 0.86, run) * steep)[o]
    c[o] = mix(c, look.light, 0.16 * ss(0.60, 0.85, noise(p * (1, 0.10, 1), 40, 5)) * steep)[o]

    # ---- crosses, signs, writing
    fade = 0.90 - 0.55 * ss(0.55, 0.75, 0.6 * mid + 0.4 * fine)
    white, black = np.array((204, 200, 188.0)), np.array((30, 30, 31.0))
    def bar(s, u, v, r):                                       # noqa: E306
        q = cross(u, v, r)
        c[s] = mix(mix(c[s], white, fade[s] * (q == 1)), black, fade[s] * (q == 2))
    door = np.flatnonzero(np.isin(part, ('DOORL00__panel', 'DOORR00__panel')) & (np.abs(n[:, 0]) > 0.8))
    gate = np.flatnonzero(np.isin(part, ('Mesh01__boards', 'Mesh01__irons')) & (n[:, 2] < -0.6))
    if 'door' in look.cross:
        bar(door, z[door] - 1.20, y[door] - 1.13, 0.125)
    if 'gate' in look.cross:
        bar(gate, x[gate], y[gate] - 1.36, 0.15)
    for s, u, v in ((gate, -(x[gate] - 0.70), y[gate] - 1.45), (np.flatnonzero(part == 'Loft16__wing'), None, None)):
        if u is None:                                          # on the left front wing
            u, v = -(x[s] + 0.865), (y[s] - 0.86) * 1.15
            ok = (n[s, 2] > 0.35) & (z[s] > 2.5)
        else:
            ok = np.ones(len(s), bool)
        c[s] = mix(c[s], white if look is not CAMO else black, fade[s] * (sign(u, v, 0.075 if ok.all() else 0.060) & ok))
    wing = np.flatnonzero((part == 'Loft16__wing') & (n[:, 2] > 0.35) & (z > 2.5))
    if look.emblem == 'palm':                                  # the Africa Corps' on the doors, on a patch of the old grey that the sand left free; the 15th Panzer Division's beside the tactical sign
        u, v = np.where(x[door] > 0, z[door] - 1.235, 1.235 - z[door]), y[door] - 1.190
        c[door] = mix(c[door], GREY.paint, 0.85 * dabbed(u, v, 0.300, 0.345, 0.6 * mid[door] + 0.4 * fine[door]))
        c[door] = mix(c[door], (214, 210, 197), (0.97 - 0.35 * ss(0.58, 0.78, 0.6 * mid[door] + 0.4 * fine[door])) * africa_corps(u, v, 0.285))
        for s, u, v, high in ((wing, -(x[wing] + 0.865), (y[wing] - 0.728) * 1.06, 0.100), (gate, x[gate] - 0.500, y[gate] - 1.45, 0.125)):
            c[s] = mix(c[s], np.array(look.paint) * 1.08, 0.75 * dabbed(u, v, 1.35 * high, 1.35 * high, 0.6 * mid[s] + 0.4 * fine[s]))      # (red is lost on the brown)
            c[s] = mix(c[s], (150, 36, 26), np.maximum(fade[s], 0.6) * panzer_15(u, v, high))
    elif look.emblem == 'panzer 3':                            # the 3rd Panzer Division's, yellow and a hand high, beside the tactical sign in front and at the rear
        c[wing] = mix(c[wing], (184, 155, 64), fade[wing] * panzer_3(-(x[wing] + 0.865), (y[wing] - 0.728) * 1.06, 0.100))
        c[gate] = mix(c[gate], (184, 155, 64), fade[gate] * panzer_3(x[gate] - 0.500, y[gate] - 1.45, 0.120))
    s = door[level[door] < 2]
    if len(s) and 'door' not in look.cross:                    # weights and load, as the regulations wanted them on the doors
        for i, words in enumerate(('Leergew. 2700 kg', 'Nutzlast 3200 kg', 'Verladekl. I')):
            tall = 0.036
            im = softened(letters(words), tall, 0.0024)
            wide = tall * im.shape[1] / im.shape[0]
            # seen from the right side the lorry's front is on the right, from the left side on the left
            uu = np.where(x[s] > 0, z[s] - 1.235, 1.235 - z[s] + 0.27)
            ink = writing(im, uu, y[s] - (0.985 - 0.052 * i), wide, tall)
            c[s] = mix(c[s], look.text, 0.95 * ink * np.maximum(fade[s], 0.8))
    k = kind == 'Plate'
    if k.any():
        im = softened(letters(look.number), 0.077, 0.0017)
        for name, at, my, tall, way, half, hh in (('SPZtka00__plate', 0.0, 0.563, 0.078, -1, 0.262, 0.059), ('SPZtka01__plate', -0.776, 0.919, 0.076, 1, 0.238, 0.057)):
            q = np.flatnonzero(part == name)
            ww = min(tall * im.shape[1] / im.shape[0], 2 * half - 0.04)
            ink = writing(im, (x[q] - at) * way + ww / 2, y[q] - my + tall / 2, ww, tall) * (n[q, 2] * -way > 0.5)
            c[q] = mix(c[q] * (0.84 + 0.16 * mid[q])[:, None], (24, 24, 24), 0.93 * ink)
            rim = np.minimum(half - np.abs(x[q] - at), hh - np.abs(y[q] - my)) * 1e3
            c[q] = mix(c[q], (24, 24, 24), 0.9 * ss(6.5, 5.5, rim) * ss(2.0, 3.0, rim))
    s = np.flatnonzero((part == 'telo__badge') & (n[:, 2] > 0.6))
    if len(s):
        c[s] = np.array((150, 148, 140.0)) * (0.8 + 0.25 * mid[s])[:, None]
        for words, X, Y in (('OPEL', 0.069, 1.240), ('BLITZ', -0.061, 1.206)):
            im = softened(letters(words), 0.033, 0.0010)
            wide = 0.128
            u, v = -(x[s] - X), y[s] - (Y - 0.245 * x[s])
            ink = writing(im, u + wide / 2, v + 0.0165, wide, 0.033) * (np.abs(u) < 0.080)
            c[s] = mix(c[s], (40, 38, 36), 0.9 * ink)

    # ---- wear: edges rubbed light, chips to the paint below, rust
    use = P & ~(kind == 'Badge')
    rub = ss(6.0, 0.8, mm) * ss(0.28, 0.7, 0.6 * mid + 0.4 * fine)
    c[use] = mix(c, look.light, 0.40 * rub)[use]
    chip = ss(0.61, 0.69, 0.40 * mid + 0.35 * fine + 0.25 * grit + 0.13 * ss(4, 0.4, mm)) * ss(6, 1, mm) * (0.15 + 0.85 * ss(0.42, 0.62, big))
    c[use] = mix(c, look.under, 0.62 * chip)[use]
    spot = ss(0.72, 0.78, 0.5 * mid + 0.35 * fine + 0.15 * grit) * (0.35 + 0.65 * up)
    c[use] = mix(c, look.under, 0.45 * spot)[use]
    rust = ss(0.66, 0.78, 0.5 * mid + 0.5 * fine) * (ss(5, 0.5, mm) * ss(0.45, 0.65, big) + 0.35 * ss(0.95, 0.55, y) * fixed)
    c[use] = mix(c, (92, 58, 37), 0.42 * rust)[use]
    relief -= use * (0.0005 * np.clip(chip + spot, 0, 1) + 0.0006 * ss(3.5, 0.3, mm))
    relief += (P & fixed) * 0.0010 * (noise(p, 7, 81) - 0.5)             # sheet is never quite flat
    worn_ += use * np.clip(chip + spot + 0.5 * rust, 0, 1)
    for k_, to, much in (('Steel', (114, 112, 108), 0.50), ('Black', (92, 89, 84), 0.40), ('Seat', (128, 101, 74), 0.45), ('Chassis', (84, 62, 45), 0.35)):
        k = kind == k_
        c[k] = (c * (0.86 + 0.16 * mid + 0.10 * fine)[:, None])[k]
        c[k] = mix(c, to, much * ss(3.6, 0.4, mm) * ss(0.25, 0.6, mid))[k]
        metal += k * (k_ == 'Steel') * 0.6 * ss(3.6, 0.4, mm) * ss(0.25, 0.6, mid)
    irons = k = (kind == 'Steel') & np.isin(frame, ('Box06', 'Box06F', 'Box06O', 'Mesh01', 'Box30', 'Box45', 'Loft12'))      # the bed's irons are painted with it
    c[k] = mix(np.array(look.paint) * (0.72 + 0.2 * mid)[:, None], (88, 60, 42), 0.45 * ss(0.55, 0.72, 0.5 * mid + 0.5 * fine))[k]
    if look.white:
        c[k] = mix(c, (170, 171, 166), 0.45 * ss(0.62, 0.45, 0.5 * noise(p, 2.4, 62) + 0.5 * mid))[k]
    metal *= ~irons
    k = kind == 'Chrome'
    metal += k * 0.9 * ss(0.72, 0.58, 0.5 * mid + 0.5 * fine)
    c[k] = mix(c, (92, 66, 46), 0.45 * ss(0.58, 0.72, 0.5 * mid + 0.5 * fine))[k]
    k = kind == 'Chassis'
    c[k] = mix(c, (92, 64, 45), 0.40 * ss(0.45, 0.72, 0.6 * mid + 0.4 * fine))[k]
    relief += k * 0.0010 * (fine - 0.5)

    # ---- inside the cab: paint worn by hands and boots, the roof's lining, ribbed rubber on the floor, leather
    k = (kind == 'Inside')
    if k.any():
        q = c * (0.88 + 0.12 * mid + 0.08 * big)[:, None]
        q = mix(q, (74, 66, 50), 0.45 * ss(0.50, 0.78, 0.6 * mid + 0.4 * big) * ss(1.5, 0.75, y))
        q = mix(q, (70, 62, 50), 0.55 * ss(0.60, 0.70, 0.45 * mid + 0.35 * fine + 0.2 * ss(5, 0.5, mm)))
        seam = np.isin(piece, ('card',)) & (np.abs(np.abs(y - 1.10) - 0.33) < 0.0022)
        q[seam] *= 0.45
        lid = np.maximum(np.abs(x - 0.385) - 0.168, np.abs(y - 1.382) - 0.060) * 1e3
        q = mix(q, (26, 23, 19), 0.8 * (piece == 'glovebox') * ss(2.4, 1.2, np.abs(lid)))
        relief -= k * (0.0015 * seam + 0.0020 * (piece == 'glovebox') * ss(4.0, 1.0, np.abs(lid)))
        c[k] = q[k]
    k = part == 'Object01__floor'
    if k.any():
        rib = (x * 1e3 % 16) < 6
        relief += k * 0.0012 * (0.5 + 0.5 * np.cos((x * 1e3 - 3) / 16 * 2 * np.pi))
        c[k] = mix(np.where(rib[:, None], c * 1.35, c), (96, 85, 68), 0.40 * ss(0.30, 0.8, 0.5 * mid + 0.5 * big))[k]
    k = kind == 'Seat'
    if k.any():
        crack = np.abs(noise(p, 60, 15) - 0.5)
        c[k] = mix(c, (38, 28, 21), 0.45 * ss(0.030, 0.008, crack))[k]
        c[k] = mix(c, (110, 84, 60), 0.35 * ss(0.45, 0.70, big) * up)[k]
        relief += k * (0.0020 * noise(p, 14, 16) - 0.0006 * ss(0.030, 0.008, crack))
        seam = k & (level > 0)
        c[seam] = (c * np.where(np.abs((x % 0.11) - 0.055) > 0.050, 0.62, 1.0)[:, None])[seam]
    s = np.flatnonzero((part == 'palubka__cluster') & (n[:, 2] < -0.6))
    if len(s):
        q = np.full((len(s), 3), 19.0)
        for X, Y, r, first, last, marks, hand in ((-0.472, 1.388, 0.054, -130, 130, 11, -130), (-0.300, 1.388, 0.054, -60, 60, 5, -34), (-0.386, 1.330, 0.026, -50, 50, 3, 10)):
            u, v = -(x[s] - X), y[s] - Y                       # as the driver sees it, u to the right
            u = -u
            e, t = np.hypot(u, v), np.degrees(np.arctan2(u, v))
            on = e < r * 1.05
            q[on & (e > r * 0.93)] = (128, 126, 118)
            step = (last - first) / (marks - 1)
            near = np.abs((t - first + step / 2) % step - step / 2) * np.radians(1) * e
            q[on & (t > first - 4) & (t < last + 4) & (e < r * 0.86) & (e > r * 0.62) & (near < r * 0.028)] = (208, 204, 186)
            half = step / 2
            near = np.abs((t - first + half / 2) % half - half / 2) * np.radians(1) * e
            q[on & (t > first - 2) & (t < last + 2) & (e < r * 0.86) & (e > r * 0.74) & (near < r * 0.018)] = (180, 176, 160)
            w = np.radians(hand)
            q[on & (np.abs(u * np.cos(w) - v * np.sin(w)) < r * 0.03) & (u * np.sin(w) + v * np.cos(w) > -r * 0.15) & (e < r * 0.78)] = (206, 120, 66)
            q[e < r * 0.09] = (84, 82, 76)
            q[on] = mix(q[on], (150, 154, 152), 0.13 * ss(0.0, r, (v + u)[on]))
        c[s] = q

    # ---- wheels: grooves and blocks of the tread, the holes in the far discs
    r, a = np.hypot(y, z), np.arctan2(y, z)
    at = np.where(frame == 'RWHEEL', np.where(x < 0, -0.135, 0.135), 0.0)
    across = np.abs(x - at)
    k = (kind == 'Rubber') & np.isin(frame, WHEELS)
    if k.any():
        for ring in (0.292, 0.318, 0.404):
            c[k] = mix(c, (22, 21, 20), 0.6 * ss(0.0028, 0.0009, np.abs(r - ring)))[k]
            relief -= k * 0.0013 * ss(0.0050, 0.0010, np.abs(r - ring))
        relief += k * 0.0008 * (fine - 0.5)
        side = k & (r < 0.440)
        c[side] = mix(c, look.dust, 0.20 * ss(0.32, 0.7, 0.5 * mid + 0.5 * big))[side]
        tread = k & (r >= 0.440) & (piece != 'lugs')
        w = (a / (2 * np.pi) * 92) % 1
        zig = (np.abs(w - 0.5) - 0.25) * 0.020
        groove = (np.abs(across - 0.036 + zig) < 0.0042) | (np.abs(across + zig * 0.6) < 0.0036)
        w = (a / (2 * np.pi) * 46 + np.where(x < at, 0.5, 0)) % 1
        groove |= (across > 0.056) & (np.abs(w - 0.5) > 0.27)
        c[tread] = np.where(groove[:, None], c * 0.42, mix(c, (92, 85, 75), 0.50 * ss(0.3, 0.65, 0.5 * mid + 0.5 * fine)))[tread]
        relief -= tread * groove * 0.0035
        k = piece == 'lugs'
        c[k] = mix(c, (92, 85, 75), 0.50 * ss(0.3, 0.65, 0.5 * mid + 0.5 * fine))[k]
    k = P & np.isin(frame, WHEELS)
    if k.any():
        c[k & (np.abs(r - 0.252) < 0.004)] *= 0.55
        relief -= k * 0.0015 * ss(0.0070, 0.0020, np.abs(r - 0.252))
        far = k & (level > 0) & np.char.startswith(piece, 'disc')
        turn = np.abs((np.degrees(a) - 90 + 30) % 60 - 30) * np.radians(1) * r
        c[far & ((turn / 0.040) ** 2 + ((r - 0.202) / 0.025) ** 2 < 1)] = (15, 14, 13)
        turn = np.abs((np.degrees(a) - 60) % 60 - 30) * np.radians(1) * r
        c[far & (np.hypot(turn, r - 0.106) < 0.017)] = np.array(look.dark) * 0.7
        c[far & (level > 1) & (r < 0.07)] = np.array(look.light) * 0.8

    # ---- the radiator and, far away, the bars before it; lamps; mirrors
    k = part == 'telo__radiator'
    if k.any():
        q = np.full((len(p), 3), 11.0)
        q[(level < 2) & ((np.abs((x * 1e3) % 7 - 3.5) < 0.9) | (np.abs((y * 1e3) % 7 - 3.5) < 0.9))] = 24.0
        gap = 0.246 / 6.55
        bar = (level > 1) & (np.abs((np.abs(x) + gap / 2) % gap - gap / 2) < np.where(np.abs(x) < gap / 2, 0.018, 0.0095))
        q = np.where(bar[:, None], c * 0 + np.array(look.paint) * 0.92, q)
        c[k] = q[k]
    k = np.isin(part, ('light01__lens', 'light04__lens'))
    if k.any():
        u, v = np.abs(x[k]) - 0.700, y[k] - 1.070
        q = np.array(look.lens, float) * (0.80 + 0.13 * np.sin(u * 420))[:, None]
        q = mix(q, (232, 232, 220), 0.7 * ss(0.5, 0.05, np.hypot(u + 0.022, v - 0.028) / 0.096))
        c[k] = mix(q, (62, 60, 52), 0.75 * ss(0.62, 1.0, np.hypot(u, v) / 0.098))
        relief[k] += 0.0005 * np.sin(u * 420)
    k = np.char.startswith(piece, 'glass') & (kind == 'Lens')
    c[k] = np.stack((118 + 420 * (y[k] - 1.66), 126 + 440 * (y[k] - 1.66), 132 + 460 * (y[k] - 1.66)), 1)
    k = kind == 'Red'
    c[k] = mix(c * (0.8 + 0.3 * np.sin(y * 1500))[:, None], (205, 92, 76), 0.35 * ss(0.62, 0.8, mid))[k]

    # ---- the lacing: hemp, dark between its strands and greasy where hooks and hands rub it; brass eyelets
    k = np.flatnonzero(np.isin(part, ('Box15__rope', 'Box15__knots')))
    if len(k):
        ways = [q / 1e3 for q in shape.lacing()]
        A, B = np.concatenate([q[:-1] for q in ways]), np.concatenate([q[1:] for q in ways])
        s = np.stack((np.abs(x[k]), y[k], z[k]), 1)
        off = nearest(s, A, B, 0.02)[0] * 1e3
        q = np.array((214, 188, 138.0)) * (0.84 + 0.20 * noise(p[k], 260, 81) + 0.14 * mid[k])[:, None]
        valley = np.where((level[k] == 0) & (off < 8), ss(6.0, 4.7, off), 0)
        q = mix(q, (58, 47, 32), 0.80 * valley)
        q = mix(q, (92, 76, 54), 0.45 * ss(1.30, 1.25, y[k]) + 0.25 * ss(0.5, 0.75, big[k]))
        c[k] = q
        relief[k] -= 0.0012 * valley
    k = piece == 'eyes'
    metal += 0.8 * k
    c[k] = mix(np.array((186, 152, 84)) * (0.80 + 0.30 * mid)[:, None], (84, 78, 52), 0.50 * ss(0.50, 0.72, fine))[k]
    c[piece == 'holes'] = 14

    # ---- snow or dust: thrown up by the wheels, lying on what is flat
    dust = np.array(look.dust, float)
    low = np.where(fixed, ss(1.15, 0.45, y), 0.62)
    sticks = np.where(room, 0.28, 1.0) * np.where(np.isin(kind, ('Plate', 'Lens', 'Red', 'Badge')), 0.4, 1.0) * np.where(cloth, 0.35, 1.0)
    amount = (0.05 + 0.46 * low * ss(0.10, 0.75, 0.5 * big + 0.5 * mid) + 0.17 * up * ss(0.30, 0.75, mid)) * sticks * look.dusty
    amount += 0.20 * np.where(fixed & ~room & ~cloth, ss(0.55, 0.0, np.abs(z - 1.70)) + ss(0.55, 0, np.abs(z + 1.95)), 0) * ss(1.1, 0.5, y) * ss(0.2, 0.7, mid)
    splash = ss(0.60, 0.74, 0.5 * noise(p, 45, 11) + 0.5 * fine) * low * sticks
    dusty = np.clip(amount + 0.25 * splash, 0, 0.85) * (0.5 + 0.5 * np.clip(ao, 0, 1))
    c = mix(c, dust * (0.86 + 0.25 * fine[:, None]), dusty)
    relief += np.where(fixed, 0.0009, 0.0004) * splash * fine
    if look.white:
        lies = ss(0.55, 0.85, n[:, 1]) * ss(0.40, 0.62, 0.5 * noise(p, 5, 71) + 0.3 * mid + 0.2 * np.clip(ao, 0, 1)) * fixed * ~room * ~inner * (piece != 'floor')
        lies = np.maximum(lies, 0.75 * (piece == 'canvas') * ~inner * ss(0.54, 0.70, 0.22 * big + 0.28 * noise(p * (1, 0.35, 1), 9, 72) + 0.38 * mid + 0.28 * np.clip(n[:, 1], 0, 1)))
        c = mix(c, np.array((212.0, 216, 220)) * (0.90 + 0.12 * fine)[:, None], 0.90 * lies)
        snow = lies
        relief += 0.0040 * lies * (0.5 + 0.5 * mid)
        thrown = np.isin(frame, WHEELS) & ~np.isin(piece, ('drum',)) | fixed & (y < 0.75) & ~room
        c = mix(c, (186, 190, 194), 0.34 * thrown * ss(0.46, 0.66, 0.35 * noise(p, 9, 73) + 0.35 * mid + 0.3 * fine))
    under = fixed & (n[:, 1] < -0.5) & ~room & (y < 1.25)
    c = mix(c, (50, 45, 38), 0.45 * under)

    # ---- grime in the corners, light from above; the cab is closed: lift its light
    c = mix(c, np.array(look.dark, float) * 0.45, 0.48 * ss(0.55, 0.10, ao))
    open_ = np.where(room, np.clip(ao * 1.3 + 0.28, 0, 1), np.where(cloth, np.clip(0.35 + 0.75 * ao, 0, 1), ao))
    c *= ((0.34 + 0.66 * open_ ** 1.05) * (0.95 + 0.13 * n[:, 1]))[:, None]
    gloss = np.clip(n @ np.array((-0.3, 0.85, 0.42)), 0, 1) ** 9 * ao
    c += (gloss * np.where(P & ~room, 9, 2))[:, None] * np.array((0.97, 0.99, 1.0))
    if keep is not None:
        shown = kind.copy()                                    # the kinds that `shining` knows
        for k_, like in (('Inside', 'Paint'), ('Plate', 'Paint'), ('Badge', 'Paint'), ('Red', 'Lens'), ('Dial', 'Lens'), ('Black', 'Dark'), ('Chassis', 'Muffler'), ('Chrome', 'Steel'), ('Seat', 'Wood'), ('Rope', 'Canvas')):
            shown[kind == k_] = like
        shown[irons] = 'Paint'
        zero = np.zeros(len(p))
        shining(keep, p, shown, ao, noise, mid, fine, relief, zero, rub=rub, worn=worn_, metal=metal, soot=zero, there=white_, slot=np.maximum(slots, piece == 'holes'), wet=zero,
                dusty=np.maximum(dusty, 0.7 * snow), under=under, skin=np.where(np.isin(frame, WHEELS), 0.30, 0.45))
    return c


def burnt(p, n, ids, names, ao, d, noise, letters, look):
    """The same after the fire: soot, bare rust, ash on top."""
    c = painted(p, n, ids, names, ao, d, noise, letters, look)
    noise = askew(noise)
    kind = np.array([x[1] for x in names])[ids]
    big, mid, fine = noise(p, 4, 20), noise(p, 17, 21), noise(p, 95, 22)
    soft = 0.5 * big + 0.3 * mid + 0.2 * fine
    c = c * 0.42
    rust = np.stack((92 + 30 * fine, 52 + 18 * fine, 30 + 8 * fine), 1) * (0.35 + 0.65 * ao)[:, None]
    metal = ~np.isin(kind, ('Canvas', 'Rubber', 'Seat', 'Wood'))
    c = mix(c, rust * 0.80, np.where(metal, 0.72 * ss(0.42, 0.64, soft), 0.10))
    k = kind == 'Wood'
    c[k] = mix(c * 0.6, (12, 11, 10), 0.8 * ss(0.35, 0.6, soft))[k]
    c = mix(c, (15, 14, 13), 0.75 * ss(0.50, 0.68, 0.6 * noise(p, 6, 23) + 0.4 * mid))
    c = mix(c, (96, 92, 86), 0.34 * np.clip(n[:, 1], 0, 1) * ss(0.52, 0.75, 0.5 * mid + 0.5 * fine) * ao)
    return c
