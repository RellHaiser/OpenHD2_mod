"""What is painted where on the Sturmgeschuetz III Ausf. G (tools/build_stug3g.py): three paints, crosses and numbers, joints, Zimmerit. The rest (tread, gratings, dust, wear, soot, wheels) is that of the
Panzer III Ausf. J, whose hull and running gear it has: panzer3j_paint.py, which gets this vehicle's places as `tank`.

Places are in metres in the game's axes (x right, y up, z ahead). Colours are 0 to 255.
"""
from types import SimpleNamespace

import numpy as np

import panzer3j_paint as base
import stug3g_parts as plan
import stug3g_source as shape
from jeep_paint import Look, mix
from surf import ss

# the winter of 1942: dark grey all over, white numbers
EUROPE = Look(**{**base.EUROPE.__dict__, 'number': '213', 'ink': (196, 196, 188), 'edge': None})
# the same under whitewash, which rain, boots and hands take off again
WINTER = Look(**{**base.WINTER.__dict__, 'number': '322', 'ink': (138, 32, 28), 'edge': None})
# 1944: dark yellow under olive green and red-brown in upright stripes, Zimmerit, black numbers with a white edge
SKIRTS = Look(paint=(149, 131, 90), camo=(), under=(90, 62, 48), light=(180, 163, 122), dark=(78, 68, 46), dust=(136.0, 118, 88), dusty=0.66, zimmerit=1.0, white=0.0,
              number='802', ink=(30, 30, 30), edge=(206, 203, 192), lens=(168, 168, 156))
STRIPES = ((82, 92, 62), 40, 0.535), ((112, 66, 54), 47, 0.610)                  # their tones, noise and how much of each there is
CELL, TILE = (0.0300, 0.0255), (8, 6)                    # the waffle's pits: across and up the plate; so many are on the stamp
# what has Zimmerit: all that a man on foot can reach with a magnet, but not the cast parts and not the roof
PASTE = ('telo__noseplate', 'telo__glacisplate', 'telo__overhang', 'vez__body', 'vez__bay', 'vez__box', 'vez__face', 'vez__facebolted', 'Loft04__flaps', 'Loft05__flaps')


def coat(c, p, n, part, frame, piece, kind, level, look, mm, noise):
    """Camouflage in stripes and Zimmerit: the colours, the paste's height in metres, and where it is off."""
    none = np.zeros(len(p))
    if not look.zimmerit:
        return c, none, none
    x, y, z = p.T
    mid, fine = noise(p, 17, 1), noise(p, 90, 2)
    P = np.isin(kind, ('Paint', 'Wheel'))
    plain = (kind == 'Wheel') | np.isin(piece, ('stays', 'arms', 'bumps'))
    gun = frame == 'BARREL02_00'
    # upright on the plates, blotches on what is level or cast, rings on the barrel
    side = ss(0.75, 0.45, np.abs(n[:, 1]))[:, None]
    cast = np.isin(piece, ('mantlet', 'sleeve'))[:, None]
    q = np.where(gun[:, None], p * (0.8, 0.8, 2.9) + 31, np.where(cast, p * 2.5 + 17, p * (2.5, 1.0, 2.5) * (1 - side) + p * (3.1, 0.85, 3.1) * side))
    q = q + 0.05 * (np.stack([noise(p, 7, 70 + i) for i in range(3)], 1) - 0.5)
    for tone, seed, less in STRIPES:
        f = noise(q + 0.37 * seed, 1.9, seed) + 0.10 * (noise(p, 9, seed + 1) - 0.5)
        k = ss(less - 0.012, less + 0.028, f) * np.where(plain, 0.0, 1.0) * np.where(frame == 'SPR', 0.0, 1.0)
        c = np.where(P[:, None], mix(c, np.array(tone, float) * (0.92 + 0.16 * mid)[:, None], 0.93 * k), c)

    k = np.isin(part, PASTE) & (level < 3) & P
    k &= ~np.isin(part, ('vez__body', 'vez__bay', 'vez__box')) | (n[:, 1] < 0.93)
    k &= (n[:, 1] > -0.6) & ((piece != 'flaps') | ((z > 0) & (n[:, 1] > 0.3)))
    if not k.any():
        return c, none, none
    # the plate's own axes: level along it and up its slope
    flat = np.sqrt(np.clip(1 - n[:, 1] ** 2, 1e-4, 1))
    along = (x * n[:, 2] - z * n[:, 0]) / flat
    high = (y - n[:, 1] * (p * n).sum(1)) / flat
    a = along / CELL[0] + 0.5 * (noise(p, 5, 60) - 0.5) + 0.3 * (noise(p, 23, 64) - 0.5)
    b = high / CELL[1] + 0.9 * (noise(p, 4, 63) - 0.5) + 0.3 * (noise(p, 23, 65) - 0.5)
    u, v = a - np.floor(a) - 0.5, b - np.floor(b) - 0.5
    pit = ss(0.40, 0.24, np.abs(u)) * ss(0.38, 0.20, np.abs(v)) * (0.55 + 0.9 * np.clip(noise(p, 6, 66), 0, 1))
    ta, tb = a / TILE[0], b / TILE[1]
    edge = np.minimum(np.abs(ta - np.round(ta)) * TILE[0] * CELL[0], np.abs(tb - np.round(tb)) * TILE[1] * CELL[1]) * 1e3
    line = ss(3.4, 1.2, edge) * (0.5 + 0.5 * ss(0.35, 0.6, mid))
    gone = ss(0.690, 0.715, 0.66 * noise(p, 2.4, 61) + 0.34 * mid + 0.04 * ss(20, 0, mm))
    light = np.where(n[:, 1] < 0.8, v, 0) * 2              # the sky lights the pit's lower edge, the upper one is in shadow
    q = c * (1.05 - 0.27 * pit - 0.22 * pit * light - 0.25 * line)[:, None]
    q = mix(q, np.array(look.under, float), 0.60 * gone)
    q = mix(q, np.array(look.dark, float) * 0.5, 0.6 * ss(0.25, 0.5, gone) * ss(0.8, 0.5, gone))
    c = np.where(k[:, None], q, c)
    rise = (0.0034 - 0.0027 * pit - 0.0018 * line) * (1 - gone) + 0.0004 * (fine - 0.5)
    return c, k * rise, k * 0.6 * gone


