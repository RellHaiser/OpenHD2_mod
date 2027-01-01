"""launchers.py : the game's three anti-tank weapons, made again 2026-12-27. LAUNCH_VARIANT = bazooka | pschreck | pfaust.
Traced from photos on Wikimedia Commons: "Rocket Launcher, M9A1 AM.003558 (1)" (the game's bazooka has the M9's cone, coupling, wire rest and black grip),
"1668 / 1670 - Salzburg - Festung Hohensalzburg - Panzerschreck und Panzerfaust", "Bild 101I-671-7483-29" (shield), "Athens War Museum ... Panzerfaust 30 and 60", "Bazooka rocket".
Every launcher lies in the coordinates of its stock first-person model (x right, y up, z forward, mm), so the game's hands, sights and reload fit.
Panzerfaust again 2026-12-29: panzerfaust, 02340 (left side) and 02341 to 02345, sizes 149 / 50 / 800 mm, proportions checked on diagram.png.
Aiming cameras: bazooka (-62, -8, 816), Panzerschreck (18.8, 165.2, -122), Panzerfaust (0, 112.5, 153.5), all looking along +z."""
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

VARIANT = os.environ.get("LAUNCH_VARIANT", "bazooka").lower()
WEIGHTED = True
UVANGLE = 66
UVMARGIN = 0.0014
UVPACK = "ADD"
WORLD_LODS = 4
FLAT = ()
FLATCOL = (12, 12, 13)
GAIN = {"bazooka": (1.01, 0.94), "pschreck": (0.65, 0.66), "pfaust": (0.80, 0.78)}[VARIANT]            # first person, carried: brings the painted part into the guide's range
TEXEL = {"bazooka": {"sight": 2.2, "grip": 1.25, "rk": .8, "bore": .35}, "pschreck": {"sight": 2.2, "shield": 1.15, "rk": .8, "bore": .35, "guard": .8}, "pfaust": {"leaf": 2.2, "lever": 1.4, "head": 1.15, "bore": .4, "tail": .4}}[VARIANT]


def _id(p, n):
    return np.array(p, float), np.array(n, float)


ROCKET = ["rk", "rkfin", "rkcap"]
WLD, MAG = {"bazooka": ("w_bazooka", "mag2"), "pschreck": ("w_panschr", "mag2"), "pfaust": ("w_panzer", "mag1")}[VARIANT]
if VARIANT == "pfaust":
    FRAMES = {"fpv": (_id, {"fpv_weapon": None, "ammo": ["head", "tail"], "cock": ["lever"], "safety": ["leaf"]}), "world": (_id, {WLD: None, MAG: ["head"]})}
else:
    FRAMES = {"fpv": (_id, {"fpv_weapon": None, "ammo": ROCKET, "cock": ["trigger"]}), "world": (_id, {WLD: None, MAG: ROCKET})}

BX, BY = -0.8, -3.6                           # bazooka: axis of the tube
SX, SY = 68.3, 118.6                          # Panzerschreck
PY = -2.2                                     # Panzerfaust (x = 0)
AMMO = {"bazooka": (-0.8, -3.2, 197.2), "pschreck": (66.5, 121.0, -378.8), "pfaust": (0.0, -2.4, 489.8)}[VARIANT]       # where the rocket lies at rest


