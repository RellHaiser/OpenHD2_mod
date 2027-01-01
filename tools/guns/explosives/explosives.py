"""explosives.py : the game's mines and charges, made again 2026-12-27. EXPL_VARIANT = smine | tmine | limpet | clam | dynamite | bag.
Sizes follow the stock models (the animations and the way they are laid depend on them), shapes the real things.
Photos looked at on Wikimedia Commons: "S-Mine 35", "Smine-diagram", "Duitse schotelmijn, type 42 2155 005072" (Tellermine 42). Limpet, Clam, dynamite and bag: the stock model's own textures.
Axes in millimetres: x right, y up, z forward."""
import math
import os
import sys
from pathlib import Path

import numpy as np

_HERE = Path(__file__).resolve().parent
_ROOT = _HERE.parents[1]
for _p in (str(_ROOT),):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import cast as CA
import config
from cast import Script, across, along, at, circ, round_poly, slab, tube, turn_x, turn_y, turn_z, vertical

VARIANT = os.environ.get("EXPL_VARIANT", "smine").lower()
WEIGHTED = True
UVANGLE = 66
UVMARGIN = 0.0016
UVPACK = "ADD"
WORLD_LODS = 4
FLAT = ()
FLATCOL = (12, 12, 13)
GAIN = {"smine": (0.67, 0.63), "tmine": (0.63, 0.6), "limpet": (0.74, 0.74), "clam": (1.0, 1.19), "dynamite": (0.78, 0.83), "bag": (0.72, 0.74)}[VARIANT]                  # first person, carried: brings the painted part to about 0.185 and 0.205


def _id(p, n):
    return np.array(p, float), np.array(n, float)


WLD = {"smine": "w_antiman", "tmine": "w_antitank", "limpet": "d_magmine", "clam": "w_charge", "dynamite": "w_dynamite", "bag": "d_explbag"}[VARIANT]
_F = {"fpv_weapon": None}
if VARIANT == "clam":
    _F.update({"hatapa01": ["pencil"], "tycinka_a01": ["tip"], "tycinka_b01": ["tube1"], "tycinka_b02": ["tube2"], "tycinka_b03": ["tube3"], "tycinka_b04": ["tube4"]})
if VARIANT == "dynamite":
    _F.update({"sekundovka": ["second"], "minutovka": ["minute"]})
FRAMES = {"fpv": (_id, _F), "world": (_id, {WLD: None})}


# --------------------------------------------------------------------------- shapes, first person

def smine(P):
    """S-Mine 35 with the three-pronged S.Mi.Z. 35: pot with a rolled rim, sunk lid, three plugs, fuze tube."""
    P.part("pot", turn_y([(-33.0, 25.0), (-32.2, 26.9), (-30.6, 28.3), (-28.4, 28.9), (31.2, 28.9), (31.8, 29.5), (33.0, 29.7), (34.0, 29.4), (34.4, 28.6)], 64), turn_y([(32.6, 27.9), (36.0, 27.9)], 64))
    P.part("lid", turn_y([(31.0, 27.7), (32.9, 27.7), (33.3, 27.0), (33.5, 16.0)], 64))
    for k in range(3):
        a = math.radians(90 + 120 * k)
        x, z = 14.6 * math.cos(a), 14.6 * math.sin(a)
        P.part("plug", turn_y([(32.0, 5.9), (35.8, 5.9), (36.5, 5.3)], 30, x, z), "box(1.3,14.0,2.4) | rot(0,0,%.1f)" % (35 + 50 * k) + at(x, 36.4, z))
    P.part("fuze", turn_y([(32.0, 8.0), (36.6, 8.0), (37.2, 7.4), (37.8, 6.0)], 6))
    P.part("fuze", turn_y([(36.0, 5.6), (45.0, 5.6), (45.4, 6.2), (50.0, 6.2), (50.4, 5.8), (54.0, 5.8), (54.4, 6.3), (65.4, 6.3), (66.2, 5.6)], 36))
    P.part("sensor", turn_y([(65.0, 3.7), (73.4, 3.7), (74.4, 3.2), (75.4, 1.8)], 28))
    P.part("brass", turn_x([(-9.0, 2.1), (-8.4, 2.6), (-5.0, 2.6), (-4.6, 1.6), (4.6, 1.6), (5.0, 2.6), (8.4, 2.6), (9.0, 2.1)], 20, 0.0, 69.0))
    for k in range(3):
        a = math.radians(30 + 120 * k)
        c, s = math.cos(a), math.sin(a)
        P.part("prong", tube([(r * c, y, r * s) for r, y in CA.smooth([(1.6, 73.0), (2.2, 77.0), (4.2, 82.6), (7.4, 89.0), (11.4, 97.4)], 3)], 0.85, 9))


HANDLE = 236.0                                                  # where the right hand holds it: degrees from +z towards +x


def tmine(P):
    """Tellermine 42: pressed pan with a rolled foot, sunk ring, loose pressure plate with six ribs, screw cap, steel handle."""
    side = CA.smooth([(4.0, 245.0), (30.0, 245.2), (46.0, 243.0), (58.0, 234.0), (66.0, 219.0), (72.0, 200.0), (79.0, 170.0), (84.0, 143.0)], 4)
    P.part("pan", turn_y([(0.0, 246.0), (0.8, 249.0), (2.4, 250.4), (4.2, 249.6), (5.0, 246.6)] + side[1:], 96), turn_y([(74.0, 134.0), (90.0, 137.0)], 96))
    P.part("pan", turn_y([(70.0, 140.0), (74.2, 140.0)], 72))
    P.part("ring", turn_y([(72.0, 133.4), (79.0, 133.4), (81.0, 132.2), (81.8, 129.8)], 96), turn_y([(70.0, 126.6), (84.0, 126.6)], 96))
    prof = CA.smooth([(74.0, 124.0), (86.0, 124.2), (91.0, 121.6), (94.4, 114.0), (96.6, 100.0), (98.6, 80.0), (100.4, 56.0), (101.2, 40.0)], 3)
    P.part("plate", turn_y(prof, 96))
    for k in range(6):                                          # pressed ribs, running outwards
        a = math.radians(60 * k + 15)
        P.part("plate", tube([(r * math.sin(a), y, r * math.cos(a)) for r, y in ((46.0, 98.4), (58.0, 98.4), (80.0, 96.8), (100.0, 94.6), (110.0, 91.0), (115.0, 86.0))], 5.6, 14))
    lobe = lambda r: [((r + 2.6 * math.cos(5 * 2 * math.pi * j / 70)) * math.sin(2 * math.pi * j / 70), (r + 2.6 * math.cos(5 * 2 * math.pi * j / 70)) * math.cos(2 * math.pi * j / 70)) for j in range(70)]
    P.part("cap", vertical([(99.0, lobe(41.0)), (100.0, lobe(42.4)), (115.0, lobe(43.0)), (116.4, lobe(42.2))]), vertical([(105.0, lobe(38.0)), (118.0, lobe(39.6))]))
    P.part("cap", turn_y([(104.0, 27.0), (111.6, 26.6), (113.0, 25.0), (113.6, 21.0)], 48))
    # handle towards -x -z, where the right hand is; two bent brackets, a round bar
    d = math.radians(HANDLE)
    ex, ez = math.sin(d), math.cos(d)                          # outwards
    tx, tz = ez, -ex                                           # along the wall
    W = lambda o, t, y: (o * ex + t * tx, y, o * ez + t * tz)
    bar = [(243.0, -74.0), (262.0, -72.0), (274.0, -68.0), (282.0, -58.0), (284.0, -46.0), (284.0, 46.0), (282.0, 58.0), (274.0, 68.0), (262.0, 72.0), (243.0, 74.0)]
    P.part("handle", tube([W(o, t, 34.0) for o, t in bar], 5.2, 16))
    for t in (-74.0, 74.0):
        ang = math.degrees(math.atan2(*reversed((245.0, t))))
        P.part("bracket", "box(6.0,46.0,27.0) | move(245.5,0,0) | rot(0,0,%.2f) | move(0,0,31.0)" % (-HANDLE + ang))
        P.part("bracket", tube([W(o, t, 34.0) for o in (238.0, 256.0)], 9.0, 18))
    for a in (20.0, 100.0):                                      # the two spring clips on the far side
        P.part("bracket", "box(9.0,34.0,20.0) | move(247.0,0,0) | rot(0,0,%.1f) | move(0,0,36.0)" % (-a))


