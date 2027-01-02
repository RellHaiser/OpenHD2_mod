"""What is painted where on the Carro Armato M13/40 (tools/build_m1340.py): sand over grey-green, the army's tactical marks, seams. The rest (dust, wear, soot, wheels) is that of the Panzer III Ausf. J,
panzer3j_paint.py, which gets this tank's places as `tank`.

The marks follow the Royal Army's rules of 1941: on the turret's sides and behind a rectangle of 20 by 12 cm, its colour for the company (light blue: the second), white bars in it for the platoon (two), a white
figure above it for the tank in the platoon; on the turret's roof a white disc, by which aircraft knew their own; in front and behind white number plates with a red "RoEto" and a black number. That one is made up.
Places are in metres in the game's axes (x right, y up, z ahead). Colours are 0 to 255.
"""
import functools
from types import SimpleNamespace

import numpy as np

import m1340_parts as plan
import m1340_source as shape
import panzer3j_paint as base
from jeep_paint import Look, mix, writing
from surf import ss
from tiger_paint import heads

NUMBER, TANK_NUMBER = '3618', '4'
SAND = Look(paint=(171, 146, 101), camo=(), under=(88, 88, 68), light=(203, 181, 138), dark=(116, 97, 64), dust=(168.0, 144, 104), dusty=0.80, zimmerit=0.0, white=0.0,
            number=NUMBER, ink=(200, 196, 182), edge=None, lens=(168, 168, 156))
RED, INK, WHITE, BLUE = (142, 32, 26), (28, 27, 26), (212, 208, 194), (96, 140, 172)
low = lambda y: (y - shape.DOWN) / 1e3                   # noqa: E731
SIDE, UP = 62.0, 1975.0                                  # the marks on the turret's round part: degrees from straight behind, height (mm)
DISC = (0.0, -0.235, 0.315)                              # the white disc on the roof: X, Z, radius