def pipe(P, name, z0, z1, r, ri, x, y, n=64, step=75.0):
    """Tube in short lengths: a triangle that starts behind the aiming eye is not drawn, so none may be long."""
    m = max(1, int(round((z1 - z0) / step)))
    zs = [z0 + (z1 - z0) * k / m for k in range(m + 1)]
    P.part(name, turn_z([(z, r) for z in zs], n, x, y), turn_z([(z0 - 5, ri), (z1 + 5, ri)], n // 2, x, y))


def band(P, name, z0, z1, r, ri, x, y, n=64, b=0.8):
    P.part(name, turn_z([(z0, r - b), (z0 + b, r), (z1 - b, r), (z1, r - b)], n, x, y), turn_z([(z0 - 3, ri), (z1 + 3, ri)], n // 2, x, y))


def lug(P, name, x, y, z0, z1, a, r, w=6.0, h=9.0):
    """Clamp ears with a bolt on a band, at the angle a (0 = +x, 90 = up)."""
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    cx, cy = x + (r + h / 2 - 2) * c, y + (r + h / 2 - 2) * s
    for q in (-1, 1):
        ox, oy = -s * q * 3.6, c * q * 3.6
        P.part(name, slab(along, round_poly([(cx + ox + u * c * h / 2 - v * s * 1.5, cy + oy + u * s * h / 2 + v * c * 1.5) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))], .8, 2), z0, z1, .5))
    P.part("bolt", tube([(cx - s * t, cy + c * t, (z0 + z1) / 2) for t in (-8.5, 8.5)], 2.4, 10))


# --------------------------------------------------------------------------- M9 bazooka

def bazooka(P):
    x, y = BX, BY
    pipe(P, "body", 0.0, 868.0, 28.6, 26.4, x, y)
    pipe(P, "body", 868.0, 1246.0, 28.6, 26.4, x, y)
    P.part("bore", turn_z([(870.0, 26.4), (872.0, 26.4)], 32, x, y))
    # cone at the muzzle with its rolled rim
    P.part("body", turn_z(CA.smooth([(1236.0, 29.6), (1246.0, 30.2), (1256.0, 34.0), (1266.0, 39.4), (1270.0, 41.6)], 3) + [(1271.6, 42.8), (1273.0, 42.2)], 64, x, y),
           turn_z(CA.smooth([(1230.0, 26.6), (1246.0, 27.6), (1256.0, 31.4), (1266.0, 36.8), (1276.0, 41.8)], 3), 48, x, y))
    # breech: thicker mouth, wire guard on six struts, latch on top, black insulating ring with the contact
    band(P, "body", -2.0, 52.0, 30.6, 27.2, x, y, b=1.4)
    P.part("guard", tube([(x + 41.0 * math.sin(a), y + 41.0 * math.cos(a), -28.0) for a in (2 * math.pi * k / 48 for k in range(49))], 2.3, 10))
    for k in range(6):
        a = math.radians(30 + 60 * k)
        P.part("guard", tube([(x + r * math.cos(a), y + r * math.sin(a), z) for r, z in ((40.6, -28.0), (39.6, -18.0), (34.0, -6.0), (31.2, 6.0), (31.2, 16.0))], 2.0, 8))
    P.part("latch", slab(across, round_poly([(2.0, y + 29.0), (70.0, y + 29.0), (70.0, y + 34.0), (58.0, y + 40.0), (8.0, y + 37.0), (-4.0, y + 33.0)], [1, 2, 3, 6, 5, 2], 4), x - 7.0, x + 7.0, 0.9))
    P.part("latch", turn_x([(x - 10.0, 2.6), (x + 10.0, 2.6)], 14, 52.0, y + 34.0))
    band(P, "ring", 58.0, 90.0, 30.2, 28.0, x, y, b=1.0)
    P.part("brass", turn_y([(y + 28.0, 4.2), (y + 34.0, 4.2), (y + 34.6, 5.4), (y + 39.0, 5.4), (y + 40.0, 4.2)], 20, x + 12.0, 74.0))
    P.part("cable", tube(CA.smooth([(x + 12.0, y + 38.0, 78.0), (x + 22.0, y + 32.0, 96.0), (x + 30.6, y + 10.0, 116.0), (x + 31.6, y - 2.0, 150.0)], 4) + [(x + 31.6, y - 2.0, z) for z in range(225, 640, 75)] + CA.smooth([(x + 31.6, y - 2.0, 640.0), (x + 29.0, y - 14.0, 672.0), (x + 18.0, y - 27.0, 700.0), (x + 12.0, y - 31.0, 716.0)], 4), 2.0, 9))
    # the rear half is wound with wire (drawn by the paint), three clamps
    pipe(P, "wound", 92.0, 640.0, 29.5, 28.0, x, y)
    for z in (196.0, 444.0, 604.0):
        band(P, "clamp", z, z + 15.0, 31.0, 28.6, x, y)
        lug(P, "clamp", x, y, z + 2.0, z + 13.0, -90.0 if z > 300 else 60.0, 31.0)
    # shoulder rest of bent wire, two sides joined at the bottom
    REST = [(448.0, -38.0), (470.0, -41.0), (500.0, -40.0), (522.0, -47.0), (536.0, -80.0), (552.0, -92.0), (576.0, -95.0), (590.0, -110.0), (597.0, -146.0), (603.0, -168.0), (612.0, -170.0), (617.0, -160.0), (616.0, -100.0), (614.0, -38.0)]
    side = CA.smooth(REST, 3)
    for sx in (-1, 1):
        P.part("rest", tube([(x + sx * min(17.0, 6.0 + .13 * max(0.0, -38.0 - b)), b, a) for a, b in side], 2.6, 9))
    for a, b in ((564.0, -94.0), (607.0, -169.0)):
        P.part("rest", tube([(x - 17.0, b, a), (x + 17.0, b, a)], 2.6, 9))
    # trigger magneto behind the grip, coupling before it
    P.part("box", slab(across, round_poly([(702.0, -28.0), (780.0, -28.0), (780.0, -56.0), (706.0, -60.0), (702.0, -56.0)], [0, 0, 4, 4, 4], 4), x - 13.0, x + 13.0, 1.6))
    P.part("box", slab(across, round_poly([(774.0, -26.0), (858.0, -26.0), (858.0, -36.0), (774.0, -40.0)], 2.0, 3), x - 11.0, x + 11.0, 1.0))
    for z in (716.0, 768.0):
        P.part("bolt", turn_x([(x - 14.6, 3.0), (x + 14.6, 3.0)], 14, z, -42.0))
    for z0, z1, r in ((866.0, 876.0, 33.0), (876.0, 886.0, 35.4), (886.0, 896.0, 33.0)):
        band(P, "collar", z0, z1, r, 28.4, x, y, b=1.2)
    for a in (62.0, 345.0, 290.0):                                   # none on the left, where the aiming eye is
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        P.part("collar", tube([(x + 36.0 * c, y + 36.0 * s, z) for z in (864.0, 898.0)], 4.2, 14))
    P.part("latch", slab(along, round_poly([(x - 6.0, y + 34.0), (x + 6.0, y + 34.0), (x + 4.0, y + 44.0), (x - 4.0, y + 44.0)], 1.5, 3), 868.0, 894.0, 1.2))
    # grip: two black halves on a steel frame
    G = [(853.0, -33.0), (846.0, -58.0), (836.0, -84.0), (826.0, -112.0), (820.0, -126.0), (814.0, -133.0), (796.0, -134.0), (786.0, -130.0), (781.0, -118.0), (789.0, -94.0), (799.0, -66.0), (806.0, -48.0), (811.0, -33.0)]
    g = round_poly(G, [1, 9, 9, 9, 6, 6, 8, 8, 8, 9, 9, 9, 1], 3)
    P.part("frame", slab(across, g, x - 3.2, x + 3.2, 0.5))
    sm = [(815.0 + (a - 815.0) * .95, -84.0 + (b + 84.0) * .965) for a, b in g]
    for sx in (-1, 1):
        x0, x1 = sorted((x + sx * 2.8, x + sx * 14.6))
        q = [(x + sx * 2.8, sm), (x + sx * 10.4, sm), (x + sx * 13.2, [(815 + (a - 815) * .93, -84 + (b + 84) * .97) for a, b in sm]), (x + sx * 14.8, [(815 + (a - 815) * .78, -84 + (b + 84) * .92) for a, b in sm])]
        P.part("grip", across(q))
        for a, b in ((826.0, -52.0), (804.0, -118.0)):
            P.part("bolt", turn_x(sorted([(x + sx * 12.0, 4.0), (x + sx * 15.0, 4.0), (x + sx * 15.7, 3.2)]), 18, a, b), "box(9.0,2.0,1.1) | rot(0,%d,0)" % 25 + at(x + sx * 15.9, b, a))
    P.part("guard", tube(CA.smooth([(x, -30.0, 890.0), (x, -44.0, 896.0), (x, -72.0, 896.0), (x, -98.0, 884.0), (x, -118.0, 862.0), (x, -129.0, 838.0), (x, -131.0, 816.0)], 4), 2.6, 10))
    P.part("trigger", slab(across, CA.smooth([(836.0, -36.0), (862.0, -36.0), (862.0, -44.0), (857.0, -54.0), (858.0, -64.0), (864.0, -74.0), (860.0, -77.0), (850.0, -70.0), (842.0, -58.0), (836.0, -46.0)], 2)[:-1], x - 4.0, x + 4.0, 1.0))
    ladder(P, x - 28.0)
    rocket(P, 1.0)


def ladder(P, xt):
    """Folding sight at the left of the muzzle: the eye is at x = -62, y = -8, between the two bars."""
    z0, z1 = 1160.0, 1163.0
    P.part("sight", slab(along, round_poly([(-74.0, -44.0), (-50.0, -44.0), (-50.0, 18.0), (-74.0, 18.0)], 2.0, 3), z0, z1, .5), *[along([(z0 - 5, q), (z1 + 5, q)]) for q in
           (round_poly([(-71.2, -41.2), (-63.0, -41.2), (-63.0, -16.2), (-71.2, -16.2)], 1.0, 2), round_poly([(-61.0, -41.2), (-52.8, -41.2), (-52.8, -16.2), (-61.0, -16.2)], 1.0, 2),
            round_poly([(-71.2, -13.8), (-52.8, -13.8), (-52.8, -3.0), (-71.2, -3.0)], 1.0, 2),
            round_poly([(-71.2, -0.6), (-63.0, -0.6), (-63.0, 15.2), (-71.2, 15.2)], 1.0, 2), round_poly([(-61.0, -0.6), (-52.8, -0.6), (-52.8, 15.2), (-61.0, 15.2)], 1.0, 2))])
    P.part("sight", tube([(-52.0, 17.0, 1161.5), (-36.0, 17.0, 1161.5), (-22.0, 17.0, 1161.5)], 2.4, 10))
    band(P, "clamp", 1154.0, 1169.0, 30.4, 28.4, BX, BY)
    P.part("clamp", slab(along, round_poly([(-40.0, 8.0), (-22.0, 8.0), (-22.0, 24.0), (-40.0, 24.0)], 2.5, 3), 1155.0, 1168.0, 1.0))
    P.part("bolt", turn_z([(1152.0, 3.0), (1171.0, 3.0)], 14, -35.0, 17.0))


def rocket(P, k=1.0):
    """M6A3: round fin drum, thin motor, fat head with a blunt cone. Lies at AMMO, points forward."""
    x, y, z = AMMO
    T = lambda prof, n=36: turn_z([(z + a, r) for a, r in prof], n, x, y)
    P.part("rk", T([(-96.0, 10.4), (-94.0, 11.6), (-88.0, 11.6), (-86.0, 10.4), (-24.0, 10.4), (-22.0, 10.9), (-8.0, 10.9)] + CA.smooth([(-4.0, 11.6), (4.0, 16.0), (14.0, 20.6), (22.0, 22.6)], 3) + [(24.0, 23.2), (64.0, 23.2), (66.0, 22.9)]))
    P.part("rk", T([(65.0, 23.0), (74.0, 23.0)] + CA.smooth([(78.0, 22.6), (90.0, 19.2), (104.0, 14.4), (114.0, 11.0)], 2) + [(116.6, 10.0), (118.0, 7.4)]))
    P.part("rkfin", turn_z([(z - 147.0, 22.6), (z - 146.2, 23.2), (z - 116.0, 23.2), (z - 115.2, 22.6)], 40, x, y), turn_z([(z - 150, 21.8), (z - 110, 21.8)], 40, x, y))
    for q in range(6):
        a = math.radians(60 * q)
        c, s = math.cos(a), math.sin(a)
        w = 0.7
        P.part("rkfin", across([(-w, [(z - 145.0, 6.0), (z - 145.0, 22.4), (z - 116.5, 22.4), (z - 98.0, 11.0), (z - 98.0, 6.0)]), (w, [(z - 145.0, 6.0), (z - 145.0, 22.4), (z - 116.5, 22.4), (z - 98.0, 11.0), (z - 98.0, 6.0)])]) + " | rot(%.1f,0,0)" % math.degrees(a) + at(x, y, 0.0))
    P.part("rkcap", T([(-140.0, 7.0), (-128.0, 6.0), (-120.0, 8.4), (-96.0, 9.6)], 28))


# --------------------------------------------------------------------------- Panzerschreck

SHIELD = [(-52.0, 40.0), (-52.0, 212.0), (-30.0, 234.0), (68.0, 234.0), (90.0, 212.0), (90.0, 166.0), (74.0, 158.0)]


def shield(P, z=146.0):
    x, y = SX, SY
    o = round_poly([(-53.0, 19.0), (90.0, 19.0), (90.0, 234.0), (-53.0, 234.0)], [30, 26, 30, 30], 7)
    win = round_poly([(4.0, 158.0), (36.0, 158.0), (36.0, 194.0), (4.0, 194.0)], 2.0, 2)
    cut = [along([(z - 20, q), (z + 20, q)]) for q in (win, circ(x, y, 35.4, 48), [(x, y - 35.0), (x + 40.0, y - 35.0), (x + 40.0, y + 35.0), (x, y + 35.0)])]
    P.part("shield", slab(along, o, z - 1.4, z + 1.4, .5), *cut)
    i1, i2 = round_poly([(-47.0, 25.0), (84.0, 25.0), (84.0, 228.0), (-47.0, 228.0)], [26, 22, 26, 26], 7), round_poly([(-42.0, 30.0), (79.0, 30.0), (79.0, 223.0), (-42.0, 223.0)], [22, 18, 22, 22], 7)
    P.part("shield", slab(along, i1, z - 3.4, z + .6, .9), along([(z - 9, i2), (z + 9, i2)]), *cut)                              # pressed border and cross, raised to the rear and front
    for a, b in (((-34.0, 214.0), (2.0, 160.0)), ((38.0, 160.0), (72.0, 214.0)), ((-34.0, 36.0), (30.0, 92.0)), ((-10.0, 130.0), (72.0, 36.0))):
        P.part("shield", tube([(a[0], a[1], z), (b[0], b[1], z)], 3.3, 14), *cut)
    fr = round_poly([(-2.0, 152.0), (42.0, 152.0), (42.0, 200.0), (-2.0, 200.0)], 3.0, 3)
    P.part("shield", slab(along, fr, z + .6, z + 6.0, .8), along([(z - 9, win), (z + 9, win)]))
    P.part("latch", slab(along, round_poly([(15.0, 200.0), (25.0, 200.0), (25.0, 214.0), (20.0, 220.0), (15.0, 214.0)], 1.5, 3), z + 1.0, z + 5.0, .6))
    for a, b in ((-28.0, 74.0), (18.0, 40.0)):                                                                              # two clips for the spare pane
        P.part("latch", slab(along, round_poly([(a - 11.0, b - 4.0), (a + 11.0, b - 4.0), (a + 11.0, b + 4.0), (a - 11.0, b + 4.0)], 1.5, 3), z - 9.0, z + 9.0, .8))
    band(P, "clamp", z - 12.0, z - 4.0, 36.6, 33.8, x, y)
    P.part("clamp", slab(along, round_poly([(x - 8, y + 34), (x + 8, y + 34), (x + 8, y + 46), (x - 8, y + 46)], 2, 3), z - 14.0, z - 2.0, .8))


def pschreck(P):
    x, y = SX, SY
    pipe(P, "body", -896.0, 524.0, 33.8, 31.6, x, y)
    band(P, "body", 514.0, 528.0, 34.8, 31.8, x, y, b=1.2)
    # breech: ring of flat wire on four bent struts, catch on top, contact box
    P.part("guard", turn_z([(-927.0, 45.8), (-926.0, 46.8), (-919.0, 46.8), (-918.0, 45.8)], 64, x, y), turn_z([(-930, 42.4), (-914, 42.4)], 64, x, y))
    for k in range(4):
        a = math.radians(45 + 90 * k)
        P.part("guard", tube([(x + r * math.cos(a), y + r * math.sin(a), z) for r, z in ((44.4, -922.0), (43.6, -912.0), (38.0, -902.0), (35.6, -892.0), (35.4, -868.0))], 2.8, 9))
    band(P, "clamp", -888.0, -866.0, 36.0, 33.4, x, y)
    P.part("latch", slab(across, round_poly([(-900.0, y + 34.0), (-820.0, y + 34.0), (-820.0, y + 40.0), (-836.0, y + 50.0), (-884.0, y + 46.0), (-906.0, y + 40.0)], [1, 2, 4, 6, 6, 3], 4), x - 9.0, x + 9.0, 1.2))
    P.part("latch", turn_x([(x - 13.0, 3.6), (x + 13.0, 3.6)], 16, -842.0, y + 41.0))
    P.part("latch", slab(across, [(-738.0, y + 32.0), (-690.0, y + 32.0), (-690.0, y + 37.5), (-722.0, y + 41.0), (-738.0, y + 38.0)], x - 7.0, x + 7.0, .6))
    P.part("box", slab(along, round_poly([(x - 48.0, y - 8.0), (x - 30.0, y - 12.0), (x - 30.0, y + 14.0), (x - 48.0, y + 8.0)], 2.5, 3), -880.0, -826.0, 1.2))
    # cable in a pipe along the lower left, into the magnet housing before the rest
    P.part("cable", tube(CA.smooth([(x - 40.0, y, -826.0), (x - 38.0, y - 6.0, -796.0), (x - 34.0, y - 20.0, -740.0), (x - 27.0, y - 29.0, -690.0)], 4) + [(x - 27.0, y - 29.0, q) for q in range(-630, -290, 60)] + [(x - 27.0, y - 29.0, -280.0)], 3.0, 10))
    P.part("box", turn_z([(-300.0, 7.0), (-298.0, 8.6), (-190.0, 8.6), (-188.0, 7.0)], 24, x, y - 43.0))
    P.part("box", turn_z([(-188.0, 4.6), (-128.0, 4.6)], 18, x, y - 42.0))
    P.part("box", slab(across, round_poly([(-190.0, y - 32.0), (62.0, y - 32.0), (62.0, y - 37.0), (-190.0, y - 37.0)], 1.0, 2), x - 9.0, x + 9.0, .8))
    # shoulder rest: one bent strip of sheet
    rest = CA.smooth([(-226.0, y - 34.0), (-232.0, y - 70.0), (-246.0, y - 118.0), (-258.0, y - 162.0), (-270.0, y - 174.0), (-284.0, y - 164.0), (-288.0, y - 120.0), (-300.0, y - 72.0), (-318.0, y - 36.0)], 4)
    P.part("rest", across([(h, [(a + nx, b + ny) for (a, b), (nx, ny) in zip(rest, _off(rest, 1.4))] + [(a - nx, b - ny) for (a, b), (nx, ny) in list(zip(rest, _off(rest, 1.4)))[::-1]]) for h in (x - 13.0, x + 13.0)]))
    # frame with grip: a strip down in front, along the bottom, up through the grip
    P.part("frame", slab(across, round_poly([(74.0, 84.0), (90.0, 84.0), (90.0, -3.0), (74.0, -3.0)], 1.5, 2), x - 8.0, x + 8.0, .8))
    P.part("frame", slab(across, round_poly([(90.0, 2.0), (90.0, -4.0), (-112.0, -4.0), (-112.0, 2.0)], 1.5, 2), x - 8.0, x + 8.0, .8))
    P.part("frame", slab(across, round_poly([(-28.0, 84.0), (-22.0, 84.0), (-58.0, 0.0), (-64.0, 0.0)], .5, 2), x - 6.0, x + 6.0, .6))
    g = round_poly([(-79.0, 85.0), (-111.0, 85.0), (-119.0, 68.0), (-113.0, 50.0), (-122.0, 22.0), (-128.0, 2.0), (-122.0, -4.0), (-96.0, -4.0), (-90.0, 14.0), (-84.0, 40.0)], [1, 2, 6, 9, 9, 6, 5, 3, 8, 8], 4)
    P.part("frame", slab(across, g, x - 3.6, x + 3.6, .5))
    for sx in (-1, 1):
        P.part("grip", across([(x + sx * a, [(-104 + (u + 104) * k, 40 + (v - 40) * k2) for u, v in g]) for a, k, k2 in ((3.2, .97, .98), (9.2, .97, .98), (11.8, .90, .955), (13.0, .76, .92))]))
        for a, b in ((-100.0, 68.0), (-109.0, 12.0)):
            P.part("bolt", turn_x(sorted([(x + sx * 10.0, 3.8), (x + sx * 13.4, 3.8), (x + sx * 14.0, 3.0)]), 18, a, b))
    P.part("frame", slab(across, [(40.0, y - 34.0), (-22.0, y - 34.0), (-19.0, y - 41.0), (-8.0, y - 49.5), (14.0, y - 50.0), (34.0, y - 42.0), (40.0, y - 38.0)], x - 8.0, x + 8.0, .5))
    P.part("trigger", slab(across, CA.smooth([(-60.0, 86.0), (-34.0, 86.0), (-34.0, 76.0), (-39.0, 66.0), (-38.0, 56.0), (-32.0, 47.0), (-36.0, 44.0), (-46.0, 51.0), (-54.0, 64.0), (-60.0, 76.0)], 2)[:-1], x - 4.5, x + 4.5, 1.0))
    shield(P)
    # front: sight plate at the left (eye at x = 18.8, y = 165.2), foot of bent strip under the muzzle
    z0, z1 = 489.0, 492.4
    pl = round_poly([(4.0, 126.0), (34.0, 126.0), (34.0, 181.0), (4.0, 181.0)], [6, 2, 6, 6], 4)
    P.part("sight", slab(along, pl, z0, z1, .6), along([(z0 - 5, round_poly([(9.0, 155.0), (28.6, 155.0), (28.6, 176.0), (9.0, 176.0)], 2.0, 3)), (z1 + 5, round_poly([(9.0, 155.0), (28.6, 155.0), (28.6, 176.0), (9.0, 176.0)], 2.0, 3))]),
           along([(z0 - 5, round_poly([(14.0, 132.0), (24.0, 132.0), (24.0, 149.0), (14.0, 149.0)], 2.0, 3)), (z1 + 5, round_poly([(14.0, 132.0), (24.0, 132.0), (24.0, 149.0), (14.0, 149.0)], 2.0, 3))]))
    P.part("sight", along([(z0 + .5, [(16.0, 154.0), (21.6, 154.0), (19.3, 165.2), (18.3, 165.2)]), (z1 - .5, [(16.0, 154.0), (21.6, 154.0), (19.3, 165.2), (18.3, 165.2)])]))
    P.part("sight", slab(along, round_poly([(30.0, 128.0), (46.0, 128.0), (46.0, 146.0), (30.0, 146.0)], 2.0, 3), 484.0, 489.4, .8))
    P.part("bolt", turn_z([(481.0, 3.6), (495.0, 3.6)], 16, 34.0, 134.0))
    foot = [(x - 21.0, y - 26.0), (x - 23.0, y - 56.0), (x - 20.0, y - 65.0), (x - 11.0, y - 69.0), (x + 11.0, y - 69.0), (x + 20.0, y - 65.0), (x + 23.0, y - 56.0), (x + 21.0, y - 26.0)]
    P.part("rest", tube([(a, b, 470.0) for a, b in foot], 3.0, 10))
    rocket_ps(P)


def _off(q, t):
    """Normals of a line of points, t long."""
    q = np.array(q, float)
    g = np.gradient(q, axis=0)
    n = np.stack([-g[:, 1], g[:, 0]], -1)
    return n / np.linalg.norm(n, axis=1)[:, None] * t


def rocket_ps(P):
    """RPzB.Gr. 4322: long nose with its fuze, stepped head, tail tube in a round fin drum."""
    x, y, z = AMMO
    T = lambda prof, n=40: turn_z([(z + a, r) for a, r in prof], n, x, y)
    P.part("rk", T([(-86.0, 11.0), (-20.0, 11.0), (-18.0, 11.6), (2.0, 11.6)] + CA.smooth([(6.0, 13.0), (22.0, 18.6), (34.0, 22.8), (42.0, 24.0)], 3) + [(44.0, 24.4), (86.0, 24.4), (88.0, 23.8)]))
    P.part("rk", T([(87.0, 23.6), (92.0, 23.6)] + CA.smooth([(96.0, 22.6), (116.0, 16.6), (138.0, 10.6), (152.0, 7.0)], 3)))
    P.part("rkcap", T([(150.0, 7.4), (164.0, 7.4), (166.0, 6.4), (178.0, 5.8), (182.0, 3.6), (183.0, 1.6)], 28))
    P.part("rkfin", T([(-115.0, 23.8), (-114.0, 24.6), (-76.0, 24.6), (-75.0, 23.8)], 44), T([(-118, 23.0), (-70, 23.0)], 44))
    for q in range(8):
        w = 0.8
        o = [(z - 113.0, 7.0), (z - 113.0, 23.4), (z - 77.0, 23.4), (z - 62.0, 10.6), (z - 62.0, 7.0)]
        P.part("rkfin", across([(-w, o), (w, o)]) + " | rot(%.1f,0,0)" % (45.0 * q) + at(x, y, 0.0))
    P.part("rkcap", T([(-112.0, 9.0), (-100.0, 7.4), (-90.0, 11.4), (-84.0, 11.4)], 28))


# --------------------------------------------------------------------------- Panzerfaust 60

TR, TI, T0, T1 = 25.0, 23.5, -422.0, 378.0                                # the tube: 50 mm, 800 long, up to where the game's head begins; the hands leave 26.4 mm round its axis
HINGE = (269.75, 45.45)                                                  # z, y: the one point of the leaf that stays where it is while the game's clip raises it
LEAF = 253.0                                                             # its face, towards the eye
PZ = lambda x: 247.0 - (x - 775) * .193                                  # columns and rows of 02340.jpg at the trigger box
PYY = lambda y: PY + TR + (884 - y) * .19
Q_ = lambda q: [(PZ(a), PYY(b)) for a, b in q]
WIN = [(128.0, 137.0), (107.5, 118.0), (88.0, 97.0)]                     # the eye looks at y = 112.5, 5 mm above the middle one's edge, as on the game's (on the edge itself the bar hid the target)
FLANGE = [(LEAF + .4, 146.6), (263.0, 146.6), (264.6, 133.0), (281.5, 54.0), (285.5, 44.0), (284.0, 34.0), (277.0, 27.0), (268.0, 24.4), (LEAF + .4, 26.0)]
HEADP = [(245.0, 25.6), (243.6, 26.6), (241.0, 27.4), (224.4, 39.4), (223.4, 40.6), (221.8, 40.6), (221.0, 38.4), (219.0, 38.0), (180.0, 48.8), (140.0, 59.8), (97.6, 71.4), (97.0, 73.2), (95.8, 74.5), (93.6, 74.5), (92.4, 73.2), (91.8, 71.2), (72.0, 70.2), (70.8, 69.2),
         (70.4, 58.4), (52.0, 57.6), (49.6, 57.0), (47.4, 55.6), (2.2, 28.0), (.7, 26.6), (0.0, 24.8), (-.0, 5.0)]     # the head from its nose backwards: distance, radius (mm)
NOSE = 133.2                                                             # the nose, before the head's own point


def window(b, t, w=5.4):
    """A window of the leaf: a small notch in the middle of its lower edge."""
    return [(-w, b), (-1.7, b), (0.0, b - 1.7), (1.7, b), (w, b), (w, t), (-w, t)]


def rivet(P, name, s, x, z, y, r=3.6):
    P.part(name, turn_x(sorted([(s * (x - 1.5), r), (s * (x + .5), r), (s * (x + 1.3), r * .82), (s * (x + 1.8), r * .4)]), 20, z, y))


def cotter(P, name, x, z, y, r=5.2):
    """At the right: a pin's end with a ring through it."""
    P.part(name, turn_x([(x - 1.0, 2.5), (x + 3.0, 2.5), (x + 3.6, 1.9)], 16, z, y))
    P.part(name, tube([(x + 1.6 + .5 * math.cos(a), y - 2.6 + r * math.cos(a), z + r * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 27)], .8, 8))


def pfaust(P):
    x, y = 0.0, PY
    pipe(P, "body", T0, T1, TR, TI, x, y, step=75.0)
    P.part("bore", turn_z([(T0 + 30.0, TI + .2), (T0 + 32.0, TI + .2)], 40, x, y))                     # paper cover inside
    P.part("frame", turn_y([(y + TR - 2.0, 3.6), (y + TR + 3.6, 3.6), (y + TR + 5.0, 2.6), (y + TR + 5.4, 1.0)], 20, 0.0, T1 - 9.0))      # catch for the head
    P.part("frame", slab(across, round_poly([(T1 - 20.0, y + TR - 1.5), (T1 - 1.5, y + TR - 1.5), (T1 - 1.5, y + TR + 1.6), (T1 - 20.0, y + TR + 1.6)], .8, 2), -5.0, 5.0, .5))
    # strip on the tube, ears for the leaf, the sear's channel under the trigger, two spots of weld
    P.part("frame", slab(across, round_poly(Q_([(555, 848), (1300, 848), (1300, 906), (555, 906)]), [1, 0, 0, 1], 3), -7.0, 7.0, .7))
    P.part("frame", slab(across, round_poly([(HINGE[0] - 9, 22.0), (HINGE[0] + 9, 22.0), (HINGE[0] + 6, HINGE[1] + 5), (HINGE[0] - 6, HINGE[1] + 5)], [0, 0, 5, 5], 4), -8.0, 8.0, .6),
           across([(-6.6, q := [(HINGE[0] - 20, 30.0), (HINGE[0] + 20, 30.0), (HINGE[0] + 20, 60.0), (HINGE[0] - 20, 60.0)]), (6.6, q)]))
    P.part("frame", slab(across, round_poly(Q_([(840, 830), (1120, 800), (1200, 812), (1200, 856), (840, 856)]), [1, 3, 1, 0, 0], 3), -5.2, 5.2, .7))
    for a, w in ((1140, 9.4), (530, 7.6)):
        P.part("frame", turn_x([(-w, 1.2), (-w + 1.4, 2.6), (w - 1.4, 2.6), (w, 1.2)], 12, PZ(a), 21.2))
    # trigger (`cock`), folded sheet open below: tongue with its tip turned up, a wider collar round it, the box with its open end
    t = round_poly(Q_([(752, 668), (766, 654), (779, 656), (800, 687), (1180, 703), (1330, 711), (1330, 846), (1200, 825), (1100, 810), (960, 770), (806, 716), (778, 700)]), [1, 1.2, 1.2, 5, 3, 0, 0, 6, 9, 9, 3, 3], 4)
    P.part("lever", slab(across, t, -9.2, 9.2, .7), across([(-7.9, q := Q_([(812, 698), (1180, 711), (1340, 719), (1340, 940), (812, 940)])), (7.9, q)]))
    P.part("lever", slab(across, round_poly(Q_([(1212, 699), (1326, 707), (1352, 868), (1300, 852), (1232, 832), (1212, 826)]), [2, 3, 4, 6, 3, 1], 4), -11.6, 11.6, .8), across([(-10.2, q := Q_([(1190, 708), (1370, 717), (1370, 940), (1190, 940)])), (10.2, q)]))
    P.part("lever", slab(across, round_poly(Q_([(1300, 711), (1822, 752), (1822, 886), (1352, 886), (1300, 856)]), [0, 1.2, .8, 6, 0], 4), -10.0, 10.0, .8),
           across([(-8.6, q := Q_([(1290, 719), (1840, 761), (1840, 815), (1290, 815)])), (8.6, q)]), turn_x([(-20.0, 2.2), (20.0, 2.2)], 16, PZ(1778), PYY(781)))
    P.part("lever", turn_y([(PYY(697) - 1.0, 5.0), (PYY(690), 5.0), (PYY(685), 3.6)], 24, 0.0, PZ(1066)))                                 # the trigger's button on top
    rivet(P, "lever", -1, 10.0, PZ(1416), PYY(766)); cotter(P, "lever", 10.0, PZ(1416), PYY(766))
    # the sight (`safety`), standing: face towards the eye, sides deeper towards the hinge, slots at their tips
    face = round_poly([(-10.4, 26.0), (10.4, 26.0), (10.0, 147.0), (-10.0, 147.0)], [1, 1, 1.5, 1.5], 3)
    P.part("leaf", slab(along, face, LEAF, LEAF + 1.6, .4), *[along([(LEAF - 5, window(a, b)), (LEAF + 5, window(a, b))]) for a, b in WIN])
    for sx in (-1, 1):
        P.part("leaf", slab(across, round_poly(FLANGE, [0, 2, 6, 14, 6, 6, 6, 6, 0], 4), *sorted((sx * 9.2, sx * 10.7)), .4), across([(-20, q := round_poly([(LEAF + 3.4, 135.5), (260.6, 135.5), (259.6, 144.0), (LEAF + 3.4, 144.0)], 1.8, 3)), (20, q)]))
        P.part("leaf", slab(across, round_poly([(LEAF + 3.0, 118.0), (LEAF + 5.6, 118.0), (LEAF + 5.6, 131.0), (LEAF + 3.0, 131.0)], 1.0, 2), *sorted((sx * 10.0, sx * 11.5)), .4))
    rivet(P, "leaf", -1, 10.7, *HINGE); rivet(P, "leaf", 1, 10.7, *HINGE)
    rivet(P, "leaf", -1, 10.7, 260.0, 34.0); cotter(P, "leaf", 10.7, 260.0, 35.0)
    P.part("leaf", turn_x([(-10.0, 2.0), (10.0, 2.0)], 14, *HINGE))
    head(P)


def head(P, n=80):
    """The 149 mm warhead: collar that takes the tube, long cone of sheet, its rolled lip, broad band, blunt nose. The charge's tube reaches into ours."""
    x, y, z = AMMO
    P.part("head", turn_z([(z + NOSE - s_ + 1e-3 * i, r) for i, (s_, r) in enumerate(HEADP)], n, x, y))
    P.part("tail", turn_z([(z - 181.0, 19.0), (z - 180.0, 20.4), (z - 108.0, 20.4)], 32, x, y))


LABEL = (95.0, 217.0, 50.0, 113.0)                                       # paper label on the cone: from, to (mm behind the nose), half its width and its middle in degrees (90 = up, 180 = left)


def label():
    """How to use it, drawn here after 02342.jpg; black = 1. The top of the text is towards the nose, so the man with it in his hands can read it."""
    from PIL import Image, ImageDraw, ImageFont
    W_, H_ = 1000, 1120
    im = Image.new("L", (W_, H_), 255); d = ImageDraw.Draw(im)
    f = lambda k, b=False: ImageFont.truetype("arialbd.ttf" if b else "arial.ttf", k)
    d.rectangle((8, 8, W_ - 9, H_ - 9), outline=0, width=13)
    d.text((52, 90), "Panzerfaust", font=f(106, True), fill=0); d.text((130, 226), "60 m", font=f(98, True), fill=0)
    d.rectangle((718, 66, 750, 110), fill=0); d.text((655, 116), "Vorsicht", font=f(42), fill=0); d.rectangle((718, 168, 750, 216), fill=0); d.polygon([(668, 204), (800, 204), (734, 286)], fill=0)
    # the man with the tube under his arm, the blast behind him
    d.ellipse((836, 150, 896, 222), fill=0); d.pieslice((818, 122, 914, 210), 180, 360, fill=0); d.rectangle((812, 162, 920, 174), fill=0)
    d.polygon([(812, 236), (916, 236), (930, 330), (912, 420), (900, 560), (822, 560), (808, 420), (796, 330)], fill=0)
    d.line([(700, 372), (962, 316)], fill=255, width=34); d.line([(700, 372), (962, 316)], fill=0, width=20); d.line([(842, 290), (870, 372), (930, 350)], fill=255, width=9)
    d.polygon([(940, 262), (978, 270), (968, 344), (934, 340)], outline=0, fill=255, width=6)
    for q in ((560, 410), (590, 376), (610, 436)): d.ellipse((q[0] - 34, q[1] - 26, q[0] + 34, q[1] + 26), outline=0, width=7)
    for q in (-26, 0, 26): d.line([(690, 376 + q * .4), (612, 398 + q)], fill=0, width=6)
    for i, t in enumerate(("1. Kopf abnehmen.", "2. Kopf senkrecht halten, Zündladung", "    einsetzen, dass das Papier-Abdeckblatt", "    sichtbar ist.", "3. Zünder einsetzen m. d. Zündhütchen", "    gegen das Papier-Abdeckblatt.", "4. Kopf wieder aufstecken.", "5. Die Pappkappe am Rohrende beim", "    Abschuss aufgesetzt.")):
        d.text((60, 610 + i * 52), t, font=f(46), fill=0)
    return 1 - np.asarray(im, float) / 255


# --------------------------------------------------------------------------- paint

def paint(p, n, ids, names, AO, edge, noise):
    import sculta as SC
    import surf as SF
    import surface_maps
    noise = SF.par(noise)
    show = surface_maps.Shown(globals().get("SHOWN"))                                                            # for the normal and the specular map (tools/hand_maps.py)
    rk = np.isin(ids, [names.index(s) for s in ("rk", "rkfin", "rkcap", "head", "tail") if s in names])             # the round was baked inside the tube: its own light instead
    rr = np.hypot(p[:, 0] * 1e3 - AMMO[0], p[:, 1] * 1e3 - AMMO[1])
    AO = np.where(rk & (VARIANT != "pfaust"), np.where((p[:, 2] * 1e3 < AMMO[2] - 70.0) & (rr < 21.0), 0.45, 0.88), AO)
    is_ = lambda *q: np.isin(ids, [names.index(s) for s in q if s in names])
    x, y, z = p.T * 1e3
    P_ = SC.load(str(_HERE / "work" / ("lau_%s.glb" % VARIANT)))
    d = SF.edges(str(_HERE), [type("P", (), {"v": v, "f": t})() for q, v, t in P_], p, deg=24, reach=0.0016)
    c = np.zeros(p.shape) + 60.0
    ss, on = SF.ss, np.ones(len(p), bool)
    mix = lambda a, b, k: a * (1 - k[:, None]) + b * k[:, None]
    ink = lambda k, col: np.array(col, float) * (.40 + .60 * AO[k])[:, None]

    def rust(k, lo, hi, amount=.75, seed=40, tone=(78.0, 54.0, 38.0)):
        q = p[k] * (1, 1, .6)
        r = ss(lo, hi, .5 * noise(q, 30, seed) + .3 * noise(q, 130, seed + 1) + .2 * noise(q, 560, seed + 2)) * amount
        c[k] = mix(c[k], ink(k, tone) * (.7 + .6 * noise(q, 330, seed + 3))[:, None], r)
        show.dull(k, 1 - .8 * r); show.deeper(k, .04 * r)

    def tube_text(k, s, ax, zc, w, h, ang, r, col, strength=.8):
        """Print along the tube: ang 90 = on top, 180 = the left side; read from that side."""
        a = np.arctan2(y[k] - ax[1], x[k] - ax[0])
        left = ang > 90
        v = ((a - math.radians(ang)) * r * (1 if left else -1) + h / 2) / h
        u = (zc + w / 2 - z[k]) / w if left else (z[k] - zc + w / 2) / w
        m = (u > 0) & (u < 1) & (v > 0) & (v < 1)
        if m.any():
            i = np.where(k)[0][m]
            t = SF.stamp(s, u[m], v[m], w / h) * strength * np.clip(.30 + 1.2 * noise(p[i], 260, 77), 0, 1)
            c[i] = mix(c[i], ink(i, col), t)

    if VARIANT == "bazooka":
        od = (70, 74, 46)
        base = {"body": od, "wound": (66, 70, 45), "clamp": (72, 76, 49), "collar": (76, 80, 52), "rest": (74, 78, 50), "guard": (72, 76, 48), "latch": (68, 72, 46), "box": (68, 72, 47), "ring": (28, 28, 30), "brass": (140, 112, 62), "cable": (52, 50, 40),
                "bolt": (104, 104, 98), "frame": (70, 74, 48), "grip": (30, 30, 32), "trigger": (72, 74, 60), "sight": (54, 56, 48), "bore": (40, 40, 38), "rk": (70, 74, 48), "rkfin": (74, 77, 54), "rkcap": (98, 98, 92)}
        for q, w in base.items():
            c[is_(q)] = w
        c0 = c; c = SF.metal(c0, p * (1, 1, .7), n, AO, d, noise, ~is_("ring", "grip"), sheen=1.15, nicks=.7, wear=.72, halo=.72, keep=show.kept); show.steel(~is_("ring", "grip"), c0, .44, AO)
        show.lacquer(~is_("ring", "grip", "brass", "cable", "bolt", "bore", "rkcap"), AO, light=.11, rough=.54); show.tell(is_("cable"), .05, .70); show.dull(is_("bore"), .3)
        show.brass(is_("brass"), np.broadcast_to([140.0, 112, 62], (int(is_("brass").sum()), 3)), p, AO, noise)
        k = is_("wound")                                                       # wire laid turn by turn, broken up by thick paint
        turn = np.sin(z[k] * 2 * math.pi / 1.45 + .8 * (noise(p[k], 60, 3) - .5)); keep = .35 + .65 * ss(.30, .62, noise(p[k], 34, 4))
        c[k] *= (1 + .30 * turn * keep)[:, None]; show.deeper(k, .05 * (1 - turn * keep))
        rust(is_("body", "wound", "clamp", "collar", "box"), .69, .79, .5); rust(is_("rest", "guard", "latch"), .66, .76, .45, 46)
        for q, col, rr in (("grip", (30.0, 29.0, 30.0), .30), ("ring", (26.0, 26.0, 28.0), .55)):
            k = is_(q); b = np.array(col) * (.85 + .35 * noise(p[k], 70, 8))[:, None]; e = ss(1.0, .1, d[k] * 1e3) * ss(.35, .65, noise(p[k], 240, 9)); b = mix(b, np.array([92.0, 88.0, 82.0]) * np.ones((len(b), 1)), .5 * e)
            sc = SF.scratches(p[k], n[k], np.ones(len(b), bool), 200, 10, .003, .016, .00014); b = mix(b, np.array([84.0, 80.0, 76.0]) * np.ones((len(b), 1)), .5 * sc)
            c[k] = b * (.36 + .64 * AO[k])[:, None] + (SF._studio_spec(n[k], np.full(len(b), rr)) * 60.0 * AO[k])[:, None]; show.tell(k, (.16 if q == "grip" else .06) * AO[k] ** .8, .32 if q == "grip" else .62, .03 * sc)
        k = is_("body"); ax = (BX, BY); yel = (190, 160, 60)
        for s, zc, w, h, a in (("LAUNCHER, ROCKET, 2.36-INCH, M9", 1020.0, 190.0, 7.5, 128.0), ("ORD. DEPT. U.S.  No. 118204", 1012.0, 150.0, 6.0, 148.0), ("LAUNCHER, ROCKET, 2.36-INCH, M9", 1020.0, 190.0, 7.5, 40.0)):
            tube_text(k, s, ax, zc, w, h, a, 28.6, yel, .72)
        k = is_("rk"); ax = AMMO[:2]
        for a in (150.0, 30.0):
            tube_text(k, "ROCKET, H.E., A.T.", ax, AMMO[2] + 44.0, 38.0, 6.0, a + 10, 23.2, yel); tube_text(k, "2.36-IN. M6A3", ax, AMMO[2] + 44.0, 36.0, 6.0, a - 10, 23.2, yel)
        q = is_("rk") & (z > AMMO[2] + 66.0) & (z < AMMO[2] + 72.0); c[q] = mix(c[q], ink(q, yel), np.full(int(q.sum()), .8))
    else:
        fire = VARIANT == "pfaust"
        yellow, green = (158, 129, 78) if fire else (132, 116, 74), (76, 82, 56)
        for q in set(names):
            c[is_(q)] = yellow
        for q, w in {"bolt": (106, 100, 84), "bore": (34, 33, 31), "grip": (46, 38, 32), "cable": (112, 100, 66), "rk": (86, 90, 68), "rkfin": (82, 86, 68), "rkcap": (110, 108, 100), "trigger": (96, 90, 74), "tail": (120, 92, 58), "sight": (120, 106, 70), "leaf": (124, 110, 72), "lever": (128, 112, 72)}.items():
            c[is_(q)] = w
        if fire:
            for q, w in (("leaf", 1.0), ("lever", 1.0), ("frame", .97), ("head", 1.01)): c[is_(q)] = np.array(yellow, float) * w
            c *= (.95 + .10 * noise(p * (1, 1, .4), 16, 21))[:, None]                               # one coat, a little uneven
        spray = ~is_("leaf", "sight", "grip", "bore", "rk", "rkfin", "rkcap", "tail", "bolt", "trigger")                      # green sprayed thinly over the dark yellow
        q = p[spray] + .03 * (np.stack([noise(p[spray], 12, 20 + j) for j in range(3)], -1) - .5)
        g = ss(.52, .66, .75 * noise(q * (1, 1, .55), 11 if fire else 8, 24) + .25 * noise(q, 44, 25)) * (.60 if fire else .72)
        if not fire: c[spray] = mix(c[spray], np.array(green, float) * np.ones((len(q), 1)), g)
        c0 = c; c = SF.metal(c0, p * (1, 1, .7), n, AO, d, noise, ~is_("grip", "tail"), sheen=1.1, nicks=.7, wear=.72, halo=.72, keep=show.kept); show.steel(~is_("grip", "tail"), c0, .44, AO)
        show.lacquer(~is_("grip", "tail", "cable", "bolt", "bore", "rkcap", "trigger"), AO, light=.11, rough=.56); show.tell(is_("cable"), .05, .70); show.dull(is_("bore"), .3)
        rust(spray, *((.74, .84, .35) if fire else (.67, .77, .55)), 50); rust(is_("lever", "frame", "latch", "guard"), .64, .75, .3 if fire else .4, 56)
        k = is_("tail"); c[k] = np.array([128.0, 98.0, 62.0]) * (.7 + .5 * noise(p[k] * (1, 1, .1), 500, 30))[:, None] * (.4 + .6 * AO[k])[:, None]; show.tell(k, .06 * AO[k] ** .8, .66)
        k = is_("grip")
        if k.any():
            dk = SF.edges(str(_HERE), [type("P", (), {"v": v, "f": t})() for q, v, t in P_ if q == "grip"], p[k], deg=30, reach=0.0014)
            w = SF.walnut(p[k], n[k], AO[k], dk, noise, (0.0, .94, .34), (.02, -.02), 31) * np.array([.86, .78, .74]); c[k] = SF.used_wood(w, p[k], n[k], AO[k], dk, noise, 35, steel=p[is_("frame")][::9], used=.8, keep=show.kept); show.wood(k, AO)
        red, black, white = (138, 40, 30), (34, 32, 28), (196, 190, 170)
        if fire:
            # stencilled along both sides, the right one upside down as on the photos; the arrow points at the blast
            k = is_("body") & (n[:, 2] < .5); r_ = np.hypot(x, y - PY); k &= r_ > TR - .8
            for left in (True, False):
                a = np.degrees(np.arctan2(y - PY, x)); a = np.where(a < -90, a + 360, a)
                up = ((171.0 - a) if left else (9.0 - a)) * math.radians(1) * TR                         # mm over the middle of the line, for its reader
                side_ = (x < 0) if left else (x > 0)
                for s, za, zb, hh in (("Vorsicht!", -8.0, -118.0, 21.0), ("Starker Feuerstrahl!", -142.0, -341.0, 17.0)):
                    u, v = (za - z) / (za - zb), .5 - up / hh
                    m = k & side_ & (u > 0) & (u < 1) & (v > 0) & (v < 1)
                    if m.any(): c[m] = mix(c[m], ink(m, red), SF.stamp(s, u[m], v[m], (za - zb) / hh) * .9 * np.clip(.45 + .9 * noise(p[m], 260, 77), 0, 1))
                q, w = z + 395.0, np.abs(up)                                                         # mm before the arrow's tip
                m = k & side_ & (((q > 0) & (q < 13) & (w < q * .62)) | ((q >= 13) & (q < 29) & (w < 3.6)))
                c[m] = mix(c[m], ink(m, red), .9 * np.clip(.45 + .9 * noise(p[m], 260, 77), 0, 1))
            k = is_("head"); hx = AMMO[:2]; rr = np.hypot(x - hx[0], y - hx[1])
            L = label(); a0, a1, half, mid = LABEL; s_ = AMMO[2] + NOSE - z; a = np.degrees(np.arctan2(y - hx[1], x - hx[0])); a = np.where(a < -90, a + 360, a)
            u, v = .5 - (a - mid) / (2 * half), (s_ - a0 - 5.0) / (a1 - a0 - 5.0)
            m = k & (u > 0) & (u < 1) & (v > 0) & (v < 1) & (rr > 30) & ((np.minimum.reduce([u, 1 - u, v, 1 - v]) > .03) | (noise(p, 150, 60) > .36))
            pap = ink(m, (196, 184, 150)) * (.86 + .2 * noise(p[m], 90, 61))[:, None]
            i_, j_ = (v[m] * (L.shape[0] - 1)), (u[m] * (L.shape[1] - 1)); i0, j0 = i_.astype(int), j_.astype(int); fi, fj = i_ - i0, j_ - j0; i1, j1 = np.minimum(i0 + 1, L.shape[0] - 1), np.minimum(j0 + 1, L.shape[1] - 1)
            t = L[i0, j0] * (1 - fi) * (1 - fj) + L[i1, j0] * fi * (1 - fj) + L[i0, j1] * (1 - fi) * fj + L[i1, j1] * fi * fj
            c[m] = mix(pap, ink(m, black), t * .92); show.tell(m, .05 * AO[m] ** .8, .74, -.08)      # paper, glued on
            m = is_("body") & (r_ < TI + .6) & (np.abs(n[:, 2]) < .5); c[m] *= .45; show.dull(m, .3)                      # sooty inside
        else:
            k, ax = is_("body"), (SX, SY)
            tube_text(k, "R.Pz.B. 54", ax, -420.0, 96.0, 15.0, 140.0, 33.8, black, .75); tube_text(k, "bei Kopf  -25 bis +20 Grad", ax, -610.0, 150.0, 8.0, 140.0, 33.8, black, .7); tube_text(k, "R.Pz.B. 54", ax, 330.0, 90.0, 14.0, 138.0, 33.8, black, .7)
            k = is_("shield") & (n[:, 2] < -.6)                                                            # inside of the shield, towards the eye
            for s, y0, w, h, xc in (("ACHTUNG!", 146.0, 40.0, 7.5, -26.0), ("Nur mit Scheibe", 137.0, 44.0, 5.0, -26.0), ("schiessen!", 130.5, 32.0, 5.0, -26.0)):
                uu, vv = (x[k] - xc + w / 2) / w, (y0 + h / 2 - y[k]) / h; t = (uu > 0) & (uu < 1) & (vv > 0) & (vv < 1)
                if t.any():
                    i = np.where(k)[0][t]; c[i] = mix(c[i], ink(i, white), SF.stamp(s, uu[t], vv[t], w / h) * .75 * np.clip(.3 + 1.2 * noise(p[i], 260, 78), 0, 1))
            k = is_("rk")
            for a in (140.0, 40.0):
                tube_text(k, "R.Pz.B.Gr. 4322", AMMO[:2], AMMO[2] + 65.0, 38.0, 6.0, a, 24.4, black, .85)
    return np.clip(c, 0, 255)


SHAPES = dict(bazooka=bazooka, pschreck=pschreck, pfaust=pfaust)


def script():
    P = Script()
    SHAPES[VARIANT](P)
    return P.text()


# --------------------------------------------------------------------------- carried models, four levels

def script_world(k):
    P = Script()
    n = (24, 14, 9, 6)[k]
    x, y, z = AMMO
    if VARIANT == "bazooka":
        X, Y = BX, BY
        P.part("body", turn_z([(-2.0, 30.4), (52.0, 30.4), (54.0, 28.8), (640.0, 29.4), (642.0, 28.6), (1244.0, 28.8), (1273.0, 42.6)] if k < 2 else [(-2.0, 29.6), (1240.0, 28.8), (1273.0, 42.6)], n, X, Y), turn_z([(-6.0, 26.4), (70.0, 26.4)], n, X, Y), turn_z([(1200.0, 25.0), (1240.0, 26.4), (1276.0, 41.0)], n, X, Y))
        if k < 2:
            P.part("guard", tube([(X + 41.0 * math.sin(a), Y + 41.0 * math.cos(a), -28.0) for a in (2 * math.pi * q / n for q in range(n + 1))], 2.6, (5, 4)[k]))
            for q in range(3 if k else 6):
                a = math.radians(30 + (120 if k else 60) * q)
                P.part("guard", tube([(X + r * math.cos(a), Y + r * math.sin(a), b) for r, b in ((40.6, -28.0), (31.0, 6.0))], 2.4, 4))
            P.part("latch", across([(h, [(-4.0, Y + 28.0), (70.0, Y + 28.0), (58.0, Y + 40.0), (0.0, Y + 36.0)]) for h in (X - 7.0, X + 7.0)]))
            P.part("ring", turn_z([(58.0, 30.8), (90.0, 30.8)], n, X, Y))
            for a in (196.0, 444.0, 604.0):
                P.part("clamp", turn_z([(a, 31.4), (a + 15.0, 31.4)], n, X, Y))
        P.part("collar", turn_z([(866.0, 34.6), (896.0, 34.6)], n, X, Y))
        P.part("grip", slab(across, [(853.0, -30.0), (836.0, -84.0), (820.0, -130.0), (790.0, -133.0), (781.0, -118.0), (811.0, -30.0)], X - 13.6, X + 13.6, (2.5, 0, 0, 0)[k]))
        if k < 3:
            P.part("box", across([(h, [(702.0, -26.0), (780.0, -26.0), (780.0, -56.0), (704.0, -60.0)]) for h in (X - 13.0, X + 13.0)]))
            R = [(470.0, -32.0), (522.0, -47.0), (548.0, -92.0), (580.0, -96.0), (606.0, -170.0), (616.0, -160.0), (614.0, -32.0)]
            if k < 2:
                for sx in (-1, 1):
                    P.part("rest", tube([(X + sx * min(17.0, 6.0 + .13 * max(0.0, -38.0 - b)), b, a) for a, b in R], 2.8, (5, 3)[k]))
                P.part("rest", tube([(X - 17.0, -168.0, 607.0), (X + 17.0, -168.0, 607.0)], 2.8, 4))
                P.part("guard", tube([(X, b, a) for a, b in ((893.0, -30.0), (896.0, -72.0), (872.0, -110.0), (820.0, -131.0))], 2.8, (5, 3)[k]))
            else:
                P.part("rest", tube([(X, b, a) for a, b in ((522.0, -40.0), (606.0, -168.0), (614.0, -32.0))], 4.0, 3))
        if k < 2:
            P.part("trigger", across([(h, [(838.0, -34.0), (862.0, -34.0), (858.0, -60.0), (864.0, -76.0), (846.0, -62.0)]) for h in (X - 4.0, X + 4.0)]))
            o = [along([(1158.0, q), (1165.0, q)]) for q in ([(-71.0, -41.0), (-53.0, -41.0), (-53.0, -16.0), (-71.0, -16.0)], [(-71.0, -13.0), (-53.0, -13.0), (-53.0, 15.0), (-71.0, 15.0)])]
            P.part("sight", along([(a, [(-74.0, -44.0), (-50.0, -44.0), (-50.0, 18.0), (-74.0, 18.0)]) for a in (1160.0, 1163.4)]), *(o if k == 0 else []))
            P.part("sight", tube([(-52.0, 17.0, 1161.5), (-22.0, 17.0, 1161.5)], 2.6, 4))
        P.part("rk", turn_z([(z - 96.0, 10.6), (z - 8.0, 10.9), (z + 22.0, 23.0), (z + 72.0, 23.0), (z + 114.0, 11.0), (z + 118.0, 7.0)] if k < 2 else [(z - 96.0, 10.6), (z - 4.0, 10.9), (z + 24.0, 23.0), (z + 70.0, 23.0), (z + 118.0, 8.0)], (16, 10, 7, 5)[k], x, y))
        P.part("rkfin", turn_z([(z - 147.0, 23.2), (z - 115.0, 23.2), (z - 97.0, 10.0)], (16, 10, 7, 5)[k], x, y), *([turn_z([(z - 150.0, 21.6), (z - 120.0, 21.6)], 16, x, y)] if k == 0 else []))
        if k == 0:
            for q in range(3):
                P.part("rkfin", across([(h, [(z - 145.0, -22.0), (z - 145.0, 22.0), (z - 118.0, 22.0), (z - 118.0, -22.0)]) for h in (-.8, .8)]) + " | rot(%d,0,0)" % (60 * q) + at(x, y, 0.0))
    elif VARIANT == "pschreck":
        X, Y = SX, SY
        P.part("body", turn_z([(-896.0, 34.0), (528.0, 34.0)], n, X, Y), turn_z([(-900.0, 31.6), (-820.0, 31.6)], n, X, Y), turn_z([(440.0, 31.6), (532.0, 31.6)], n, X, Y))
        if k < 2:
            P.part("guard", turn_z([(-927.0, 46.8), (-918.0, 46.8)], n, X, Y), turn_z([(-930.0, 42.4), (-914.0, 42.4)], n, X, Y))
            for q in range(4):
                a = math.radians(45 + 90 * q)
                P.part("guard", tube([(X + r * math.cos(a), Y + r * math.sin(a), b) for r, b in ((44.4, -922.0), (35.0, -890.0))], 3.0, 4))
            P.part("latch", across([(h, [(-900.0, Y + 32.0), (-820.0, Y + 32.0), (-836.0, Y + 50.0), (-898.0, Y + 44.0)]) for h in (X - 9.0, X + 9.0)]))
            P.part("box", turn_z([(-300.0, 8.6), (-188.0, 8.6)], (8, 5)[k], X, Y - 43.0))
            P.part("cable", tube([(X - 38.0, Y - 4.0, -826.0), (X - 27.0, Y - 29.0, -690.0), (X - 27.0, Y - 29.0, -280.0)], 3.4, 4))
        o = round_poly([(-53.0, 19.0), (90.0, 19.0), (90.0, 234.0), (-53.0, 234.0)], [30, 26, 30, 30], (4, 2, 1, 1)[k])
        c = [along([(120.0, q), (170.0, q)]) for q in ([(4.0, 158.0), (36.0, 158.0), (36.0, 194.0), (4.0, 194.0)], [(X - 30.0, Y - 34.0), (X + 40.0, Y - 34.0), (X + 40.0, Y + 34.0), (X - 30.0, Y + 34.0)])]
        P.part("shield", along([(142.0, o), (147.0, o)]), *(c if k < 3 else []))
        if k < 2:
            P.part("shield", along([(146.0, [(-2.0, 152.0), (42.0, 152.0), (42.0, 200.0), (-2.0, 200.0)]), (151.6, [(-2.0, 152.0), (42.0, 152.0), (42.0, 200.0), (-2.0, 200.0)])]), c[0])
        P.part("grip", across([(h, [(-79.0, 85.0), (-111.0, 85.0), (-128.0, 0.0), (-96.0, -4.0)]) for h in (X - 12.0, X + 12.0)]))
        if k < 3:
            P.part("frame", across([(h, [(74.0, 85.0), (90.0, 85.0), (90.0, -4.0), (74.0, -4.0)]) for h in (X - 8.0, X + 8.0)]))
            P.part("frame", across([(h, [(90.0, 2.0), (90.0, -4.0), (-112.0, -4.0), (-112.0, 2.0)]) for h in (X - 8.0, X + 8.0)]))
            r = [(-226.0, Y - 30.0), (-258.0, Y - 162.0), (-270.0, Y - 174.0), (-284.0, Y - 164.0), (-318.0, Y - 30.0)]
            P.part("rest", across([(h, [(a + u, b + v) for (a, b), (u, v) in zip(r, _off(r, 2.0))] + [(a - u, b - v) for (a, b), (u, v) in list(zip(r, _off(r, 2.0)))[::-1]]) for h in (X - 13.0, X + 13.0)]))
        if k < 2:
            P.part("trigger", across([(h, [(-60.0, 86.0), (-34.0, 86.0), (-38.0, 58.0), (-32.0, 45.0), (-50.0, 56.0)]) for h in (X - 4.0, X + 4.0)]))
            P.part("sight", along([(a, [(4.0, 126.0), (34.0, 126.0), (34.0, 181.0), (4.0, 181.0)]) for a in (489.0, 493.0)]), *([along([(480.0, q), (500.0, q)]) for q in ([(9.0, 155.0), (28.0, 155.0), (28.0, 176.0), (9.0, 176.0)],)] if k == 0 else []))
            P.part("sight", along([(a, [(30.0, 128.0), (46.0, 128.0), (46.0, 146.0), (30.0, 146.0)]) for a in (484.0, 489.4)]))
            P.part("rest", tube([(X - 22.0, Y - 26.0, 470.0), (X - 22.0, Y - 66.0, 470.0), (X + 22.0, Y - 66.0, 470.0), (X + 22.0, Y - 26.0, 470.0)], 3.2, 4))
        P.part("rk", turn_z([(z - 86.0, 11.0), (z + 4.0, 12.0), (z + 42.0, 24.4), (z + 90.0, 23.8), (z + 152.0, 7.4), (z + 182.0, 4.0)] if k < 3 else [(z - 86.0, 11.0), (z + 60.0, 24.0), (z + 180.0, 5.0)], (16, 10, 7, 5)[k], x, y))
        P.part("rkfin", turn_z([(z - 115.0, 24.6), (z - 76.0, 24.6), (z - 62.0, 10.0)], (16, 10, 7, 5)[k], x, y), *([turn_z([(z - 118.0, 23.0), (z - 82.0, 23.0)], 16, x, y)] if k == 0 else []))
    else:
        P.part("body", turn_z([(T0, TR), (T1, TR)], n, 0.0, PY), *([turn_z([(T0 - 4.0, TI), (T0 + 30.0, TI)], n, 0.0, PY)] if k < 3 else []))
        b_ = .6 if k == 0 else 0
        if k < 3:
            P.part("lever", slab(across, Q_([(766, 656), (800, 687), (1200, 700), (1326, 707), (1822, 752), (1822, 890), (1350, 880), (1200, 826), (960, 770), (782, 706)] if k < 2 else [(766, 656), (1326, 707), (1822, 752), (1822, 890), (1350, 880), (960, 770)]), -10.0, 10.0, b_))
            P.part("frame", across([(h, Q_([(555, 848), (1300, 848), (1300, 906), (555, 906)])) for h in (-7.0, 7.0)]))
            f_ = [(-10.4, 26.0), (10.4, 26.0), (10.0, 147.0), (-10.0, 147.0)]
            P.part("leaf", along([(LEAF, f_), (LEAF + 2.0, f_)]), *([along([(LEAF - 5, q), (LEAF + 9, q)]) for q in ([(-5.4, a), (5.4, a), (5.4, b), (-5.4, b)] for a, b in WIN)] if k < 2 else []))
            for sx in (-1, 1): P.part("leaf", across([(sx * h, FLANGE if k == 0 else [FLANGE[q] for q in (0, 1, 3, 5, 7, 8)]) for h in (8.8, 10.7)]))
        if k == 0:
            P.part("lever", slab(across, Q_([(1212, 699), (1326, 707), (1352, 872), (1212, 828)]), -11.6, 11.6, .6)); P.part("frame", across([(h, Q_([(840, 830), (1120, 800), (1200, 812), (1200, 856), (840, 856)])) for h in (-5.2, 5.2)]))
            P.part("frame", turn_y([(PY + TR - 2.0, 3.6), (PY + TR + 5.0, 3.0)], 8, 0.0, T1 - 9.0))
            for a, b in ((PZ(1416), PYY(766)), HINGE): P.part("lever" if a < 200 else "leaf", turn_x([(-12.4, 3.4), (12.4, 3.4)], 8, a, b))
        q = [(245.0, 25.8), (241.0, 27.4), (223.4, 40.6), (221.0, 38.2), (97.4, 71.4), (95.6, 74.5), (93.0, 74.0), (91.6, 71.2), (71.0, 70.0), (70.4, 58.4), (49.6, 57.0), (1.6, 27.6), (0.0, 25.0)] if k < 2 else [(245.0, 26.4), (223.0, 40.0), (96.0, 73.6), (70.8, 70.0), (70.4, 58.4), (49.6, 57.0), (0.0, 26.6)] if k == 2 else [(245.0, 28.0), (95.0, 73.6), (71.0, 70.0), (0.0, 28.0)]
        P.part("head", turn_z([(z + NOSE - a, r) for a, r in q], (36, 22, 14, 9)[k], x, y))
    return P.text()


def build(level):
    import sculta as SC
    return [Part(n, v, f) for n, v, f in SC.load(str(_HERE / "work" / ("lau_%s%s.glb" % (VARIANT, "" if level < 0 else "_lod%d" % level))))]