def horseshoe(x, y0, y1):
    """Magnet with both poles on the plane z = 0."""
    out = [(x + 28.0 * math.cos(math.pi * j / 18), 1.5 + 27.0 * math.sin(math.pi * j / 18)) for j in range(19)]
    inn = [(x + 13.5 * math.cos(math.pi * j / 14), 1.5 + 13.0 * math.sin(math.pi * j / 14)) for j in range(14, -1, -1)]
    return slab(vertical, [(x + 28.0, -0.8)] + out[1:-1] + [(x - 28.0, -0.8), (x - 13.5, -0.8)] + inn[1:-1] + [(x + 13.5, -0.8)], y0, y1, 0.7)


def limpet(P):
    """Rigid limpet: pressed case with a lid, six horseshoe magnets on two rods, time igniter with its wing screw below."""
    case = round_poly([(-31.0, 0.0), (31.0, 0.0), (31.0, 36.0), (22.0, 46.4), (-22.0, 46.4), (-31.0, 36.0)], [3, 3, 7, 9, 9, 7], 5)
    rim = round_poly([(-33.4, -0.8), (33.4, -0.8), (33.4, 37.0), (23.0, 48.6), (-23.0, 48.6), (-33.4, 37.0)], [3, 3, 7, 9, 9, 7], 5)
    P.part("case", slab(vertical, case, -107.0, 98.0, 2.2))
    P.part("case", slab(vertical, rim, 96.0, 105.0, 1.6))
    P.part("case", slab(vertical, [(a * 1.012, b * 1.01 - .2) for a, b in rim], 30.0, 33.6, 1.2))                      # seam of the two halves
    P.part("plate", slab(along, round_poly([(-19.0, -36.0), (19.0, -36.0), (19.0, 18.0), (-19.0, 18.0)], 4.0, 4), 44.0, 49.4, 1.0))
    for sx in (-1, 1):
        for y in (-32.0, 14.0):
            P.part("bolt", turn_z([(48.0, 2.7), (50.4, 2.7), (51.0, 2.1)], 16, sx * 15.0, y))
    P.part("cap", turn_y([(103.0, 14.0), (106.4, 14.0), (107.2, 13.0), (107.8, 9.6), (116.0, 9.6), (117.4, 8.4), (118.0, 6.0)], 36, 0.0, 23.0), "box(3.0,30.0,3.0)" + at(0, 118.0, 23.0))
    for sx in (-1, 1):
        x = sx * 66.0
        P.part("rod", turn_y([(-99.0, 3.4), (-98.2, 4.2), (96.0, 4.2), (96.8, 3.4)], 20, x, 9.6))
        for y in (92.0, -94.0):
            P.part("arm", slab(vertical, round_poly([(sx * 26.0, 2.0), (sx * 26.0, 22.0), (sx * 72.0, 16.0), (sx * 76.0, 9.6), (sx * 72.0, 3.4)], [1, 1, 5, 4, 5], 4), y - 1.6, y + 1.6, 0.5))
            P.part("bolt", turn_y([(y + math.copysign(1.4, y), 6.2), (y + math.copysign(5.4, y), 6.2)], 6, x, 9.6))
        for y in (66.0, 2.0, -67.0):
            P.part("magnet", horseshoe(x, y - 11.5, y + 11.5))
            P.part("clamp", slab(vertical, circ(x, 9.6, 12.6, 30), y - 5.0, y + 5.0, 0.8))
    P.part("stem", turn_y([(-161.0, 8.6), (-160.0, 9.2), (-122.0, 9.2), (-121.4, 10.6), (-112.0, 10.6), (-111.2, 12.0), (-106.0, 12.0)], 32, 0.0, 16.0))
    knurl = lambda r: [((r if j % 2 else r - .7) * math.cos(math.pi * j / 32), 16.0 + (r if j % 2 else r - .7) * math.sin(math.pi * j / 32)) for j in range(64)]
    P.part("stem", vertical([(-175.4, knurl(9.6)), (-174.0, knurl(10.8)), (-163.0, knurl(10.8)), (-161.6, knurl(9.6))]))
    P.part("stem", turn_y([(-190.0, 4.0), (-174.0, 4.0)], 20, 0.0, 16.0))
    P.part("wing", slab(across, round_poly([(4.0, -192.0), (8.0, -207.0), (24.0, -207.0), (28.0, -192.0), (20.0, -187.0), (12.0, -187.0)], [4, 5, 5, 4, 2, 2], 4), -2.0, 2.0, 0.7), turn_x([(-6, 3.0), (6, 3.0)], 16, 16.0, -199.0))


def clam(P):
    """Clam: box with a long groove for the time pencil, spring clip, four magnets under it. The pencil, its copper end and the four coloured ones move."""
    o = round_poly([(-44.8, 25.6), (44.8, 25.6), (44.8, -15.0), (30.0, -25.0), (-30.0, -25.0), (-44.8, -15.0)], [4, 4, 9, 9, 9, 9], 5)
    slot = [(-8.6, 9.0), (8.6, 9.0), (8.6, -40.0), (-8.6, -40.0)]
    P.part("case", slab(vertical, o, -128.0, 84.0, 2.4), vertical([(-118.0, circ(0, 0, 7.4, 24)), (-20.0, circ(0, 0, 7.4, 24))]), vertical([(-24.0, slot), (90.0, slot)]))
    P.part("base", slab(vertical, round_poly([(-43.0, 24.0), (43.0, 24.0), (43.0, 28.2), (-43.0, 28.2)], 1.0, 2), -126.0, 82.0, 0.8))
    for sx in (-1, 1):                                               # magnets, flush with the base
        for y in (-108.0, 64.0):
            P.part("magnet", slab(along, round_poly([(sx * 31.0 - 9.0, y - 15.0), (sx * 31.0 + 9.0, y - 15.0), (sx * 31.0 + 9.0, y + 15.0), (sx * 31.0 - 9.0, y + 15.0)], 3.0, 3), 24.0, 30.4, 0.7))
    # raised seam and rib as on the stock texture, four screws
    P.part("case", slab(across, round_poly([(-26.4, -122.0), (-24.0, -122.0), (-24.0, -26.0), (-26.4, -26.0)], .8, 2), -1.6, 1.6, 0.4))
    for sx in (-1, 1):
        for y in (-116.0, -30.0):
            P.part("bolt", turn_z([(-27.0, 2.5), (-26.4, 3.1), (-24.0, 3.1)], 16, sx * 21.0, y), "box(2.0,8.0,0.8)" + at(sx * 21.0, y, -27.2))
    # spring clip over the groove: a cross plate with two rivets and a tongue bent into the groove
    P.part("clip", slab(along, round_poly([(-23.0, 64.0), (-8.0, 60.0), (-7.0, 40.0), (7.0, 40.0), (8.0, 60.0), (23.0, 64.0), (23.0, 76.0), (-23.0, 76.0)], [5, 2, 2, 2, 2, 5, 5, 5], 4), -27.8, -26.2, 0.35))
    P.part("clip", slab(across, round_poly([(-27.6, 41.0), (-27.6, 46.0), (-10.0, 44.0), (-7.4, 41.0), (-7.4, 34.0), (-9.0, 34.0), (-9.4, 40.0)], .8, 2), -5.0, 5.0, 0.3))
    for sx in (-1, 1):
        P.part("bolt", turn_z([(-30.0, 1.6), (-29.2, 2.7), (-27.4, 2.9)], 16, sx * 17.0, 70.0))
    # time pencils No.10: copper end that is crushed, tube of aluminium, coloured safety strip through its hole
    def body(name, y0, y1):
        P.part(name, turn_y([(y0, 4.0), (y0 + 1.0, 5.0), (y0 + 14.0, 5.0), (y0 + 14.6, 5.6), (y1 - .6, 5.6), (y1, 5.2)], 28), turn_x([(-9, 1.5), (9, 1.5)], 14, 0.0, y0 + 74.0))
        P.part(name, slab(across, round_poly([(-15.0, y0 + 72.4), (15.0, y0 + 72.4), (15.0, y0 + 75.6), (-15.0, y0 + 75.6)], .6, 2), -.7, .7, 0.2))
    cop = lambda name, y0, y1: P.part(name, turn_y([(y0, 5.0), (y1 - 2.0, 5.0), (y1 - .6, 4.4), (y1, 3.0)], 28))
    body("pencil", -114.0, 44.0)
    cop("pencil", 44.0, 96.0)
    for k in range(4):
        body("tube%d" % (k + 1), -114.0, 46.0)
    cop("tip", -28.0, 28.0)


