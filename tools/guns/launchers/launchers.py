"""launchers.py : the game's three anti-tank weapons, made again 2026-12-27. LAUNCH_VARIANT = bazooka | pschreck | pfaust.
Traced from photos on Wikimedia Commons: "Rocket Launcher, M9A1 AM.003558 (1)" (the game's bazooka has the M9's cone, coupling, wire rest and black grip),
"1668 / 1670 - Salzburg - Festung Hohensalzburg - Panzerschreck und Panzerfaust", "Bild 101I-671-7483-29" (shield), "Athens War Museum ... Panzerfaust 30 and 60", "Bazooka rocket".
Every launcher lies in the coordinates of its stock first-person model (x right, y up, z forward, mm), so the game's hands, sights and reload fit.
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
GAIN = {"bazooka": (1.01, 0.94), "pschreck": (0.65, 0.66), "pfaust": (0.6, 0.58)}[VARIANT]            # first person, carried: brings the painted part into the guide's range
TEXEL = {"bazooka": {"sight": 2.2, "grip": 1.25, "rk": .8, "bore": .35}, "pschreck": {"sight": 2.2, "shield": 1.15, "rk": .8, "bore": .35, "guard": .8}, "pfaust": {"leaf": 2.2, "lever": 1.4, "bore": .4, "tail": .5}}[VARIANT]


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

def pfaust(P):
    x, y = 0.0, PY
    pipe(P, "body", -374.0, 366.0, 28.6, 26.4, x, y, step=74.0)
    band(P, "body", 360.0, 378.0, 30.0, 26.4, x, y, b=1.4)
    band(P, "body", -378.0, -366.0, 29.8, 26.8, x, y, b=1.4)
    band(P, "body", -172.0, -169.0, 29.3, 27.4, x, y, b=.7)
    P.part("bore", turn_z([(-352.0, 26.6), (-350.0, 26.6)], 40, x, y))                                # paper cover at the back
    # saddle with the firing gear: strip welded on the tube, cover of folded sheet, firing tube behind it
    P.part("frame", slab(across, round_poly([(54.0, 24.0), (296.0, 24.0), (296.0, 30.0), (54.0, 30.0)], 1.5, 3), -13.0, 13.0, 1.2))
    P.part("frame", slab(across, round_poly([(60.0, 29.0), (246.0, 29.0), (246.0, 33.0), (200.0, 40.0), (170.0, 41.0), (60.0, 34.0)], 2.0, 3), -5.6, 5.6, .8))
    P.part("bolt", turn_z([(42.0, 5.2), (44.0, 6.2), (60.0, 6.2), (62.0, 5.2)], 24, 0.0, 32.4))
    P.part("bolt", turn_z([(33.0, 7.2), (34.4, 8.0), (43.0, 8.0), (44.4, 7.2)], 24, 0.0, 32.4))
    for z in (268.0, 284.0):
        for sx in (-1, 1):
            P.part("frame", slab(across, round_poly([(z - 7.0, 29.0), (z + 7.0, 29.0), (z + 5.0, 40.0), (z - 5.0, 40.0)], 3.0, 3), *sorted((sx * 9.6, sx * 12.4)), .5)) if z > 270 else None
    P.part("bolt", turn_x([(-14.6, 3.6), (-12.0, 3.6), (12.0, 3.6), (14.6, 3.6)], 18, 282.5, 34.0))
    # the lever: folded sheet, open below, pressed down to fire (`cock`)
    lev = [(74.0, 36.0), (74.0, 58.0), (82.0, 66.6), (252.0, 66.6), (259.0, 63.0), (254.0, 59.0), (184.0, 36.0)]
    P.part("lever", slab(across, round_poly(lev, [2, 6, 5, 3, 2, 3, 6], 4), -10.8, 10.8, 1.2), across([(-8.8, [(60.0, 20.0), (60.0, 57.0), (84.0, 64.4), (247.0, 64.4), (240.0, 58.0), (186.0, 20.0)]), (8.8, [(60.0, 20.0), (60.0, 57.0), (84.0, 64.4), (247.0, 64.4), (240.0, 58.0), (186.0, 20.0)])]))
    P.part("lever", turn_x([(-12.8, 4.0), (-12.0, 5.0), (12.0, 5.0), (12.8, 4.0)], 20, 88.0, 48.0))
    P.part("lever", tube([(-4.0, 67.0, 150.0), (-4.0, 67.0, 226.0)], 1.6, 8), )
    P.part("lever", tube([(4.0, 67.0, 150.0), (4.0, 67.0, 226.0)], 1.6, 8), )
    # the sight leaf, standing (`safety`): channel of sheet, three windows; the eye looks at y = 112.5, 5 mm above the middle one's lower edge as on the game's (12-28: on the edge itself the bar hid the target)
    z0, z1 = 268.0, 270.4
    face = round_poly([(-10.6, 30.0), (10.6, 30.0), (8.6, 146.0), (-8.6, 146.0)], [2, 2, 3, 3], 3)
    wins = [round_poly([(-4.6, a), (4.6, a), (4.6, b), (-4.6, b)], .8, 2) for a, b in ((127.5, 138.0), (107.5, 120.5), (89.5, 100.5))]
    P.part("leaf", slab(along, face, z0, z1, .4), *[along([(z0 - 5, q), (z1 + 5, q)]) for q in wins])
    for sx in (-1, 1):
        P.part("leaf", across([(sx * h, [(256.0, 27.0), (288.0, 27.0), (292.0, 38.0), (z1 + 1.0 + .0, 146.0), (z0 - 1.0, 146.0)]) for h in (9.0, 10.8)]) if False else along([(z0 + .3, [(sx * 8.4, 32.0), (sx * 10.6, 32.0), (sx * 8.6, 145.0), (sx * 7.0, 145.0)]), (285.0, [(sx * 8.4, 32.0), (sx * 10.6, 32.0), (sx * 10.2, 56.0), (sx * 8.2, 56.0)])]))
    head(P)


def head(P, n=72):
    """The 149 mm warhead: neck, long cone, two bands, blunt nose."""
    x, y, z = AMMO
    T = lambda prof, m=n: turn_z([(z + a, r) for a, r in prof], m, x, y)
    P.part("head", T([(-112.0, 28.6), (-111.0, 30.0), (-96.0, 30.0), (-94.0, 28.8)] + CA.smooth([(-90.0, 28.8), (-74.0, 33.6), (-30.0, 48.6), (12.0, 59.4), (28.0, 61.8)], 3) + [(29.0, 63.0), (31.0, 63.8), (38.0, 63.8), (40.0, 65.8), (42.0, 66.2), (62.0, 66.2), (64.0, 65.4), (65.0, 62.8), (78.0, 61.6), (80.0, 60.6)]
                        + [(134.0, 46.6), (150.0, 42.0)] + CA.smooth([(156.0, 39.6), (164.0, 33.6), (168.0, 25.0), (169.6, 14.0)], 3) + [(170.0, 5.0)]))
    P.part("tail", T([(-181.0, 9.0), (-180.0, 10.0), (-100.0, 10.0)], 24))


# --------------------------------------------------------------------------- paint

def paint(p, n, ids, names, AO, edge, noise):
    import sculta as SC
    import surf as SF
    noise = SF.par(noise)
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
        c = SF.metal(c, p * (1, 1, .7), n, AO, d, noise, ~is_("ring", "grip"), sheen=1.15, nicks=.7, wear=.72, halo=.72)
        k = is_("wound")                                                       # wire laid turn by turn, broken up by thick paint
        turn = np.sin(z[k] * 2 * math.pi / 1.45 + .8 * (noise(p[k], 60, 3) - .5)); keep = .35 + .65 * ss(.30, .62, noise(p[k], 34, 4))
        c[k] *= (1 + .30 * turn * keep)[:, None]
        rust(is_("body", "wound", "clamp", "collar", "box"), .69, .79, .5); rust(is_("rest", "guard", "latch"), .66, .76, .45, 46)
        for q, col, rr in (("grip", (30.0, 29.0, 30.0), .30), ("ring", (26.0, 26.0, 28.0), .55)):
            k = is_(q); b = np.array(col) * (.85 + .35 * noise(p[k], 70, 8))[:, None]; e = ss(1.0, .1, d[k] * 1e3) * ss(.35, .65, noise(p[k], 240, 9)); b = mix(b, np.array([92.0, 88.0, 82.0]) * np.ones((len(b), 1)), .5 * e)
            sc = SF.scratches(p[k], n[k], np.ones(len(b), bool), 200, 10, .003, .016, .00014); b = mix(b, np.array([84.0, 80.0, 76.0]) * np.ones((len(b), 1)), .5 * sc)
            c[k] = b * (.36 + .64 * AO[k])[:, None] + (SF._studio_spec(n[k], np.full(len(b), rr)) * 60.0 * AO[k])[:, None]
        k = is_("body"); ax = (BX, BY); yel = (190, 160, 60)
        for s, zc, w, h, a in (("LAUNCHER, ROCKET, 2.36-INCH, M9", 1020.0, 190.0, 7.5, 128.0), ("ORD. DEPT. U.S.  No. 118204", 1012.0, 150.0, 6.0, 148.0), ("LAUNCHER, ROCKET, 2.36-INCH, M9", 1020.0, 190.0, 7.5, 40.0)):
            tube_text(k, s, ax, zc, w, h, a, 28.6, yel, .72)
        k = is_("rk"); ax = AMMO[:2]
        for a in (150.0, 30.0):
            tube_text(k, "ROCKET, H.E., A.T.", ax, AMMO[2] + 44.0, 38.0, 6.0, a + 10, 23.2, yel); tube_text(k, "2.36-IN. M6A3", ax, AMMO[2] + 44.0, 36.0, 6.0, a - 10, 23.2, yel)
        q = is_("rk") & (z > AMMO[2] + 66.0) & (z < AMMO[2] + 72.0); c[q] = mix(c[q], ink(q, yel), np.full(int(q.sum()), .8))
    else:
        yellow, green = (132, 116, 74), (76, 82, 56)
        fire = VARIANT == "pfaust"
        for q in set(names):
            c[is_(q)] = yellow
        for q, w in {"bolt": (106, 100, 84), "bore": (34, 33, 31), "grip": (46, 38, 32), "cable": (112, 100, 66), "rk": (86, 90, 68), "rkfin": (82, 86, 68), "rkcap": (110, 108, 100), "trigger": (96, 90, 74), "tail": (120, 92, 58), "sight": (120, 106, 70), "leaf": (124, 110, 72), "lever": (128, 112, 72)}.items():
            c[is_(q)] = w
        spray = ~is_("leaf", "sight", "grip", "bore", "rk", "rkfin", "rkcap", "tail", "bolt", "trigger")                      # green sprayed thinly over the dark yellow
        q = p[spray] + .03 * (np.stack([noise(p[spray], 12, 20 + j) for j in range(3)], -1) - .5)
        g = ss(.52, .66, .75 * noise(q * (1, 1, .55), 11 if fire else 8, 24) + .25 * noise(q, 44, 25)) * (.60 if fire else .72)
        c[spray] = mix(c[spray], np.array(green, float) * np.ones((len(q), 1)), g)
        c = SF.metal(c, p * (1, 1, .7), n, AO, d, noise, ~is_("grip", "tail"), sheen=1.1, nicks=.7, wear=.72, halo=.72)
        rust(spray, .67, .77, .55, 50); rust(is_("lever", "frame", "latch", "guard"), .64, .75, .4, 56)
        k = is_("tail"); c[k] = np.array([128.0, 98.0, 62.0]) * (.7 + .5 * noise(p[k] * (1, 1, .1), 500, 30))[:, None] * (.4 + .6 * AO[k])[:, None]
        k = is_("grip")
        if k.any():
            dk = SF.edges(str(_HERE), [type("P", (), {"v": v, "f": t})() for q, v, t in P_ if q == "grip"], p[k], deg=30, reach=0.0014)
            w = SF.walnut(p[k], n[k], AO[k], dk, noise, (0.0, .94, .34), (.02, -.02), 31) * np.array([.86, .78, .74]); c[k] = SF.used_wood(w, p[k], n[k], AO[k], dk, noise, 35, steel=p[is_("frame")][::9], used=.8)
        red, black, white = (138, 40, 30), (34, 32, 28), (196, 190, 170)
        if fire:
            k, ax = is_("body"), (0.0, PY)
            for a in (138.0, 42.0):
                b = np.arctan2(y[k] - ax[1], x[k] - ax[0]); s_ = 1 if a > 90 else -1
                tube_text(k, "Vorsicht!  Starker Feuerstrahl!", ax, -96.0, 226.0, 13.0, a, 28.6, red, .85); tube_text(k, "<<<<", ax, -290.0, 70.0, 13.0, a, 28.6, red, .8) if a < 90 else tube_text(k, ">>>>", ax, -290.0, 70.0, 13.0, a, 28.6, red, .8)
            k = is_("head"); hx = AMMO[:2]; r = np.hypot(x - hx[0], y - hx[1])
            # paper label on the cone: how to use it
            u = (AMMO[2] + 14.0 - z) / 62.0; a = np.degrees(np.arctan2(y - hx[1], x - hx[0])); v = (a - 112.0) / 46.0
            m = k & (u > 0) & (u < 1) & (v > 0) & (v < 1); torn = noise(p, 120, 60) > .24; m &= torn
            c[m] = ink(m, (176, 166, 132)) * (.8 + .3 * noise(p[m], 150, 61))[:, None]
            for s, v0, h, w in (("PANZERFAUST 60 m", .17, .20, .86), ("1. Visier aufrichten", .42, .11, .80), ("2. Sicherung entsichern", .58, .11, .88), ("3. Zielen   4. Abziehen", .74, .11, .88), ("Achtung Feuerstrahl!", .90, .12, .78)):
                uu, vv = (u[m] - (1 - w) / 2) / w, (v[m] - v0 + h / 2) / h; t = (uu > 0) & (uu < 1) & (vv > 0) & (vv < 1)
                if t.any():
                    i = np.where(m)[0][t]; c[i] = mix(c[i], ink(i, red if "Acht" in s or "PANZ" in s else black), SF.stamp(s, uu[t], vv[t], 62.0 * w / (46.0 / 57.3 * 50.0 * h)) * .85)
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
        P.part("body", turn_z([(-378.0, 29.8), (-366.0, 29.8), (-364.0, 28.6), (358.0, 28.6), (360.0, 30.0), (378.0, 30.0)] if k == 0 else [(-378.0, 29.0), (378.0, 29.0)], n, 0.0, PY), turn_z([(-382.0, 26.6), (-350.0, 26.6)], n, 0.0, PY))
        if k < 3:
            P.part("frame", across([(h, [(54.0, 22.0), (296.0, 22.0), (296.0, 30.0), (54.0, 30.0)]) for h in (-13.0, 13.0)]))
            P.part("lever", across([(h, [(74.0, 30.0), (74.0, 60.0), (84.0, 66.6), (256.0, 66.0), (256.0, 60.0), (184.0, 36.0), (180.0, 30.0)]) for h in (-10.8, 10.8)]))
            w = [along([(255.0, q), (300.0, q)]) for q in ([(-4.6, 127.5), (4.6, 127.5), (4.6, 138.0), (-4.6, 138.0)], [(-4.6, 107.5), (4.6, 107.5), (4.6, 120.5), (-4.6, 120.5)], [(-4.6, 89.5), (4.6, 89.5), (4.6, 100.5), (-4.6, 100.5)])]
            P.part("leaf", along([(268.0, [(-10.6, 28.0), (10.6, 28.0), (8.6, 146.0), (-8.6, 146.0)]), (271.0, [(-10.6, 28.0), (10.6, 28.0), (8.6, 146.0), (-8.6, 146.0)])]), *(w if k == 0 else []))
        if k < 2:
            P.part("bolt", turn_z([(33.0, 7.6), (44.0, 7.6), (45.0, 6.2), (60.0, 6.2)], (10, 6)[k], 0.0, 32.4))
        P.part("head", turn_z([(z + a, r) for a, r in ([(-112.0, 30.0), (-94.0, 28.8), (-74.0, 33.6), (-30.0, 48.6), (28.0, 62.4), (39.0, 65.4), (63.0, 65.8), (78.0, 61.6), (150.0, 42.0), (166.0, 30.0), (170.0, 10.0)] if k < 2 else [(-112.0, 29.4), (-88.0, 29.4), (28.0, 63.4), (64.0, 65.4), (150.0, 42.0), (169.0, 24.0)])], (30, 18, 12, 8)[k], x, y))
    return P.text()


def build(level):
    import sculta as SC
    return [Part(n, v, f) for n, v, f in SC.load(str(_HERE / "work" / ("lau_%s%s.glb" % (VARIANT, "" if level < 0 else "_lod%d" % level))))]