def coat(c, p, n, part, frame, piece, kind, level, look, mm, noise, letters):
    """What lies under the dust: the grey-green that shows through the sand, the marks, the gratings of the far levels, the wheels' holes."""
    none = np.zeros(len(p))
    x, y, z = p.T
    mid, fine = noise(p, 17, 1), noise(p, 90, 2)
    P = np.isin(kind, ('Paint', 'Wheel'))
    thin = ss(0.60, 0.76, 0.5 * noise(p * (1, 0.7, 1), 4.2, 51) + 0.3 * mid + 0.2 * fine) * np.where(np.isin(frame, ('ROA', 'SPR', 'IDL')), 0.7, 1.0)      # the sand was sprayed on in the field, and not everywhere as thick
    c = np.where(P[:, None], mix(c, np.array(look.under, float) * (0.95 + 0.15 * fine)[:, None], 0.42 * thin), c)
    fade = 0.95 - 0.55 * ss(0.56, 0.76, 0.6 * mid + 0.4 * fine)

    def words(s, what, u, v, tall, tone, wide=None):
        im = letters(what)
        wide = wide or tall * im.shape[1] / im.shape[0]
        c[s] = mix(c[s], tone, fade[s] * writing(im, u + wide / 2, v + tall / 2, wide, tall))

    def army(s, u, v, tall):
        """The Royal Army's letters, R and E with a small o and to raised above a line; u = 0 is where they begin. They are 2.1 times as long as high."""
        for what, at, high, rise in (('R', 0.32, 1.0, 0.0), ('o', 0.80, 0.52, 0.24), ('E', 1.24, 1.0, 0.0), ('to', 1.80, 0.52, 0.24)):
            words(s, what, u - at * tall, v - rise * tall, high * tall, RED, {'R': 0.56, 'o': 0.26, 'E': 0.50, 'to': 0.46}[what] * tall)
            if what in ('o', 'to'):
                line = (np.abs(u - at * tall) < (0.13 if what == 'o' else 0.23) * tall) & (np.abs(v + 0.12 * tall) < 0.045 * tall)
                c[s] = mix(c[s], RED, 0.9 * fade[s] * line)
    # ---- the company's rectangle and the tank's figure: u to the right of who looks at it
    s = np.flatnonzero((part == 'vez__bowl') & (np.abs(n[:, 1]) < 0.6) & (z < 0.06))
    if len(s):
        r = np.hypot(x[s], z[s])
        a = np.degrees(np.arctan2(x[s], -z[s]))
        for middle in (-SIDE, 0.0, SIDE):
            u, v = np.radians(a - middle) * r, y[s] - low(UP)
            box = (np.abs(u) < 0.100) & (np.abs(v) < 0.060)
            c[s] = mix(c[s], BLUE, 0.95 * fade[s] * box)
            c[s] = mix(c[s], WHITE, 0.95 * fade[s] * (box & (np.abs(np.abs(u) - 0.034) < 0.013)))
            words(s, TANK_NUMBER, u, v - 0.140, 0.120, WHITE)
    # ---- the disc for aircraft
    s = np.flatnonzero(np.isin(frame, ('vez', 'Mesh01', 'Mesh04', 'poklop')) & np.isin(piece, ('walls', 'bowl', 'leaves', 'bulge')) & (n[:, 1] > 0.8))
    c[s] = mix(c[s], WHITE, 0.90 * fade[s] * ss(DISC[2] + 0.002, DISC[2] - 0.002, np.hypot(x[s] - DISC[0], z[s] - DISC[1])))
    # ---- the number plates: in front painted on the nose, behind a sheet with two lines
    s = np.flatnonzero((part == 'telo__nose') & (n[:, 2] > 0.5))
    if len(s):
        u, v = -0.325 - x[s], (np.arctan2(n[s, 1], n[s, 2]) - 0.05) * shape.ROUND / 1e3      # (the nose is round: v goes along it)
        box = (np.abs(u) < 0.190) & (np.abs(v) < 0.045)
        c[s] = mix(c[s], WHITE, 0.95 * fade[s] * box)
        army(s, u + 0.172, v, 0.066)
        words(s, NUMBER, u - 0.078, v, 0.066, INK, 0.190)
    s = np.flatnonzero((part == 'Line04__plate') & (n[:, 2] < -0.5))
    k = part == 'Line04__plate'
    c[k] = (np.array(WHITE, float) * (0.90 + 0.10 * mid)[:, None])[k]
    if len(s):
        u, v = x[s] + 0.372, (y[s] - low(884)) * 1.03
        army(s, u + 0.085, v - 0.036, 0.058)
        words(s, NUMBER[0], u - 0.072, v - 0.036, 0.060, INK)
        words(s, NUMBER[1:], u, v + 0.038, 0.064, INK, 0.172)
    # ---- far off the gratings are one plate: their slats
    k = (piece == 'gridflat') & (n[:, 1] > 0.5)
    if k.any():
        ax, (z1, z0), (x0, x1) = np.abs(x) * 1e3, plan.GRID[0], plan.GRID[1]
        inside = (ax > x0) & (ax < x1) & (z * 1e3 > z0) & (z * 1e3 < z1)
        c[k] = mix(c, (24, 22, 20), 0.85 * inside * ss(7, 10, np.abs((ax - x0) % 29 - 14.5)))[k]
    # ---- the wheels: four times three small holes in the road wheels' dish, bolts round the hub; far off the idler's openings
    r, a = np.hypot(y, z), np.arctan2(y, z)
    out, pit = np.abs(n[:, 0]) > 0.5, np.array((22.0, 20, 18))
    k = (frame == 'ROA') & out & (r < 0.125)
    if k.any():
        e = np.full(len(p), 9.0)
        for d in (-0.34, 0.0, 0.34):
            q = (a - d + np.pi / 4) % (np.pi / 2) - np.pi / 4
            e = np.minimum(e, np.hypot(r * np.cos(q) - 0.082, r * np.sin(q)))
        c[k] = mix(c, pit, 0.85 * ss(0.0095, 0.0075, e))[k]
        c = heads(c, y, z, 0.038, 6, 0.0075, look, k & (np.abs(x) > 1.08))
    return c, none, 0.25 * P * thin