STICKS = [(x, -9.0) for x in (-64.0, -32.0, 0.0, 32.0, 64.0)] + [(x, 18.7) for x in (-48.0, -16.0, 16.0, 48.0)] + [(x, 43.0 - 0.0) for x in ()]
DIAL = (0.0, -31.0, 90.0)                      # middle of the clock's face; the stock hands turn at y = -25 (second) and -37 (minute)


def dynamite(P):
    """Two layers of sticks in waxed paper under three straps of black tape, a pocket alarm clock on top, wires to three caps."""
    for i, (x, z) in enumerate(((x, -9.0) for x in (-64.0, -32.0, 0.0, 32.0, 64.0))):
        stick(P, x, z, i)
    for i, x in enumerate((-64.0, -32.0, 0.0, 32.0, 64.0)):
        stick(P, x, 24.0, i + 5)
    outer = round_poly([(-81.2, -26.0), (81.2, -26.0), (81.2, 41.0), (-81.2, 41.0)], 15.5, 7)
    inner = round_poly([(-79.0, -24.0), (79.0, -24.0), (79.0, 39.0), (-79.0, 39.0)], 13.5, 7)
    for y0, y1 in ((66.0, 98.0), (-37.0, -7.0), (-95.0, -65.0)):
        P.part("tape", slab(vertical, outer, y0, y1, 0.5), vertical([(y0 - 5, inner), (y1 + 5, inner)]))
    x, y, z = DIAL
    P.part("clock", turn_z([(38.0, 36.0), (39.4, 37.6), (84.0, 37.6), (85.4, 39.6), (91.0, 39.6), (93.6, 38.4), (94.6, 36.4)], 72, x, y), turn_z([(88.6, 34.0), (99.0, 35.6)], 72, x, y))
    P.part("face", turn_z([(87.0, 34.6), (88.8, 34.6)], 72, x, y))
    P.part("clock", turn_y([(y + 36.0, 4.2), (y + 44.0, 4.2)], 20, x, 62.0), )
    P.part("clock", slab(vertical, [(9.0 * math.cos(math.pi * j / 20) * (1 if j % 2 else .92), 62.0 + 9.0 * math.sin(math.pi * j / 20) * (1 if j % 2 else .92)) for j in range(40)], y + 43.0, y + 51.0, 0.8))
    P.part("face", turn_z([(88.0, 1.8), (92.6, 1.8), (93.0, 1.2)], 14, x, -25.0))
    P.part("face", turn_z([(88.0, 1.8), (91.0, 1.8), (91.4, 1.2)], 14, x, -37.0))
    for k, (x0, x1) in enumerate(((-8.0, -32.0), (0.0, 0.0), (8.0, 32.0))):
        P.part("wire%d" % (k + 1), tube(CA.smooth([(x0, -66.0, 70.0), (x0 * 1.4, -84.0, 72.0), ((x0 + x1) / 2 + 3 * k, -120.0, 74.0 - 5 * k), (x1 * .9, -160.0, 66.0), (x1, -181.0, 48.0), (x1, -182.0, 32.0), (x1, -168.0, 24.5), (x1, -150.0, 24.0)], 4), 2.1, 10))
        P.part("detcap", turn_y([(-158.0, 3.0), (-157.0, 3.6), (-144.0, 3.6)], 18, x1, 24.0))
    # the clock's hands, in the frame of the stock ones: flat, pointing up
    P.part("second", slab(vertical, [(-1.1, -8.0), (1.1, -8.0), (.9, 0.0), (.25, 28.0), (-.25, 28.0), (-.9, 0.0)], 0.1, 0.8, 0.0))
    P.part("second", turn_y([(0.0, 2.4), (1.0, 2.4)], 18))
    P.part("minute", slab(vertical, [(-1.2, -5.0), (1.2, -5.0), (1.6, 2.0), (.3, 13.0), (-.3, 13.0), (-1.6, 2.0)], 0.1, 0.8, 0.0))
    P.part("minute", turn_y([(0.0, 2.2), (1.0, 2.2)], 18))


def stick(P, x, z, i):
    """One stick: the paper is folded in at the ends, not two the same length."""
    d = ((i * 37) % 5 - 2) * 0.9
    fold = lambda r, w: [((r + w * math.cos(9 * 2 * math.pi * j / 54)) * math.cos(2 * math.pi * j / 54) + x, (r + w * math.cos(9 * 2 * math.pi * j / 54)) * math.sin(2 * math.pi * j / 54) + z) for j in range(54)]
    P.part("stick", vertical([(-148.0 + d, fold(8.0, 1.6)), (-147.0 + d, fold(12.4, .9)), (-145.0 + d, fold(15.0, .3)), (-142.0 + d, fold(15.9, 0)), (142.0 + d, fold(15.9, 0)), (145.0 + d, fold(15.0, .3)), (147.0 + d, fold(12.4, .9)), (148.0 + d, fold(8.0, 1.6))]))


# --------------------------------------------------------------------------- the bag: its skin is one function, everything lies on it

def _bump(x, y, seed):
    return (math.sin(x * .050 + y * .031 + seed) + math.sin(x * -.037 + y * .071 + 2.1 * seed) + .6 * math.sin(x * .113 - y * .052 + 3.7 * seed)) / 2.6


def bag_ring(y, n=72, off=0.0):
    """Section of the stuffed bag at height y: a soft rectangle, thick below, drawn together above."""
    t = (y + 120.0) / 280.0
    hw = float(np.interp(t, [0, .04, .12, .3, .5, .7, .86, .95, 1], [96, 122, 134, 139, 137, 128, 118, 110, 92]))
    back = float(np.interp(t, [0, .04, .12, .3, .5, .7, .86, .95, 1], [32, 50, 58, 61, 58, 50, 38, 28, 10]))
    front = float(np.interp(t, [0, .04, .12, .3, .5, .7, .86, .95, 1], [-92, -108, -115, -113, -98, -76, -52, -38, -18]))
    cz, hz = (back + front) / 2, (back - front) / 2
    e = 0.42
    o = []
    for j in range(n):
        a = 2 * math.pi * (j + .5) / n
        c, s = math.sin(a), math.cos(a)
        x, z = hw * math.copysign(abs(c) ** e, c), hz * math.copysign(abs(s) ** e, s)
        w = 2.2 * _bump(x + z, y, 1.3) + 2.4 * math.exp(-((t - .06) / .05) ** 2) * math.sin(11 * a)
        k = 1 + (w + off) / math.hypot(x, z)
        o.append((x * k, cz + z * k))
    return o


