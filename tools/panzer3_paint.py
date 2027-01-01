"""What is painted where on the Panzer III Ausf. E (tools/build_panzer3.py): its three paints, and where it has its joints, bolts, crosses and numbers. The painting itself is panzer3j_paint.py's.

Places are in metres in the game's axes (x right, y up, z ahead), in the tank or about a wheel's axle. Colours are 0 to 255.
"""
from types import SimpleNamespace

import numpy as np

import panzer3_parts as plan
import panzer3_source as shape
import panzer3j_paint as later
from jeep_paint import Look
from surf import ss

# 1939 to 1941: dark grey all over, white numbers
EUROPE = Look(paint=(86, 90, 94), camo=(), under=(92, 62, 52), light=(126, 131, 134), dark=(48, 50, 53), dust=(116.0, 104, 84), dusty=0.70, zimmerit=0.0, white=0.0,
              number='221', ink=(204, 204, 196), edge=None, lens=(176, 178, 170))
# Libya: sand, sprayed over the grey, which comes through again
DESERT = Look(paint=(152, 126, 84), camo=(), under=(84, 86, 88), light=(188, 164, 120), dark=(96, 76, 48), dust=(162.0, 138, 98), dusty=0.95, zimmerit=0.0, white=0.0,
              number='614', ink=(142, 34, 28), edge=(200, 194, 176), lens=(168, 168, 156))
# Russia: whitewash over the grey, which rain, boots and hands take off again
WINTER = Look(**{**EUROPE.__dict__, 'white': 1.0, 'number': '433', 'ink': (138, 32, 28), 'edge': None, 'dust': (100.0, 90, 74), 'dusty': 0.6})
TURRET, WHEELS = later.TURRET, later.WHEELS


def bolt_places():
    """What is no shape any more on the far levels."""
    fz, dy = (lambda v: shape.front_z(v * 1e3) / 1e3), (lambda v: float(shape.deck_y(v * 1e3)) / 1e3)
    q = [(x / 1e3, y / 1e3, np.interp(y, (852, 1080), (2650, 2350)) / 1e3) for x, y in plan.NOSEBOLTS] + [(x / 1e3, y / 1e3, np.interp(y, (289, 852), (2435, 2650)) / 1e3) for x, y in plan.LOWBOLTS]
    q += [(x / 1e3, y / 1e3, shape.rear_z(y) / 1e3) for x, y in plan.REARBOLTS]
    q += [(s * 0.915, v, fz(v)) for s in (-1, 1) for v in (1.18, 1.27, 1.36, 1.45)]
    q += [(s * 0.90, dy(z), z) for s in (-1, 1) for z in np.arange(-2.12, -1.6, 0.17)]
    q += [(s * 0.94, 1.445, z) for s in (-1, 1) for z in np.arange(-0.45, 1.65, 0.24)]
    return np.array(q)


def joints(p, n, part, piece):
    """Welds and joints that are only painted: where each can be seen, and how far off it every point is."""
    x, y, z = p.T
    upper, tub = part == 'telo__upper', part == 'telo__tub'
    fz = (shape.FOOT[0] - (y * 1e3 - shape.FOOT[1]) * shape.tan(9)) / 1e3
    yield upper & (np.abs(n[:, 0]) > 0.8), np.minimum(np.abs(z - fz + 0.030), np.abs(z + 0.585))
    yield upper & (n[:, 1] > 0.6), np.minimum.reduce([np.abs(z - 1.18), np.abs(z + 0.585), np.abs(z + 1.60), np.where((z < -0.585) & (z > -1.60), np.abs(x), 9)])
    yield tub & (n[:, 1] > 0.6), np.abs(np.abs(x) - 0.898)
    yield tub & (np.abs(n[:, 0]) > 0.8), np.minimum(np.abs(z + 1.62), np.abs(y - 0.325) + 9 * (z > 2.3))
    yield tub & (n[:, 2] > 0.25), np.minimum(np.abs(np.abs(x) - 0.898), np.abs(y - 1.060))
    yield tub & (n[:, 2] < -0.6), np.abs(np.abs(x) - 0.900)
    yield (part == 'vez__walls') & (n[:, 1] > 0.6), np.minimum(np.abs(z - 0.302), np.abs(np.abs(x) - np.interp(z, (-0.42, 0.30, 1.09), (0.494, 0.690, 0.712))))
    yield (part == 'vez__drum') & (np.abs(n[:, 0]) < 0.3), np.abs(np.abs(x) - 0.640)
    yield np.isin(piece, ('case', 'caselid')) & (np.abs(n[:, 1]) < 0.5), np.abs(y - 1.277)


def crosses(p, n, part):
    """Where the crosses are: on what, and the place on it about the cross's middle, with half its height."""
    x, y, z = p.T
    yield (part == 'telo__upper') & (np.abs(n[:, 0]) > 0.8), z - np.where(x > 0, 0.560, 0.330), y - 1.330, 0.100
    yield (part == 'telo__overhang') & (n[:, 2] < -0.6), x + 0.560, y - 1.018, 0.052


def numbers(p, n, piece):
    """The same for the tank's number, with its height."""
    x, y, z = p.T
    yield (piece == 'walls') & (np.abs(x) > 0.5) & (np.abs(n[:, 0]) > 0.6) & (z > 0.30), (z - 0.600) * np.sign(x), y - 1.592, 0.160
    yield (piece == 'walls') & (n[:, 2] < -0.6), x, y - 1.600, 0.150


def openings(frame, y, z):
    """The sprocket's eight round holes and the gaps between the idler's spokes, which far off are only painted."""
    r, a = np.hypot(y, z), np.arctan2(z, y)
    turn = (a + np.pi / 8) % (np.pi / 4)                 # eight of each; a hole stands between two bolts
    hole = np.hypot(r * np.cos(turn - np.pi / 8) - 0.272, r * np.sin((a % (np.pi / 4)) - np.pi / 8))
    gap = ss(0.018, 0.030, r * np.abs(turn - np.pi / 8)) * ss(0.122, 0.132, r) * ss(0.292, 0.282, r)
    return np.where(frame == 'SPR', ss(0.056, 0.048, hole), np.where(frame == 'IDL', gap, 0.0))


TANK = SimpleNamespace(shape=shape, plan=plan, bolts=bolt_places, bolted=('telo__upper', 'telo__tub'), joints=joints, crosses=crosses, numbers=numbers, cans=(-1.83, 1.405), pipes=(0.60, 0.50),
                       rings=(('ROA', ((0.062, 8, 0.0085),)), ('IDL', ((0.320, 16, 0.0070), (0.082, 6, 0.0110)))), openings=openings)


def painted(*q, **keep):
    return later.painted(*q, tank=TANK, **keep)


def burnt(*q, **keep):
    return later.burnt(*q, tank=TANK, **keep)