def bolt_places():
    """Screws that are only painted: the rear deck's."""
    dy = lambda v: float(shape.deck_y(v * 1e3)) / 1e3                        # noqa: E731
    return np.array([(s * 0.90, dy(z), z) for s in (-1, 1) for z in np.arange(-2.40, -1.72, 0.17)] + [(x, dy(-2.44), -2.44) for x in np.arange(-0.80, 0.85, 0.20)])


def joints(p, n, part, piece):
    """Welds and joints that are only painted: the hull's are the tank's; the casemate's roof has its own."""
    yield from base.joints(p, n, part, piece)
    x, y, z = p.T
    yield (part == 'vez__body') & (n[:, 1] > 0.9), np.minimum(np.abs(np.abs(x) - shape.RIDGE / 1e3), np.abs(z - 0.52) + 9 * (np.abs(x) > shape.RIDGE / 1e3))


def crosses(p, n, part):
    """On the casemate's sides and behind."""
    x, y, z = p.T
    yield (part == 'vez__box') & (np.abs(n[:, 0]) > 0.8) & (np.abs(z) < 0.8), z - 0.28, y - 1.545, 0.125
    yield behind(p, n, part)


def numbers(p, n, piece):
    """The same for the number, with its height."""
    x, y, z = p.T
    yield (piece == 'box') & (np.abs(n[:, 0]) > 0.8) & (np.abs(x) > 1.1) & (np.abs(z) < 0.8), (z + 0.16) * np.sign(x), y - 1.545, 0.190


def late_crosses(p, n, part):
    """On the skirts, under the number, and behind."""
    x, y, z = p.T
    yield np.char.endswith(part, '__skirts') & (n[:, 0] * np.sign(x) > 0.8), z + 0.47, y - 1.235, 0.145
    yield behind(p, n, part)


def late_numbers(p, n, piece):
    x, y, z = p.T
    yield (piece == 'skirts') & (n[:, 0] * np.sign(x) > 0.8), (z + 0.47) * np.sign(x), y - 1.585, 0.390


def behind(p, n, part):
    return (part == 'telo__overhang') & (n[:, 2] < -0.6), p[:, 0] + 0.565, p[:, 1] - 0.985, 0.100


TANK = SimpleNamespace(**{**base.TANK.__dict__, 'shape': shape, 'plan': plan, 'bolts': bolt_places, 'bolted': ('telo__upper',), 'joints': joints, 'crosses': crosses, 'numbers': numbers, 'coat': coat, 'turns': False})
LATE = SimpleNamespace(**{**TANK.__dict__, 'crosses': late_crosses, 'numbers': late_numbers})


def narrow(letters, soft=0):
    """The numbers are taller than wide, and sharp. soft: the edge's width in the picture's dots, for a map as coarse as the skirts'."""
    def drawn(text):
        im = letters(text, 160)
        im = im[:, (np.arange(int(im.shape[1] * 0.70)) / 0.70).astype(int)].astype(float)
        for ax in (0, 1) if soft else ():
            im = np.apply_along_axis(np.convolve, ax, np.pad(im, [(soft, soft) if a == ax else (0, 0) for a in (0, 1)]), np.ones(soft) / soft, 'same')
        return im
    return drawn


def painted(p, n, ids, names, ao, d, noise, letters, look, keep=None):
    return base.painted(p, n, ids, names, ao, d, noise, narrow(letters, 7 if look.zimmerit else 0), look, keep, LATE if look.zimmerit else TANK)


def burnt(p, n, ids, names, ao, d, noise, letters, look, keep=None):
    return base.burnt(p, n, ids, names, ao, d, noise, narrow(letters, 7 if look.zimmerit else 0), look, keep, LATE if look.zimmerit else TANK)