def front_z(x, y):
    """The bag's front at (x, y)."""
    r = bag_ring(y, 240)
    f = sorted((q for q in r if q[1] < 0 or y > 130), key=lambda q: (q[1] > np.interp(y, [-120, 160], [-30, -12]), abs(q[0] - x)))[:2]
    return min(q[1] for q in f)


def sheet(P, name, xs, ys, lift, thick, edge=None):
    """Cloth lying on the bag's front: across x, down y, lift above the skin."""
    R = []
    for x in xs:
        y_ = ys(x) if callable(ys) else ys
        Q = [(front_z(x, y) - (lift(x, y) if callable(lift) else lift), y) for y in y_]
        R.append((x, Q + [(z + thick, y) for z, y in Q[::-1]]))
    P.part(name, across(R))


def bag(P):
    """Canvas haversack: stuffed body, flap over the front, two straps with buckles, a pocket, carrying strap at the back."""
    ys = [-120.0, -118.0, -113.0, -104.0, -90.0, -74.0, -56.0, -38.0, -20.0, -2.0, 16.0, 34.0, 52.0, 70.0, 88.0, 106.0, 122.0, 136.0, 147.0, 155.0, 160.0]
    P.part("cloth", vertical([(y, bag_ring(y)) for y in ys]))
    fx = [-118.0, -116.0, -110.0, -98.0, -80.0, -60.0, -40.0, -20.0, 0.0, 20.0, 40.0, 60.0, 80.0, 98.0, 110.0, 116.0, 118.0]
    low = lambda x: 22.0 + 1.5 * math.sin(x * .06) + 26.0 * max(0.0, (abs(x) - 84.0) / 34.0) ** 2.2
    sheet(P, "flap", fx, lambda x: [low(x) + (156.0 - 46.0 * max(0.0, (abs(x) - 82.0) / 36.0) ** 1.6 - low(x)) * k / 14 for k in range(15)], lambda x, y: 4.2 + 1.2 * _bump(x, y, 4.0) + 2.0 * math.exp(-(y - low(x)) / 9.0), 5.0)
    sheet(P, "pocket", [-86.0, -84.0, -76.0, -50.0, -25.0, 0.0, 25.0, 50.0, 76.0, 84.0, 86.0], [-104.0, -101.0, -94.0, -76.0, -56.0, -36.0, -16.0, 2.0, 14.0], lambda x, y: 6.5 * min(1.0, (87.0 - abs(x)) / 9.0) * min(1.0, (y + 105.5) / 10.0) + 1.4, 7.0)
    for sx in (-1, 1):
        x = sx * 56.0
        sheet(P, "strap", [x - 11.0, x - 10.4, x, x + 10.4, x + 11.0], [-66.0, -58.0, -46.0, -30.0, -14.0, 2.0, 16.0, 24.0, 34.0, 46.0, 60.0], lambda q, y: 12.0 - 2.4 * max(0.0, (y - 24.0) / 36.0) + (1.6 if y > 20 else 0.0) + 3.2 * math.exp(-((y - 8.0) / 9.0) ** 2), 2.6)
        zb = front_z(x, 8.0) - 17.6
        o = round_poly([(x - 15.0, -4.0), (x + 15.0, -4.0), (x + 15.0, 20.0), (x - 15.0, 20.0)], 3.0, 3)
        i = [round_poly([(x - 11.6, y0), (x + 11.6, y0), (x + 11.6, y1), (x - 11.6, y1)], 1.0, 2) for y0, y1 in ((-0.6, 6.4), (9.6, 16.6))]
        P.part("buckle", slab(along, o, zb - 1.7, zb + 1.7, 0.6), *[along([(zb - 9, q), (zb + 9, q)]) for q in i])
    P.part("flap", across([(q, [(front_z(q, y) - 9.8, y) for y in (28.0, 38.0, 48.0)] + [(front_z(q, y) - 7.0, y) for y in (48.0, 38.0, 28.0)]) for q in (-24.0, 0.0, 24.0)]))
    for q in (-13.0, 13.0):
        P.part("eyelet", turn_z([(front_z(q, 38.0) - 11.4, 2.6), (front_z(q, 38.0) - 10.8, 4.0), (front_z(q, 38.0) - 8.0, 4.0)], 20, q, 38.0), turn_z([(-140, 1.7), (0, 1.7)], 14, q, 38.0))
    # carrying strap: two ends sewn on behind, a loop over the top
    path = CA.smooth([(-70.0, 96.0, 48.0), (-66.0, 126.0, 42.0), (-52.0, 158.0, 26.0), (-26.0, 170.0, 12.0), (0.0, 172.5, 8.0), (26.0, 170.0, 12.0), (52.0, 158.0, 26.0), (66.0, 126.0, 42.0), (70.0, 96.0, 48.0)], 4)
    P.part("strap", "tube([%s],r=5.2,segs=10)" % ",".join("(%.3f,%.3f,%.3f)" % (z, -x, y) for x, y, z in path))


SHAPES = dict(smine=smine, tmine=tmine, limpet=limpet, clam=clam, dynamite=dynamite, bag=bag)


def script():
    P = Script()
    SHAPES[VARIANT](P)
    return P.text()


# --------------------------------------------------------------------------- paint