def joints(p, n, part, piece):
    """Seams that are only painted: the turret's between its round and its flat part, the glacis' across, the crew's room behind, the engine's ridge."""
    x, y, z = p.T
    yield np.isin(part, ('vez__walls', 'vez__bowl')) & (np.abs(n[:, 1]) < 0.6) & (z > -0.1), np.abs(z - shape.SEAM / 1e3)
    yield (part == 'telo__glacis') & (n[:, 1] > 0.6), np.abs(z - 1.485)
    yield (part == 'telo__crew') & (n[:, 1] > 0.8), np.abs(z + 0.372) + 9 * (np.hypot(x, z) < 0.7)
    yield np.isin(part, ('telo__crew',)) & (np.abs(n[:, 0]) > 0.8), np.abs(z + 0.300)
    yield (part == 'telo__crew') & (n[:, 2] > 0.6), np.abs(x - 0.302)
    yield (part == 'telo__engine') & (n[:, 1] > 0.6), np.minimum(np.abs(z + 0.580), np.abs(z + 1.200))
    yield (part == 'telo__tub') & (np.abs(n[:, 0]) > 0.8), np.minimum(np.abs(z + 1.365), np.abs(y - low(1040)) + 9 * (z > -0.5))


def openings(frame, y, z):
    """The idler's six openings, for the levels where it is one piece."""
    r, a = np.hypot(y, z), (np.arctan2(y, z) + np.pi / 6) % (np.pi / 3) - np.pi / 6
    return (frame == 'IDL') * ss(0.100, 0.108, r) * ss(0.204, 0.196, r) * ss(0.060, 0.052, np.abs(r * np.sin(a)))


NOTHING = lambda *a: ()                                  # noqa: E731
PLACES = SimpleNamespace(ROLLERS=({1: (99e3,), -1: (99e3,)}, 0.0), DECK=shape.DECK, AXIS=shape.AXIS)          # (what the other paint asks for)
TANK = SimpleNamespace(**{**base.TANK.__dict__, 'shape': PLACES, 'plan': SimpleNamespace(PIPE=(plan.PIPE[0], plan.PIPE[1] - shape.DOWN, plan.PIPE[2])), 'bolted': (), 'joints': joints, 'crosses': NOTHING, 'numbers': NOTHING,
                          'turns': False, 'pipes': (1.00, 1.18), 'eight': False, 'reach': (0.122, 0.350, 0.262), 'openings': openings,
                          'rings': (('SPR', ((0.222, 8, 0.0150),)), ('IDL', ((0.056, 6, 0.0090),)))})


def settled(p, n, ids, names, ao):
    """The turret's shadow on the roof as a round one: the turret turns, its outline must not stay behind in the paint."""
    part = np.array([x[0] for x in names])[ids].astype(str)
    roof = (part == 'telo__crew') & (n[:, 1] > 0.6)
    r = np.hypot(p[:, 0], p[:, 2])
    ao = np.where(roof & (r < 1.35), np.maximum(ao, 0.72), ao)
    return np.where(roof & (r < 1.02), 0.24 + 0.66 * ss(0.78, 1.02, r), ao)


def by(how, p, n, ids, names, ao, d, noise, letters, look, keep):
    tank = SimpleNamespace(**{**TANK.__dict__, 'coat': functools.partial(coat, letters=letters)})
    return how(p, n, ids, names, settled(p, n, ids, names, ao), d, noise, letters, look, keep, tank)


def painted(p, n, ids, names, ao, d, noise, letters, look, keep=None):
    return by(base.painted, p, n, ids, names, ao, d, noise, letters, look, keep)


def burnt(p, n, ids, names, ao, d, noise, letters, look, keep=None):
    return by(base.burnt, p, n, ids, names, ao, d, noise, letters, look, keep)