def paint(p, n, ids, names, AO, edge, noise):
    import sculta as SC
    import surf as SF
    import surface_maps
    noise = SF.par(noise)
    show = surface_maps.Shown(globals().get("SHOWN"))                                                            # for the normal and the specular map (tools/hand_maps.py)
    AO = np.where(np.isin(ids, [names.index(s) for s in ("pencil", "tip", "tube1", "tube2", "tube3", "tube4", "second", "minute") if s in names]), 0.78, AO)      # baked on top of one another
    is_ = lambda *q: np.isin(ids, [names.index(s) for s in q if s in names])
    x, y, z = p.T
    P_ = SC.load(str(_HERE / "work" / ("expl_%s.glb" % VARIANT)))
    mk = lambda f: [type("P", (), {"v": v, "f": t})() for q, v, t in P_ if f(q)]
    c = np.zeros(p.shape) + 60.0
    ss, on = SF.ss, np.ones(len(p), bool)
    mix = lambda a, b, k: a * (1 - k[:, None]) + b * k[:, None]
    light = lambda k, s=26.0, r=.55: ((0.34 + 0.66 * AO[k])[:, None] * (0.94 + 0.16 * n[k, 1:2]), SF._studio_spec(n[k], np.full(int(k.sum()), r)) * s * AO[k])

    def base(k, col):
        c[k] = np.array(col, float)

    def rust(k, lo, hi, amount=.8, seed=40):
        """Paint gone in blotches with a ragged edge, brown underneath."""
        q = p[k]
        r = ss(lo, hi, 0.5 * noise(q, 42, seed) + 0.3 * noise(q, 150, seed + 1) + 0.2 * noise(q, 620, seed + 2)) * amount
        tone = np.array([78.0, 52.0, 36.0]) * (0.7 + 0.6 * noise(q, 330, seed + 3))[:, None] * (0.4 + 0.6 * AO[k])[:, None]
        c[k] = mix(c[k], tone, r)
        show.dull(k, 1 - .8 * r); show.deeper(k, .04 * r)

    def text(k, s, u, v, col, strength):
        """s stamped where 0 < u, v < 1, both arrays over k."""
        m = (u > 0) & (u < 1) & (v > 0) & (v < 1)
        if m.any():
            i = np.where(k)[0][m]
            t = SF.stamp(s, u[m], v[m], TEXTRATIO[0]) * strength * np.clip(0.35 + 1.1 * noise(p[i], 420, 77), 0, 1)
            c[i] = mix(c[i], np.array(col, float) * (0.4 + 0.6 * AO[i])[:, None], t)
    TEXTRATIO = [4.0]

    if VARIANT == "smine":
        d = SF.edges(str(_HERE), mk(lambda q: True), p, deg=24, reach=0.0014)
        base(is_("pot"), (88, 94, 78)); base(is_("lid"), (70, 74, 64)); base(is_("plug"), (112, 108, 98)); base(is_("fuze"), (92, 98, 92)); base(is_("sensor"), (74, 72, 66)); base(is_("prong"), (52, 54, 58)); base(is_("brass"), (150, 122, 70))
        k = is_("fuze") & (y > .0452) & (y < .0545); c[k] = (112, 92, 70)
        c0 = c; c = SF.metal(c0, p, n, AO, d, noise, on, sheen=1.1, nicks=.7, keep=show.kept); show.steel(on, c0, .44, AO)
        show.lacquer(is_("pot", "lid"), AO, light=.12, rough=.50); show.brass(is_("brass"), np.broadcast_to([150.0, 122, 70], (int(is_("brass").sum()), 3)), p, AO, noise)
        rust(is_("pot"), .56, .63, .85); rust(is_("lid"), .50, .60, .75, 44); rust(is_("plug", "fuze"), .60, .70, .5, 47)
        k = is_("pot"); a = np.arctan2(x[k], -z[k])
        TEXTRATIO[0] = 27.0 / 6.5; text(k, "S.Mi.35", (a * 28.9 + 13.5) / 27.0, (13.0 - y[k] * 1e3) / 6.5, (196, 192, 176), .7)
    elif VARIANT == "tmine":
        d = SF.edges(str(_HERE), mk(lambda q: True), p, deg=24, reach=0.004) / 2.6
        base(is_("pan"), (96, 98, 78)); base(is_("plate"), (92, 95, 78)); base(is_("ring"), (120, 122, 118)); base(is_("cap"), (74, 76, 70)); base(is_("handle", "bracket"), (84, 88, 76))
        r = np.hypot(x, z) * 1e3
        c0 = c; c = SF.metal(c0, p * .45, n, AO, d, noise, on, sheen=1.1, nicks=.5, keep=show.kept); show.steel(on, c0, .46, AO)
        show.lacquer(is_("pan", "plate", "cap", "handle", "bracket"), AO, light=.12, rough=.50)
        k = is_("pan") & (r > 138) & (r < 154 + 5 * (noise(p, 30, 5) - .5)) & (y > .07)                # pale sealing paint round the ring
        q = k * ss(.30, .42, noise(p, 120, 6)) * .72; c = mix(c, np.array([176.0, 172.0, 154.0]) * (.4 + .6 * AO)[:, None], q)
        show.dull(on, 1 - .5 * q); show.deeper(on, -.08 * q)
        rust(is_("pan"), .60, .66, .8, 50); rust(is_("plate", "cap"), .60, .67, .75, 54); rust(is_("handle", "bracket"), .52, .62, .7, 58)
        sc = SF.scratches(p * .3, n, on, 420, 61, .003, .02, .00012); c = mix(c, np.array([44.0, 42.0, 38.0]) * np.ones((len(p), 1)), .55 * sc)
        show.deeper(on, .05 * sc)
        k = is_("pan") & (n[:, 1] > .5) & (r > 150)
        TEXTRATIO[0] = 86.0 / 20.0; a = np.arctan2(x[k], z[k]) - math.radians(HANDLE - 180.0) + 0.0; a = (a + math.pi) % (2 * math.pi) - math.pi
        a2 = np.arctan2(x[k], z[k]) - math.radians(HANDLE); a2 = (a2 + math.pi) % (2 * math.pi) - math.pi
        text(k, "T.Mi.42", (-a2 * 190.0 + 43.0) / 86.0, (r[k] - 180.0) / 20.0 * 1.0, (36, 36, 34), .8)
    elif VARIANT == "limpet":
        d = SF.edges(str(_HERE), mk(lambda q: True), p, deg=24, reach=0.0016)
        base(is_("case"), (74, 74, 76)); base(is_("plate"), (92, 92, 90)); base(is_("magnet"), (88, 90, 94)); base(is_("rod", "arm", "clamp"), (62, 62, 64)); base(is_("bolt"), (104, 102, 98)); base(is_("stem", "cap"), (96, 86, 66)); base(is_("wing"), (128, 106, 64))
        c0 = c; c = SF.metal(c0, p * .7, n, AO, d, noise, on, sheen=1.2, nicks=.7, keep=show.kept); show.steel(on, c0, .42, AO)
        show.lacquer(is_("case"), AO, light=.14, rough=.42); show.brass(is_("wing"), np.broadcast_to([128.0, 106, 64], (int(is_("wing").sum()), 3)), p, AO, noise)
        k = is_("magnet") & (z < .0045); c[k] = mix(c[k], np.array([150.0, 152.0, 156.0]) * (.4 + .6 * AO[k])[:, None], np.full(int(k.sum()), .55))
        rust(is_("case"), .57, .66, .8, 63); rust(is_("magnet", "rod", "arm", "clamp"), .55, .66, .75, 67)
        k = is_("plate") & (z > .0485)
        for s, y0, w in (("LIMPET", .006, 30.0), ("MK I", -.006, 18.0), ("1943", -.018, 18.0)):
            TEXTRATIO[0] = w / 7.0; text(k, s, (-x[k] * -1e3 * -1 + w / 2) / w if False else (w / 2 - x[k] * 1e3) / w, (y0 + .0035 - y[k]) / .007, (30, 30, 30), .85)
    elif VARIANT == "clam":
        d = SF.edges(str(_HERE), mk(lambda q: True), p, deg=24, reach=0.0016)
        tub, cop = is_("pencil", "tube1", "tube2", "tube3", "tube4"), np.zeros(len(p), bool)
        base(is_("case"), (44, 50, 47)); base(is_("base"), (52, 54, 52)); base(is_("magnet"), (96, 98, 102)); base(is_("clip"), (116, 112, 104)); base(is_("bolt"), (112, 110, 104))
        base(tub, (150, 152, 154)); cop = (is_("pencil") & (y > .0436)) | is_("tip"); base(cop, (150, 88, 56))
        strip = tub & (np.abs(x) > .0056); lo = tub & ~cop
        cols = {"pencil": (150, 34, 28), "tube1": (150, 34, 28), "tube2": (190, 186, 172), "tube3": (48, 96, 54), "tube4": (186, 152, 40)}
        band = np.zeros(len(p), bool)
        for q, w in cols.items():                                                     # the colour tells the delay
            k = is_(q) & (strip | ((y > -.0300) & (y < -.0215) & lo)); c[k] = w; band |= k
        c0 = c; c = SF.metal(c0, p, n, AO, d, noise, on, sheen=1.2, nicks=.8, keep=show.kept); show.steel(on, c0, .42, AO)
        show.dull(band, .5); show.brass(cop, np.broadcast_to([150.0, 88, 56], (int(cop.sum()), 3)), p, AO, noise)
        k = is_("case", "base"); q = noise(p[k], 900, 81); c[k] *= (.86 + .28 * q)[:, None]; show.lacquer(k, AO, light=.13, rough=.52); show.deeper(k, .05 * (1 - q)); rust(k, .63, .72, .55, 82); rust(is_("clip", "magnet"), .56, .68, .5, 86)
        k = is_("case") & (n[:, 2] < -.8)
        for s, y0, w in (("CLAM", -.050, 34.0), ("MK III", -.066, 34.0)):
            for sx in (-1, 1):
                if (sx < 0) == (s == "CLAM"):
                    TEXTRATIO[0] = w / 9.0; text(k, s, (x[k] * 1e3 - sx * 21.0 + 13.0) / 26.0, (-.066 + .0045 - y[k]) / .009, (178, 172, 150), .7)
    elif VARIANT == "dynamite":
        d = SF.edges(str(_HERE), mk(lambda q: q != "stick"), p, deg=24, reach=0.0014)
        k = is_("stick"); q = p[k]; bend = q + .012 * (np.stack([noise(q, 40, 90 + j) for j in range(3)], -1) - .5)
        tone = .5 * noise(bend, 16, 93) + .3 * noise(bend, 60, 94) + .2 * noise(q * (1, .2, 1), 380, 95)
        w = np.array([172.0, 138.0, 88.0]) * (.72 + .56 * tone)[:, None]                                            # waxed paper
        grease = ss(.50, .86, .7 * noise(bend, 26, 96) + .3 * noise(q, 90, 97)); w = mix(w, w * np.array([.66, .58, .48]), .8 * grease)
        crease = SF.scratches(q, n[k], np.ones(len(q), bool), 700, 98, .003, .022, .00016, .4); w = mix(w, w * .55, .6 * crease); w = mix(w, np.array([206.0, 178.0, 130.0]) * np.ones((len(q), 1)), .35 * SF.scratches(q, n[k], np.ones(len(q), bool), 500, 99, .003, .018, .00014, .6))
        c[k] = w; show.tell(k, (.08 + .06 * grease) * AO[k] ** .8, .54 - .14 * grease, .06 * crease)
        zc = np.where(z > .0075, .024, -.009); xc = np.round(x / .032) * .032                                       # print down every stick, on the side that is seen
        for s0, side in ((1, z > .0075), (-1, z <= .0075)):
            k2 = k & side; a = np.arctan2((x[k2] - xc[k2]) * s0, (z[k2] - zc[k2]) * s0) * 15.9
            for s, y0, w_, h in (("HIGH EXPLOSIVE", .0625, 63.0, 5.4), ("DYNAMITE", .0610, 60.0, 9.6), ("8 OZ.", .1300, 20.0, 6.0)):
                TEXTRATIO[0] = w_ / h; off = 6.6 if h < 6 else (0.0 if h < 8 else -3.0)
                text(k2, s, (y0 * 1e3 - y[k2] * 1e3 + 0) / w_ + .0, (h / 2 - (a - off) * -1) / h if False else (a - off + h / 2) / h, (120, 34, 26) if h > 8 else (52, 42, 34), .85)
        A, B = light(k, 20.0); c[k] = c[k] * A + B[:, None] * np.array([1.05, .95, .75])
        k = is_("tape"); q = p[k]; weave = .84 + .16 * np.sin(q[:, 1] * 9000) * np.sin((q[:, 0] + q[:, 2]) * 7000)
        c[k] = np.array([40.0, 40.0, 42.0]) * (weave * (.75 + .5 * noise(q, 70, 100)))[:, None]; e = ss(.9, .1, d[k] * 1e3) * ss(.4, .65, noise(q, 260, 101)); c[k] = mix(c[k], np.array([112.0, 108.0, 100.0]) * np.ones((len(q), 1)), .55 * e); show.tell(k, .05 * AO[k] ** .8, .78, .12 * (1 - weave))
        A, B = light(k, 12.0); c[k] = c[k] * A + B[:, None]
        base(is_("clock", "detcap", "minute", "second"), (134, 134, 132)); k = is_("minute", "second"); c[k] = (30, 30, 32); m = is_("clock", "detcap")
        blank = c.copy(); c2 = SF.metal(blank, p, n, AO, d, noise, m, sheen=1.5, keep=show.kept); c[m] = c2[m]; show.steel(m, blank, .36, AO)
        k = is_("minute", "second"); c[k] = np.where((n[k, 1:2] > .5) | True, 26.0, 26.0); show.tell(k, .20, .40)
        k = is_("face"); c[k] = _dial(x[k], y[k]) * (.55 + .45 * AO[k])[:, None] * (.93 + .12 * noise(p[k], 90, 102))[:, None]; show.tell(k, .10 * AO[k] ** .8, .40)
        for q, w in (("wire1", (128, 36, 30)), ("wire2", (44, 44, 46)), ("wire3", (150, 124, 70))):
            k = is_(q); c[k] = np.array(w, float) * (.82 + .2 * np.sin((y[k] + z[k]) * 5200) + .16 * noise(p[k], 300, 103))[:, None]; show.tell(k, .12 * AO[k] ** .8, .44); A, B = light(k, 14.0); c[k] = c[k] * A + B[:, None]
    else:
        cloth = is_("cloth", "flap", "pocket"); web = is_("strap"); met = is_("buckle", "eyelet")
        d = SF.edges(str(_HERE), mk(lambda q: q not in ("buckle", "eyelet")), p, deg=30, reach=0.0050)
        dm = SF.edges(str(_HERE), mk(lambda q: q in ("buckle", "eyelet")), p, deg=24, reach=0.0014)
        k = cloth | web; q = p[k]
        bend = q + .05 * (np.stack([noise(q, 9, 110 + j) for j in range(3)], -1) - .5) + .012 * (np.stack([noise(q, 34, 113 + j) for j in range(3)], -1) - .5)
        # folds: long soft ridges in three directions, lit from one side, each only in some places
        fold = np.zeros(len(q)); line = np.zeros(len(q))
        for j, (ang, f0, amp) in enumerate(((52, 38, 1.0), (-47, 44, 1.0), (8, 30, .8), (74, 95, .55), (-24, 110, .5))):
            a_ = math.radians(ang); t = np.stack([bend[:, 0] * math.cos(a_) + bend[:, 1] * math.sin(a_), (-bend[:, 0] * math.sin(a_) + bend[:, 1] * math.cos(a_)) * .16, bend[:, 2] * .8], -1)
            h0, h1 = noise(t, f0, 130 + j), noise(t + np.array([.10 / f0, 0, 0]), f0, 130 + j); m_ = ss(.44, .66, noise(q, 13 + 3 * j, 140 + j)) * amp
            fold += np.clip((h0 - h1) * 5.5, -1, 1) * m_; line += ss(.22, .06, h0) * m_
        fold = np.clip(fold, -1.3, 1.3); line = np.clip(line, 0, 1)
        u, v = q[:, 0] + .35 * q[:, 2], q[:, 1] + .2 * q[:, 2]
        weave = 1 + .085 * np.sin(u * 2 * math.pi / .00135) * np.sign(np.sin(v * 2 * math.pi / .0027)) + .06 * np.sin(v * 2 * math.pi / .00135)
        tone = .5 * noise(bend, 8, 121) + .3 * noise(bend, 27, 122) + .2 * noise(q, 90, 123)
        w = np.where(web[k][:, None], np.array([112.0, 104.0, 70.0]), np.array([128.0, 118.0, 84.0])) * (.66 + .64 * tone)[:, None] * weave[:, None]
        w = w * (1 + .30 * fold - .30 * line)[:, None]
        dirt = ss(.56, .74, .6 * noise(bend, 12, 124) + .4 * noise(q, 70, 125)) * .5 + .5 * ss(-.075, -.118, q[:, 1]) + .45 * ss(.75, .35, AO[k])
        w = mix(w, np.array([58.0, 48.0, 34.0]) * (.8 + .4 * noise(q, 240, 126))[:, None], np.clip(dirt * .75, 0, .8))
        e = d[k] * 1e3; rub = ss(2.2, .2, e) * ss(.32, .62, .6 * noise(q, 80, 127) + .4 * noise(q, 420, 128)); w = mix(w, np.array([176.0, 164.0, 126.0]) * np.ones((len(q), 1)), .55 * rub)
        # seam: a row of stitches 3 mm inside the edges of flap, pocket and straps
        run = (q[:, 0] + q[:, 1]) * 1e3 / 3.2; st = (np.abs(e - 3.3) < .45) & (run % 1 < .68) & ~is_("cloth")[k]; w[st] = w[st] * .35 + np.array([172.0, 162.0, 128.0]) * .65; hole = (np.abs(e - 3.3) < 1.0) & ~st & ~is_("cloth")[k]; w[hole] *= .80
        c[k] = w; show.tell(k, .035 * (1 - .5 * np.clip(dirt, 0, 1)) * AO[k] ** .8, .88, .35 * line + .06 * (1.15 - weave) + .08 * hole - .10 * st)
        A, B = light(k, 8.0, .9); c[k] = c[k] * A + B[:, None]
        k = is_("flap") & (n[:, 2] < -.3)
        for s, y0, w_, h in (("EXPLOSIVES", .112, 116.0, 17.0), ("1943", .087, 38.0, 12.0)):
            TEXTRATIO[0] = w_ / h; text(k, s, (x[k] * 1e3 + w_ / 2) / w_, (y0 * 1e3 + h / 2 - y[k] * 1e3) / h, (30, 28, 24), .78)
        base(met, (116, 96, 56)); blank = c.copy(); c2 = SF.metal(blank, p, n, AO, dm, noise, met, sheen=1.2, keep=show.kept); c[met] = c2[met]; show.steel(met, blank, .42, AO)
    return np.clip(c, 0, 255)


def _dial(x, y):
    """The clock's face, drawn once and looked up."""
    from PIL import Image, ImageDraw, ImageFont
    import surf as SF
    S, R = 1600, 34.6
    im = Image.new("RGB", (S, S), (222, 214, 192)); D = ImageDraw.Draw(im); C = S / 2; m = S / 2 / R
    f = SF._find_bold_font(); F = lambda h: ImageFont.truetype(f, int(h * m)) if f else ImageFont.load_default()
    D.ellipse([C - 34 * m, C - 34 * m, C + 34 * m, C + 34 * m], outline=(30, 30, 30), width=int(.5 * m))
    for k in range(60):
        a = k * math.pi / 30; r0 = 30.2 if k % 5 else 28.6
        D.line([C + r0 * m * math.sin(a), C - r0 * m * math.cos(a), C + 32.6 * m * math.sin(a), C - 32.6 * m * math.cos(a)], fill=(28, 28, 28), width=int((.35 if k % 5 else .95) * m))
    for k in range(1, 13):
        a = k * math.pi / 6; D.text((C + 24.4 * m * math.sin(a), C - 24.4 * m * math.cos(a)), str(k), fill=(24, 24, 26), font=F(6.2), anchor="mm")
    cy = C + 6.0 * m                                                                                       # the small circle under the minute hand (y = -37)
    D.ellipse([C - 14 * m, cy - 14 * m, C + 14 * m, cy + 14 * m], outline=(150, 40, 32), width=int(.35 * m))
    for k in range(12):
        a = k * math.pi / 6; D.line([C + 12 * m * math.sin(a), cy - 12 * m * math.cos(a), C + 13.8 * m * math.sin(a), cy - 13.8 * m * math.cos(a)], fill=(150, 40, 32), width=int(.5 * m))
    t = np.asarray(im, float)
    i = np.clip((x * 1e3 - DIAL[0]) * m * 1 + C, 0, S - 1).astype(int); j = np.clip(C - (y * 1e3 - DIAL[1]) * m, 0, S - 1).astype(int)
    return t[j, S - 1 - i] if DIAL_FLIP else t[j, i]


DIAL_FLIP = True                                                 # seen from +z the left is +x


# --------------------------------------------------------------------------- carried and laid models, four levels

def script_world(k):
    P = Script()
    n = (28, 18, 12, 8)[k]
    if VARIANT == "smine":
        P.part("pot", turn_y([(-33.0, 25.6), (-29.4, 28.9), (31.4, 28.9), (33.0, 29.6), (34.2, 28.4)] if k < 2 else [(-33.0, 28.0), (34.0, 28.8)], n))
        if k < 2:
            for j in range(3):
                a = math.radians(90 + 120 * j)
                P.part("plug", turn_y([(33.0, 5.9), (36.4, 5.5)], (10, 6)[k], 14.6 * math.cos(a), 14.6 * math.sin(a)))
        P.part("fuze", turn_y([(32.0, 8.0), (37.0, 7.6), (38.0, 6.0), (66.0, 6.0)] if k < 2 else [(32.0, 6.2), (75.0, 5.0)], (14, 9, 6, 5)[k]))
        if k < 3:
            P.part("sensor", turn_y([(64.0, 3.8), (75.0, 3.0)], (10, 6, 5)[k]))
            for j in range(3):
                a = math.radians(30 + 120 * j)
                P.part("prong", tube([(r * math.cos(a), y, r * math.sin(a)) for r, y in ((1.6, 73.0), (4.2, 82.6), (11.4, 97.4))][:: 1 if k == 0 else 2], 1.0, (5, 4, 3)[k]))
    elif VARIANT == "tmine":
        P.part("pan", turn_y([(0.0, 247.0), (2.4, 250.0), (5.0, 245.5), (34.0, 245.0), (52.0, 240.0), (64.0, 224.0), (74.0, 194.0), (84.0, 142.0)] if k == 0 else [(0.0, 248.0), (44.0, 243.0), (66.0, 218.0), (84.0, 140.0)] if k < 3 else [(0.0, 246.0), (50.0, 240.0), (84.0, 140.0)], (40, 26, 16, 11)[k]))
        P.part("plate", turn_y([(82.0, 124.0), (91.0, 121.0), (97.0, 98.0), (101.0, 44.0)] if k < 2 else [(82.0, 124.0), (99.0, 90.0)], (32, 20, 12, 8)[k]))
        if k < 3:
            P.part("cap", turn_y([(99.0, 42.0), (115.6, 42.4)], (20, 12, 7)[k]))
        if k < 2:
            ex, ez = math.sin(math.radians(HANDLE)), math.cos(math.radians(HANDLE))
            W = lambda o, t, y: (o * ex + t * ez, y, o * ez - t * ex)
            P.part("handle", tube([W(o, t, 34.0) for o, t in ((240.0, -74.0), (276.0, -66.0), (284.0, -46.0), (284.0, 46.0), (276.0, 66.0), (240.0, 74.0))], 5.6, (8, 5)[k]))
            for t in (-74.0, 74.0):
                P.part("bracket", tube([W(o, t, 34.0) for o in (236.0, 254.0)], 12.0, (8, 5)[k]))
    elif VARIANT == "limpet":
        case = [(-31.0, 0.0), (31.0, 0.0), (31.0, 37.0), (22.0, 46.4), (-22.0, 46.4), (-31.0, 37.0)]
        P.part("case", slab(vertical, case, -107.0, 105.0, (1.6, 0, 0, 0)[k]))
        if k < 2:
            P.part("case", vertical([(96.0, [(a * 1.07, b * 1.04 - .8) for a, b in case]), (104.0, [(a * 1.07, b * 1.04 - .8) for a, b in case])]))
            P.part("plate", along([(44.0, [(-19.0, -36.0), (19.0, -36.0), (19.0, 18.0), (-19.0, 18.0)]), (49.0, [(-18.0, -35.0), (18.0, -35.0), (18.0, 17.0), (-18.0, 17.0)])]))
            P.part("cap", turn_y([(104.0, 13.0), (107.0, 13.0), (108.0, 9.6), (118.0, 8.6)], (14, 8)[k], 0.0, 23.0))
        for sx in (-1, 1):
            x = sx * 66.0
            if k < 3:
                P.part("rod", turn_y([(-99.0, 4.2), (97.0, 4.2)], (8, 5, 4)[k], x, 9.6))
            if k < 2:
                for y in (92.0, -94.0):
                    P.part("arm", vertical([(y - 1.6, [(sx * 26.0, 2.0), (sx * 26.0, 22.0), (sx * 74.0, 15.0), (sx * 74.0, 4.0)]), (y + 1.6, [(sx * 26.0, 2.0), (sx * 26.0, 22.0), (sx * 74.0, 15.0), (sx * 74.0, 4.0)])]))
            m = (8, 5, 3, 2)[k]
            for y in (66.0, 2.0, -67.0):
                P.part("magnet", vertical([(h, [(x + 28.0 * math.cos(math.pi * j / m), -0.8 + 29.0 * math.sin(math.pi * j / m)) for j in range(m + 1)]) for h in (y - 11.5, y + 11.5)]))
        P.part("stem", turn_y([(-190.0, 4.0), (-176.0, 5.0), (-174.0, 10.6), (-162.0, 10.6), (-160.0, 9.2), (-106.0, 9.8)] if k < 2 else [(-176.0, 8.0), (-106.0, 9.8)], (14, 8, 5, 4)[k], 0.0, 16.0))
        if k < 2:
            P.part("wing", across([(x, [(5.0, -206.0), (27.0, -206.0), (24.0, -188.0), (8.0, -188.0)]) for x in (-2.0, 2.0)]))
    elif VARIANT == "clam":
        o = [(-44.8, 25.6), (44.8, 25.6), (44.8, -17.0), (32.0, -25.0), (-32.0, -25.0), (-44.8, -17.0)]
        P.part("case", slab(vertical, o, -128.0, 84.0, (2.0, 1.5, 0, 0)[k]), *([vertical([(h, [(-8.6, 9.0), (8.6, 9.0), (8.6, -40.0), (-8.6, -40.0)]) for h in (-24.0, 90.0)])] if k < 2 else []))
        if k < 3:
            P.part("base", vertical([(h, [(-43.0, 24.0), (43.0, 24.0), (43.0, 28.2), (-43.0, 28.2)]) for h in (-126.0, 82.0)]))
        if k < 2:
            P.part("clip", along([(z, [(-23.0, 64.0), (-8.0, 60.0), (-7.0, 40.0), (7.0, 40.0), (8.0, 60.0), (23.0, 64.0), (23.0, 76.0), (-23.0, 76.0)]) for z in (-27.8, -25.0)]))
            for sx in (-1, 1):
                for y in (-108.0, 64.0):
                    P.part("magnet", along([(z, [(sx * 31.0 - 9.0, y - 15.0), (sx * 31.0 + 9.0, y - 15.0), (sx * 31.0 + 9.0, y + 15.0), (sx * 31.0 - 9.0, y + 15.0)]) for z in (26.0, 30.2)]))
        if k < 3:
            P.part("pencil", turn_y([(-24.0, 5.4), (92.0, 5.0), (96.0, 3.0)], (12, 8, 5)[k]))
    elif VARIANT == "dynamite":
        if k < 3:
            m = (12, 8, 6)[k]
            for z in (-9.0, 24.0):
                for x in (-64.0, -32.0, 0.0, 32.0, 64.0):
                    P.part("stick", turn_y([(-148.0, 13.0), (-144.0, 15.9), (144.0, 15.9), (148.0, 13.0)] if k == 0 else [(-147.0, 15.9), (147.0, 15.9)], m, x, z))
        else:
            P.part("stick", vertical([(y, [(-79.0, -24.0), (79.0, -24.0), (79.0, 39.0), (-79.0, 39.0)]) for y in (-147.0, 147.0)]))
        if k < 3:
            o = round_poly([(-81.2, -26.0), (81.2, -26.0), (81.2, 41.0), (-81.2, 41.0)], 15.0, (3, 2, 1)[k])
            for y0, y1 in ((66.0, 98.0), (-37.0, -7.0), (-95.0, -65.0)):
                P.part("tape", vertical([(y0, o), (y1, o)]))
        x, y, z = DIAL
        P.part("clock", turn_z([(38.0, 37.0), (90.0, 38.4), (94.0, 37.0)] if k < 2 else [(38.0, 37.0), (93.0, 37.6)], (24, 16, 9, 6)[k], x, y))
        P.part("face", turn_z([(90.0, 33.0), (94.6, 33.0)] if k < 3 else [(90.0, 28.0), (93.6, 28.0)], (24, 16, 9, 6)[k], x, y))
        if k < 2:
            for j, (x0, x1) in enumerate(((-8.0, -32.0), (0.0, 0.0), (8.0, 32.0))):
                P.part("wire%d" % (j + 1), tube([(x0, -66.0, 70.0), ((x0 + x1) / 2, -124.0, 72.0), (x1, -176.0, 54.0), (x1, -180.0, 32.0), (x1, -146.0, 24.0)], 2.2, (5, 4)[k]))
    else:
        ys = ([-120.0, -113.0, -96.0, -60.0, -20.0, 20.0, 60.0, 100.0, 132.0, 150.0, 160.0], [-120.0, -108.0, -50.0, 10.0, 70.0, 126.0, 160.0], [-120.0, -96.0, 0.0, 90.0, 160.0], [-120.0, -80.0, 60.0, 160.0])[k]
        P.part("cloth", vertical([(y, bag_ring(y, (28, 18, 12, 8)[k])) for y in ys]))
        if k < 3:
            fx = ([-118.0, -100.0, -60.0, 0.0, 60.0, 100.0, 118.0], [-116.0, -60.0, 0.0, 60.0, 116.0], [-114.0, 0.0, 114.0])[k]
            sheet(P, "flap", fx, lambda x: [q + (30.0 if abs(x) > 112 else 0.0) * (q < 40) for q in (22.0, 60.0, 104.0, 152.0 - (40.0 if abs(x) > 104 else 0.0))], 5.0 + 2 * k, 6.0 + 2 * k)
        if k < 2:
            sheet(P, "pocket", [-85.0, -74.0, 0.0, 74.0, 85.0], [-102.0, -92.0, -40.0, 14.0], lambda x, y: 6.5 if abs(x) < 80 and y > -100 else 1.5, 8.0)
            for sx in (-1, 1):
                sheet(P, "strap", [sx * 56.0 - 11.0, sx * 56.0 + 11.0], [-66.0, -30.0, 4.0, 24.0, 60.0], 12.5, 4.0)
                z = front_z(sx * 56.0, 8.0) - 17.0
                P.part("buckle", along([(q, [(sx * 56.0 - 15.0, -4.0), (sx * 56.0 + 15.0, -4.0), (sx * 56.0 + 15.0, 20.0), (sx * 56.0 - 15.0, 20.0)]) for q in (z, z + 4.0)]))
    return P.text()


def build(level):
    import sculta as SC
    return [Part(n, v, f) for n, v, f in SC.load(str(_HERE / "work" / ("expl_%s%s.glb" % (VARIANT, "" if level < 0 else "_lod%d" % level))))]
