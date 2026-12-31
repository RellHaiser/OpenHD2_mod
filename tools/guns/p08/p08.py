"""p08.py : WW2 Mauser Parabellum P08 (Luger 9mm) + Silenced P08 built with Sculta for HD2
(A1 stock replacements for w_parafpv.4ds / w_para.4ds and w_parasil_fpv.4ds / w_parasil.4ds).

Calibrated to Luger_P08__6971793777_.jpg (1920x1275, muzzle left)
and matched 1:1 to stock w_parafpv.4ds & #FPVParab*.5DS 3-piece toggle-lock pivots.

Set environment variable P08_SILENCED=1 (or pass silenced=True) to build the silenced variant.
"""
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

import config
import shapes as SH

SILENCED = os.environ.get("P08_SILENCED", "0") == "1"

# Baker settings (read by tools/bake.py)
WEIGHTED = True
UVANGLE = 66
UVMARGIN = 0.0016
GAIN = (1.0, 1.22)                  # share of the painted brightness, first person and carried: the guide wants 0.12-0.20 and 0.17-0.22
UVPACK = "ADD"                  # "FRACTION" searches for minutes on some meshes
TEXEL = {"rsight": 1.8, "fsight": 1.5, "link2": 1.3, "knob": 1.25, "tsafe": 1.3, "recv": 1.15, "mag": .6, "magbtn": .8, "barrel": .85, "supp": .85}   # share of the texture in first person
WORLD_LODS = 4
FLAT = ("core",)
FLATCOL = (12, 12, 13)

FRAMES = {
    "fpv": (
        (lambda p, n: (np.array(p, float), np.array(n, float))),
        {
            "fpv_weapon": None,
            "gunlock": ["breech", "extr"],
            "gunlock01": ["link1"],
            "gunlock02": ["link2", "knob", "rsight"],
            "cock": ["trigger"],
            "magazine": ["mag", "magbtn", "follow", "round"],
        },
    ),
    "world": (
        (lambda p, n: (np.array(p, float), np.array(n, float))),
        {"w_parasil" if SILENCED else "w_para": None},
    ),
}

# --------------------------------------------------------------------------- Photo pixel -> mm mapping
# Luger_P08__6971793777_.jpg (1920x1275): muzzle px=156 -> z=+115.3 mm, rear px=1618 -> z=-115.3 mm
# Bore centerline py=332.5 -> y=+54.0 mm; stock P08 centerline x = +1.3 mm!
X_MUZZ_PX = 156.0
K_MM = 230.6 / (1618.0 - 156.0)   # 0.157729 mm/px
Z_MUZZ_MM = 115.3
Y_BORE_PX = 332.5
BORE_Y = 54.0
XC = 1.3                          # Stock w_parafpv.4ds & #FPVParab*.5DS centerline X (mm)


def G3(px, py):
    """Photo pixel (px, py) -> (z_mm, y_mm) in game axes."""
    return (Z_MUZZ_MM - (px - X_MUZZ_PX) * K_MM, BORE_Y - (py - Y_BORE_PX) * K_MM)


def ZP(px):
    return Z_MUZZ_MM - (px - X_MUZZ_PX) * K_MM


def YP(py):
    return BORE_Y - (py - Y_BORE_PX) * K_MM


# --------------------------------------------------------------------------- Sculta-Pipe helpers

def rnd(q, n=3):
    p = [np.array(G3(u[0], u[1])) for u in q]
    o = []
    for i, u_ in enumerate(q):
        r = u_[2] if len(u_) > 2 else 0.0
        c = p[i]
        if not r:
            o.append(tuple(c))
            continue
        u, v = p[i - 1] - c, p[(i + 1) % len(p)] - c
        lu, lv = np.linalg.norm(u), np.linalg.norm(v)
        u /= lu; v /= lv
        h = math.acos(np.clip(u @ v, -1.0, 1.0)) / 2.0
        d = min(r / math.tan(h), lu * 0.46, lv * 0.46)
        r = d * math.tan(h)
        m = c + (u + v) / np.linalg.norm(u + v) * r / math.sin(h)
        a0, a1 = c + u * d - m, c + v * d - m
        t0 = math.atan2(a0[1], a0[0])
        dt = (math.atan2(a1[1], a1[0]) - t0 + math.pi) % (2 * math.pi) - math.pi
        o += [(m[0] + r * math.cos(t0 + dt * k / n), m[1] + r * math.sin(t0 + dt * k / n)) for k in range(n + 1)]
    return o


def ccw(p):
    p = [tuple(q) for q in p]
    area = sum(p[i - 1][0] * p[i][1] - p[i][0] * p[i - 1][1] for i in range(len(p)))
    return p if area > 0 else p[::-1]


def rg(h, p):
    return "(%.4f,[%s])" % (h, ",".join("(%.4f,%.4f)" % q for q in ccw(p)))


ACR = " | rot(90,0,0)"
ALG = " | rot(90,0,90)"


def across(R):
    return "loft([%s])" % ",".join(rg(h, p) for h, p in sorted(R, key=lambda r: r[0])) + ACR


def along(R):
    return "loft([%s])" % ",".join(rg(z, [(-x, y) for x, y in p]) for z, p in sorted(R, key=lambda r: r[0])) + ALG


def body(q, x0, x1, b=0.40, n=3, m=1, b0=None, px=True):
    """Side outline extruded from (XC+x0) to (XC+x1) in game X with chamfered edges."""
    p = rnd(q, n) if px else q
    b0 = b if b0 is None else b0
    A = [i * math.pi / 2.0 / m for i in range(m + 1)]
    f = lambda t, k: (k * (1.0 - math.cos(t)), k * (1.0 - math.sin(t)))
    L = [(XC + x0 + f(t, b0)[0], SH.inset(p, f(t, b0)[1])) for t in A] if b0 else [(XC + x0, p)]
    R = [(XC + x1 - f(t, b)[0], SH.inset(p, f(t, b)[1])) for t in A] if b else [(XC + x1, p)]
    return across(L + R)


def circ(u, v, r, n=24, o=0.5):
    return [(u + r * math.cos((j + o) * 2 * math.pi / n), v + r * math.sin((j + o) * 2 * math.pi / n)) for j in range(n)]


def turn(y, prof, n=28, cx=XC):
    """Turned revolution along game Z axis centered at (cx, y)."""
    return along([(z, circ(cx, y, r, n)) for z, r in prof])


def pin_(px, py, prof, n=18):
    """Turned pin across game X axis: prof = [(dx_from_XC, r_mm)]."""
    z, y = G3(px, py)
    return across([(XC + x, circ(z, y, r, n)) for x, r in prof])


def slot_x(px, py, deg, w, l, x0, x1):
    z, y = G3(px, py)
    return "box(%.3f,%.3f,%.3f) | rot(0,%.2f,0) | move(%.3f,%.3f,%.3f)" % (
        l, abs(x1 - x0), w, -deg, z, -(XC + (x0 + x1) / 2.0), y
    )


# --------------------------------------------------------------------------- outlines traced from the photo (2026-12-27)

def curve(q, k=4):
    """Smooth line through photo points (Catmull-Rom), k steps between two."""
    q = [np.array(u, float) for u in q]
    e = [2 * q[0] - q[1]] + q + [2 * q[-1] - q[-2]]
    o = []
    for a, b, c, d in zip(e, e[1:], e[2:], e[3:]):
        for j in range(k):
            t = j / k
            o.append(tuple(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)))
    return o + [tuple(q[-1])]


# The underside of the ear is 5-8 mm higher than on the photo: the game's hand stands up to y = 36.1 mm there, and the web of the thumb went into the frame
EAR = [(1384, 353), (1416, 348), (1443, 330), (1461, 300), (1476, 266), (1494, 244), (1522, 232), (1556, 229), (1587, 238), (1605, 258), (1612, 290), (1612, 346), (1606, 382), (1590, 409), (1562, 427), (1522, 437), (1482, 439), (1458, 447)]
STRAP = [(1452, 545), (1448, 590), (1460, 640), (1488, 705), (1530, 777), (1585, 853), (1634, 915)]                                   # back
FRONT = [(1384, 1108), (1358, 1048), (1324, 960), (1274, 870), (1206, 775), (1152, 702), (1108, 664), (1056, 646), (1010, 640)]        # front strap, upwards
PANEL_B = [(1376, 446), (1398, 466), (1420, 504), (1436, 548), (1443, 592), (1455, 640), (1483, 705), (1525, 778), (1578, 853), (1626, 918), (1640, 975), (1642, 1036)]
NOTCH = [(1578, 1040), (1574, 1008), (1556, 982), (1526, 972), (1494, 981), (1472, 1005), (1468, 1040), (1470, 1070), (1452, 1098), (1424, 1112)]
PANEL_F = [(1400, 1104), (1372, 1044), (1338, 958), (1288, 868), (1220, 773), (1164, 700), (1126, 662), (1108, 636), (1110, 602), (1106, 572), (1090, 548), (1062, 529), (1032, 514), (1012, 494), (1006, 470)]


def frame_outlines(k=4):
    upper = [(706, 353)] + curve(EAR, k) + [(1440, 448), (1044, 448)] + curve([(1020, 454), (1002, 466), (990, 475)], max(k - 2, 1)) + [(806, 474)] + curve([(800, 500), (770, 503), (738, 499), (716, 486), (707, 466)], max(k - 2, 1))
    grip = [(1004, 455), (1440, 436), (1464, 436)] + curve([(1460, 462), (1453, 500)] + STRAP, k) + [(1650, 960), (1652, 1056), (1620, 1086), (1592, 1120), (1500, 1150)] + curve([(1450, 1152), (1410, 1140)], max(k // 2, 1)) + curve(FRONT, k) + [(1016, 590), (1014, 540)]
    return upper, grip


def panel_outline(k=4):
    return curve(PANEL_B, k) + curve(NOTCH, k) + curve(PANEL_F, k) + [(1024, 451), (1044, 446)]


# --------------------------------------------------------------------------- Sculta FPV script

def script(silenced=None):
    if silenced is None:
        silenced = SILENCED
    T = ['units("mm")']
    N = {}

    def tmp(e):
        N["_"] = N.get("_", 0) + 1
        T.append("_t%d = %s" % (N["_"], e))
        return "_t%d" % N["_"]

    def part(name, e, *cuts):
        N[name] = N.get(name, 0) + 1
        b_ = tmp(e)
        T.append("%s_%d = %s" % (name, N[name], b_) + "".join(" | cut(%s)" % tmp(c) for c in cuts))

    # =========================================================================
    # 1. TAPERED 4-INCH 9mm BARREL + MUZZLE BAND + FRONT SIGHT (+ optional Suppressor!)
    # =========================================================================
    brl_prof = [
        (ZP(705), 11.4),     # barrel extension throat into receiver
        (ZP(688), 11.4),
        (ZP(662), 9.6),      # smooth radiused shoulder
        (ZP(636), 8.25),     # rear barrel OD (16.5 mm)
        (ZP(266), 7.25),     # graceful Luger taper down to 14.5 mm!
        (ZP(258), 8.15),     # front sight band step
        (ZP(160), 8.15),     # muzzle collar
        (ZP(156), 7.55),     # crowned muzzle face
    ]
    c_bore = turn(BORE_Y, [(ZP(520), 4.55), (ZP(164), 4.55), (ZP(152), 5.10)], 24)
    part("barrel", turn(BORE_Y, brl_prof, 32), c_bore)
    part("core", turn(BORE_Y, [(ZP(530), 4.7), (ZP(460), 4.7)], 16))

    # Front sight ramp & dovetailed triangular blade (px=164..260, top py=222 -> y=+71.4 mm)
    if not silenced:
        part("fsight", body([(166, 286), (174, 245, 1.5), (192, 224, 1.2), (212, 224, 1.2), (252, 266, 2.0), (260, 286)], -3.4, 3.4, 0.45, m=2))
        part("fsight", body([(186, 250), (196, 218, 0.8), (210, 218, 0.8), (236, 252)], -1.1, 1.1, 0.22))
    else:
        # Silenced P08 suppressor (matches stock w_parasil_fpv.4ds z=+112..+238 mm, OD 31.6 mm!)
        # Stepped rear locking nut + main tube + front endcap with recessed 9mm aperture & spanner holes
        z_s0 = ZP(245)       # +101.3 mm (slips over muzzle band!)
        z_s1 = 237.5         # +237.5 mm (matches stock w_parasil_fpv.4ds +237.3 mm!)
        sup_prof = [
            (z_s0, 10.6), (z_s0 + 2.0, 13.8), (z_s0 + 11.0, 13.8),
            (z_s0 + 13.0, 15.8), (z_s1 - 4.0, 15.8), (z_s1 - 1.5, 15.1), (z_s1, 14.2),
        ]
        c_sup_bore = turn(BORE_Y, [(z_s1 - 24.0, 4.8), (z_s1 - 3.0, 4.8), (z_s1 + 2.0, 6.4)], 24)
        # Front endcap spanner-wrench pin holes (left & right of exit bore)
        c_span1 = along([(z_s1 - 3.5, circ(XC - 9.8, BORE_Y, 1.4, 12)), (z_s1 + 2.0, circ(XC - 9.8, BORE_Y, 1.4, 12))])
        c_span2 = along([(z_s1 - 3.5, circ(XC + 9.8, BORE_Y, 1.4, 12)), (z_s1 + 2.0, circ(XC + 9.8, BORE_Y, 1.4, 12))])
        part("supp", turn(BORE_Y, sup_prof, 36), c_sup_bore, c_span1, c_span2)
        part("core", turn(BORE_Y, [(z_s1 - 26.0, 5.0), (z_s1 - 20.0, 5.0)], 14))
        # Suppressor-height blade front sight on front collar so sights remain usable!
        part("fsight", body([(z_s1 - 16.0, BORE_Y + 14.8), (z_s1 - 10.0, 72.6), (z_s1 - 5.0, 72.6), (z_s1 - 2.0, BORE_Y + 14.8)], -1.1, 1.1, 0.25, px=False))

    # =========================================================================
    # 2. UPPER RECEIVER / BARREL EXTENSION & PARALLEL FORKS (fpv_weapon)
    # =========================================================================
    # Chamber ring (octagonal/rounded top with flat date deck at px=685..875, py=258 -> y=+65.8 mm)
    def ch_sec(sh=0.0):
        w = 12.6 - sh
        yt = YP(258) - sh
        yb = YP(404) + sh
        return [
            (XC + w, yb), (XC + w, YP(305)), (XC + 9.6 - sh, YP(270)), (XC + 6.4 - sh, yt),
            (XC - 6.4 + sh, yt), (XC - 9.6 + sh, YP(270)), (XC - w, YP(305)), (XC - w, yb),
        ]

    part("recv", along([
        (ZP(876), ch_sec(0.0)), (ZP(696), ch_sec(0.0)), (ZP(690), ch_sec(0.55)),
    ]), turn(BORE_Y, [(ZP(885), 7.8), (ZP(680), 7.8)], 20))

    # Two parallel rear receiver forks (left & right walls cradling the toggle-lock, with iconic curved rear ears!)
    FORK_PROF = [(864, 272, 2.0), (1286, 272), (1300, 296), (1470, 296), (1470, 386), (864, 386)]
    part("recv", body(FORK_PROF, -12.0, -7.8, 0.55, m=2), body([(1048, 306), (1290, 306), (1290, 345), (1048, 345)], -16, -11.2, 0))
    part("recv", body(FORK_PROF, 7.8, 12.0, 0.55, m=2))
    # Rear bridge connecting the two forks behind the rear toggle axle (px=1558..1612, py=250..375)
    part("recv", body([(1558, 250), (1606, 258, 3.0), (1606, 355, 3.0), (1558, 378)], -12.0, 12.0, 0.55))
    # Rear toggle axle pin visible on both sides of the ears (px=1518, py=296 -> z=-99.4, y=+59.8)
    for s in (-1, 1):
        part("pin", pin_(1518, 296, [(s * 11.5, 3.6), (s * 13.0, 3.6), (s * 13.4, 3.0)], 18))

    # =========================================================================
    # 3. LOWER GRIP FRAME, TRIGGER GUARD, SIDEPLATE, CONTROLS & TAPERED WALNUT GRIPS
    # =========================================================================
    UPPER_FR, GRIP_FR = frame_outlines()
    c_magwell = body([(1130, 615), (1375, 615), (1595, 1170), (1390, 1180)], -7.2, 7.2, 0.0)
    c_top_cav = body([(868, 200), (1440, 200), (1440, 430), (868, 430)], -7.9, 7.9, 0.0)
    c_ears = body([(1430, 200), (1580, 200), (1590, 330), (1560, 378), (1430, 378)], -7.9, 7.9, 0.0)
    fr_u = "%s | add(%s)" % (tmp(body(UPPER_FR, -11.5, 11.5, 0.75, m=2)), tmp(body(GRIP_FR, -9.2, 9.2, 0.95, m=3)))
    # the strap is slimmer on the left under the ear, where the base of the thumb lies over it
    c_thumb = body([(1392, 454), (1500, 454), (1500, 552), (1428, 552)], -10.4, -5.9, 0.0)
    part("frame", fr_u, c_magwell, c_top_cav, c_ears, c_thumb)
    # raised rim of the ear, left and right, around the recess for the safety
    rim = curve(EAR, 4) + [(1384, 447)]
    c_rec = body([(1402, 446, 3.0), (1404, 392, 5.0), (1444, 366, 6.0), (1478, 330, 6.0), (1494, 276, 5.0), (1520, 254, 4.0), (1566, 252, 5.0), (1588, 276, 4.0), (1588, 372, 6.0), (1546, 412, 6.0), (1470, 424, 4.0), (1404, 430, 1.0)], -14.0, -11.55, 0.0, n=4)
    part("frame", body(rim, -12.9, -7.9, 0.55, m=2), c_rec)
    part("frame", body(rim, 7.9, 12.9, 0.55, m=2))

    # round trigger guard, a thin strap
    ro = 109 * K_MM
    part("frame", pin_(906, 560, [(-5.4, ro - 1.0), (-5.0, ro - .35), (-4.3, ro), (4.3, ro), (5.0, ro - .35), (5.4, ro - 1.0)], 44), pin_(906, 560, [(-9, 96.5 * K_MM), (9, 96.5 * K_MM)], 40))

    # Shoulder-stock lug on rear lower backstrap (px=1612..1666, py=880..1040)
    part("frame", body([(1610, 880), (1650, 904, 1.5), (1673, 938, 2.5), (1677, 1052, 1.2), (1658, 1062, 1.0), (1640, 1040), (1600, 1040)], -6.2, 6.2, 0.65), body([(1644, 920), (1655, 930), (1660, 1070), (1649, 1070)], -9, 9, 0))
    # Rear lanyard loop at rear of frame heel (px=1586, py=422)
    lany = [
        (-3.8, 402, 1588), (-4.4, 408, 1608), (-3.2, 422, 1619), (0.0, 428, 1621),
        (3.2, 422, 1619), (4.4, 408, 1608), (3.8, 402, 1588),
    ]
    T.append("frame_9 = tube([%s],r=1.15,segs=8)" % ",".join(
        "(%.3f,%.3f,%.3f)" % (G3(p_, v)[0], -(XC + x), G3(p_, v)[1]) for x, v, p_ in lany
    ))

    # Left-side Sideplate (iconic rectangular raised cover plate px=856..1042, py=288..444)
    part("splate", body([(868, 291, 1.0), (1052, 289, 1.0), (1052, 445, 1.0), (868, 445, 1.0)], -13.7, -11.0, 0.55, m=2))
    part("splate", body([(869, 312, 2.0), (886, 293, 2.0), (928, 293, 1.0), (912, 334, 4.0), (912, 402, 4.0), (928, 441, 1.0), (886, 441, 2.0), (869, 422, 2.0)], -15.0, -12.8, 0.6, m=2, n=4))

    # takedown lever with its round chequered head, magazine catch, safety
    part("tdlev", pin_(830, 436, [(-11.0, 4.7), (-15.0, 4.7), (-15.5, 4.2)], 24))
    part("tdlev", body([(724, 428, 2.0), (838, 426, 1.0), (838, 467, 1.0), (724, 467, 2.0)], -13.4, -11.0, 0.5, m=2))
    part("pin", pin_(1070, 584, [(-8.5, 5.4), (-11.6, 5.4), (-12.4, 4.7), (-12.7, 3.4)], 26))
    part("tsafe", body([(1456, 344, 1.0), (1490, 366, 1.0), (1440, 444, 2.6), (1422, 459, 3.0), (1398, 452, 3.0), (1394, 430, 2.6)], -14.6, -11.2, 0.6, m=2, n=4))
    part("tsafe", body([(1462, 344, 1.2), (1493, 306, 1.6), (1527, 329, 1.6), (1500, 374, 1.2)], -16.8, -12.6, 0.6, m=2),
         *[body([(1462 + k * 9 + 4, 346 + k * 6.2 - 6), (1462 + k * 9 + 7.4, 346 + k * 6.2 - 4), (1500 + k * 9, 296 + k * 6), (1496.6 + k * 9, 294 + k * 6)], -18.0, -16.3, 0.0) for k in (0, 1, 2, 3)])

    # Right-side leaf ejector spring lying neatly in receiver groove (px=1060..1330, py=334)
    part("pin", body([(1062, 326, 0.8), (1325, 326, 0.8), (1325, 344, 0.8), (1062, 344, 0.8)], 11.4, 13.0, 0.35))

    # Checkered Walnut Grip Panels (tapered slim to match stock w_paraFPV.4ds & FPV_hands right thumb/fingers!)
    # Slim +-10.8 mm on left/right so the right thumb & fingertips wrap cleanly with ZERO pass-through!
    gsc = (1525, 1025)
    for s in (-1, 1):
        w_out = 11.6 if s > 0 else 10.9
        x_in, x_out = (8.7, w_out) if s > 0 else (-w_out, -8.3)
        part("grip", body(panel_outline(), x_in, x_out, 2.2, m=4))
        part("screw", pin_(gsc[0], gsc[1], [(s * 8.6, 5.5), (s * 10.3, 5.5), (s * 10.9, 4.8), (s * 11.2, 3.2)], 24),
             slot_x(gsc[0], gsc[1], -20 * s, 0.9, 13.0, s * 10.2, s * 12.6))

    # =========================================================================
    # 4. 3-PIECE ARTICULATED TOGGLE-LOCK (exact #FPVParabShot.5DS hinge kinematics!)
    #    - gunlock   (breechblock)        : z=-32.6..+4.8 (slides straight back -49.4 mm)
    #    - gunlock01 (front toggle link)  : pivot z=-32.6, y=+62.2 -> central pin z=-72.3 (pitches +60 deg UP!)
    #    - gunlock02 (rear toggle + knobs): pivot z=-99.4, y=+59.8 -> central pin z=-72.3 (swings -90 deg UP!)
    # =========================================================================
    # --- 4a. Breechblock (`gunlock`, px=866..1096, z=+3.3..-33.0 mm)
    BR_PROF = [
        (866, 286, 1.0), (966, 286, 1.5), (1002, 240, 2.5), (1076, 240, 2.0),
        (1098, 258, 1.5), (1098, 344, 1.5), (866, 344, 1.0),
    ]
    part("breech", body(BR_PROF, -7.5, 7.5, 0.45))
    # Iconic top loaded-chamber extractor bar sticking up along centerline of breechblock!
    part("extr", body([(878, 272, 0.6), (978, 272, 0.8), (1008, 232, 1.2), (1062, 232, 1.0), (1068, 305), (878, 305)], -2.4, 2.4, 0.30))

    # --- 4b. Front Toggle Link (`gunlock01`, px=1086..1356, z=-31.4..-74.0 mm)
    # Pivoted at front pin px=1094 (z=-32.6), extending back to central toggle-knob hinge pin px=1348 (z=-72.7)!
    L1_PROF = [
        (1086, 248, 1.5), (1348, 248, 1.5), (1358, 274, 2.0), (1346, 304, 1.5), (1086, 304, 1.5),
    ]
    part("link1", body(L1_PROF, -7.5, 7.5, 0.50))
    # Front hinge pin boss
    part("link1", pin_(1094, 280, [(-7.7, 2.6), (7.7, 2.6)], 16))

    # --- 4c. Rear Toggle Link + Iconic Checkered Dish Knobs + V-Notch Rear Sight (`gunlock02`, px=1342..1575)
    # Pivoted at rear receiver axle px=1518 (z=-99.4, y=+59.8)!
    L2_PROF = [
        (1344, 252, 1.5), (1446, 252, 2.0), (1492, 236, 3.0), (1564, 236, 2.0),
        (1576, 268, 2.0), (1566, 322, 2.0), (1502, 326, 2.5), (1450, 304, 2.0), (1344, 304, 1.5),
    ]
    part("link2", body(L2_PROF, -7.5, 7.5, 0.55))

    # Two iconic Luger circular dish-checkered Toggle Knobs at px=1350, py=274 (x = XC +- 18.8 mm!)
    # Sculpted with stepped knurled outer rim + deep concave finger dish in the center!
    for s in (-1, 1):
        knob_prof = [(s * 7.2, 7.6), (s * 10.2, 8.4), (s * 11.6, 9.9), (s * 17.9, 9.9), (s * 18.8, 9.2)]
        # Concave thumb dish cut into the outer face of each knob!
        c_dish = pin_(1350, 274, [(s * 20.5, 5.4), (s * 18.0, 4.0), (s * 15.0, 3.3)], 26)
        part("knob", pin_(1350, 274, knob_prof, 32), c_dish)
    # Central connecting axle pin visible inside the dishes
    part("knob", pin_(1350, 274, [(-15.4, 3.2), (15.4, 3.2)], 18))

    # Integral Luger V-notch Rear Sight on top-back of gunlock02 (px=1534..1568, top py=212 -> y=+73.0 mm)
    rs_b = body([(1534, 240), (1546, 212, 0.6), (1560, 212, 0.6), (1570, 240)], -5.8, 5.8, 0.35)
    # Crisp V-notch cut along centerline (45-deg rotated box!)
    c_vnotch = "box(14.0,3.2,3.2) | rot(45,0,0) | move(%.3f,%.3f,%.3f)" % (ZP(1552), -XC, YP(212) + 0.5)
    part("rsight", rs_b, c_vnotch)

    # =========================================================================
    # 5. CURVED CRESCENT TRIGGER (`cock`, px=906..996, py=450..638)
    # =========================================================================
    TRIG_PROF = [
        (930, 444, 1.5), (962, 444, 1.5), (986, 496, 4.0), (988, 558, 5.0),
        (962, 608, 4.0), (918, 636, 1.5), (906, 628, 1.2),
        (944, 594, 5.0), (962, 548, 5.0), (956, 502, 4.0), (930, 474, 2.0),
    ]
    part("trigger", body(TRIG_PROF, -3.2, 3.2, 0.70, m=2))

    # =========================================================================
    # 6. 8-ROUND 9mm LUGER MAGAZINE (`magazine`) — with iconic aluminum floor button!
    # =========================================================================
    MAG_BODY = [
        (1148, 535, 1.0), (1326, 535, 1.0),
        (1588, 1085, 1.0), (1412, 1110, 1.0),
    ]
    c_mtop = body([(1150, 495), (1324, 495), (1324, 565), (1150, 565)], -4.4, 4.4, 0.0)
    part("mag", body(MAG_BODY, -6.2, 6.2, 0.90, m=2), c_mtop)
    # Iconic round brushed-aluminum Luger magazine floorplate button (px=1538, py=1122, OD 18.6 mm!)
    for s in (-1, 1):
        part("magbtn", pin_(1550, 1124, [(s * 5.0, 5.6), (s * 8.4, 5.6), (s * 9.0, 7.0), (s * 12.0, 7.6), (s * 12.9, 7.5), (s * 13.2, 7.0)], 32), pin_(1550, 1124, [(s * 14.0, 6.4), (s * 12.7, 5.2), (s * 12.3, 2.0)], 28))
    part("magbtn", body([(1435, 1082, 1.0), (1586, 1068, 1.0), (1606, 1118, 2.0), (1480, 1142, 2.0)], -6.8, 6.8, 0.80))
    # Follower & top 9x19mm Parabellum brass cartridge!
    part("follow", body([(1164, 565), (1310, 565), (1310, 588), (1164, 588)], -4.2, 4.2, 0.3))
    z_rd, y_rd = G3(1238, 546)
    part("round", turn(y_rd, [
        (z_rd - 13.5, 4.95), (z_rd - 12.8, 4.95), (z_rd - 12.2, 4.25), (z_rd - 11.4, 4.25),
        (z_rd - 10.8, 4.95), (z_rd + 6.5, 4.80), (z_rd + 10.2, 4.45), (z_rd + 13.2, 3.20),
        (z_rd + 15.0, 1.60), (z_rd + 15.5, 0.40),
    ], 16))

    return "\n".join(T) + "\n"


# --------------------------------------------------------------------------- Clean solid carried LODs (800 / 320 / 135 tris)

def script_world(level, silenced=None):
    """Solid watertight 4-LOD carried world meshes in Sculta (~2,000-2,800v / ~750t / ~320t / ~110t) for w_para.4ds & w_parasil.4ds."""
    if silenced is None:
        silenced = SILENCED
    T = ['units("mm")']
    N = {}
    def tmp(e):
        N["_"] = N.get("_", 0) + 1
        T.append("_w%d = %s" % (N["_"], e))
        return "_w%d" % N["_"]
    def part(name, e, *cuts):
        N[name] = N.get(name, 0) + 1
        b_ = tmp(e)
        T.append("%s_%d = %s" % (name, N[name], b_) + "".join(" | cut(%s)" % tmp(c) for c in cuts))

    n_cyl = (22, 14, 8, 5)[level]

    # Tapered barrel (+ suppressor if silenced)
    if not silenced:
        if level == 3:
            part("barrel", turn(BORE_Y, [(ZP(690), 8.6), (ZP(156), 7.6)], n_cyl))
        elif level == 0:
            brl = turn(BORE_Y, [(ZP(700), 10.8), (ZP(636), 8.2), (ZP(266), 7.25), (ZP(258), 8.1), (ZP(156), 8.0), (ZP(152), 7.4)], n_cyl)
            part("barrel", brl, turn(BORE_Y, [(ZP(320), 4.6), (ZP(146), 5.1)], 14))
            part("fsight", body([(166, 286), (194, 218, 1.0), (212, 218, 0.8), (256, 286)], -2.2, 2.2, 0.35, n=2))
        else:
            part("barrel", turn(BORE_Y, [(ZP(700), 10.8), (ZP(636), 8.2), (ZP(266), 7.25), (ZP(258), 8.1), (ZP(156), 8.0)], n_cyl))
            part("fsight", body([(168, 284), (196, 220), (212, 220), (254, 284)], -2.2, 2.2, 0.0, n=1))
    else:
        part("barrel", turn(BORE_Y, [(ZP(690), 8.6), (ZP(245), 7.4)], n_cyl))
        if level == 0:
            sp = turn(BORE_Y, [(ZP(245), 13.5), (ZP(245) + 12.0, 15.8), (236.0, 15.8), (237.5, 14.5)], n_cyl)
            part("supp", sp, turn(BORE_Y, [(210.0, 5.2), (242.0, 5.8)], 14))
        else:
            part("supp", turn(BORE_Y, [(ZP(245), 15.6), (237.5, 15.6)] if level == 3 else [(ZP(245), 13.5), (ZP(245) + 12.0, 15.8), (237.5, 15.8)], n_cyl))

    # Receiver + toggle-lock silhouette (with iconic round toggle knobs on ALL LODs so Luger reads instantly!)
    if level == 3:
        part("recv", body([(690, 266), (1600, 250), (1600, 376), (690, 376)], -12.0, 12.0, 0.0, n=1))
    else:
        part("recv", body([
            (700, 262), (875, 262), (875, 280), (1300, 280), (1300, 296), (1470, 296), (1470, 376), (700, 376),
        ], -12.2, 12.2, 0.65 if level == 0 else (0.45 if level == 1 else 0.0), n=2 if level == 0 else 1))

    # Iconic circular toggle knobs (22/14/8/5 sides!)
    n_kn = (22, 14, 8, 5)[level]
    if level == 0:
        part("knob", pin_(1350, 274, [(-19.0, 10.6), (-18.4, 11.4), (-13.0, 11.4), (-12.0, 8.8), (12.0, 8.8), (13.0, 11.4), (18.4, 11.4), (19.0, 10.6)], n_kn))
        part("breech", body([(868, 282), (1004, 236, 1.5), (1080, 236, 1.5), (1096, 294), (868, 294)], -7.6, 7.6, 0.45, n=2))
        part("link1", body([(1090, 246, 1.2), (1348, 246, 1.2), (1348, 296), (1090, 296)], -7.6, 7.6, 0.45, n=2))
        part("link2", body([(1348, 250, 1.0), (1560, 238, 1.0), (1560, 296), (1348, 296)], -6.8, 6.8, 0.40, n=2))
        part("rsight", body([(1532, 244), (1548, 210, 0.8), (1562, 210, 0.8), (1576, 244)], -6.0, 6.0, 0.3, n=1),
             "box(12.0,2.2,4.0) | move(%.3f,0,%.3f)" % (ZP(1555), YP(210) - 0.5))
        part("extr", body([(925, 252), (1080, 252), (1080, 272), (925, 272)], -2.4, 2.4, 0.25, n=1))
    elif level == 1:
        part("knob", pin_(1350, 274, [(-18.6, 11.2), (18.6, 11.2)], n_kn))
        part("breech", body([(868, 282), (1004, 238), (1080, 238), (1096, 294), (868, 294)], -7.4, 7.4, 0.0, n=1))
        part("link1", body([(1090, 248), (1346, 248), (1346, 296), (1090, 296)], -7.4, 7.4, 0.0, n=1))
        part("rsight", body([(1536, 240), (1552, 212), (1568, 240)], -5.5, 5.5, 0.0, n=1))
    else:
        part("knob", pin_(1350, 274, [(-18.6, 11.2), (18.6, 11.2)], n_kn))

    # Lower frame + grip
    if level == 3:
        FR_S = [(706, 376), (1500, 300), (1540, 232), (1608, 260), (1600, 402), (1462, 446), (1450, 560), (1648, 960), (1600, 1110), (1440, 1150), (1110, 664), (1004, 520), (706, 480)]
    else:
        t = (1, 2, 3)[level]; k = 1; u, g_ = frame_outlines(1); ear = curve(EAR, 1)[::t]; back = STRAP[::t] + [(1650, 960), (1650, 1058), (1592, 1120)]; fr = [(1450, 1152)] + FRONT[::t] + [(1008, 640)]
        FR_S = [(706, 353)] + ear + back + fr + [(1004, 474), (806, 474), (780, 503), (722, 492), (706, 466)]
    part("frame", body(FR_S, -10.5, 10.5, 0.8 if level == 0 else (0.6 if level == 1 else 0.0), n=2 if level == 0 else 1))

    if level <= 2:
        n_tg = (3, 2, 1)[level]
        n_ = (22, 14, 9)[level]; part("frame", pin_(906, 560, [(-5.2, 109 * K_MM), (5.2, 109 * K_MM)], n_), pin_(906, 560, [(-9, 95 * K_MM), (9, 95 * K_MM)], n_))
        part("trigger", body([(934, 456), (968, 456), (982, 558), (916, 632), (948, 550)], -3.0, 3.0, 0.45 if level == 0 else 0.0, n=2 if level == 0 else 1))
    else:
        part("frame", body([(795, 468), (1010, 468), (960, 645), (820, 620)], -4.8, 4.8, 0.0, n=1))

    # Left-side details & aluminum mag button on LOD0 & LOD1
    if level <= 1:
        b_c = 0.45 if level == 0 else 0.0
        part("splate", body([(868, 290), (1052, 290), (1052, 445), (868, 445)], -13.6, -10.4, b_c, n=1))
        part("tdlev", body([(718, 424), (836, 424), (836, 462), (718, 460)], -14.2, -10.4, b_c, n=1))
        part("tsafe", body([(1493, 306), (1527, 329), (1444, 470), (1392, 464)], -15.2, -10.4, b_c, n=1))
        part("magbtn", pin_(1550, 1124, [(-12.6, 7.4), (12.6, 7.4)], 18 if level == 0 else 10))
        part("frame", body([(1612, 882), (1666, 926), (1676, 1056), (1600, 1056)], -6.0, 6.0, 0.4 if level == 0 else 0.0, n=1))
    if level == 0:
        part("pin", pin_(1070, 584, [(-9.2, 5.2), (-13.0, 4.8)], 12))
        for s in (-1, 1):
            part("screw", pin_(1525, 1025, [(s * 9.0, 5.2), (s * 12.6, 4.8)], 12))

    # Walnut grip panels (visible at all LODs!)
    GP_S = [(1024, 449), (1402, 449), (1446, 560), (1640, 980), (1424, 1110), (1112, 640)] if level == 3 else [(1020, 449)] + PANEL_B[::(1, 2, 3)[level]] + [(1642, 1040)] + ([(1574, 1008), (1526, 972), (1472, 1005), (1468, 1060)] if level == 0 else []) + [(1424, 1112)] + PANEL_F[::(1, 2, 3)[level]]
    for s in (-1, 1):
        x0, x1 = (9.6, 12.6) if s > 0 else (-12.6, -9.6)
        part("grip", body(GP_S, x0, x1, 1.3 if level == 0 else (1.2 if level == 1 else 0.0), m=2 if level == 0 else 1, n=2 if level == 0 else 1))

    return "\n".join(T) + "\n"


# --------------------------------------------------------------------------- Build hook

def build(level):
    import sculta as SC
    tag = "p08sil" if SILENCED else "p08"
    if level < 0:
        glb = _HERE / "work" / f"{tag}.glb"
    else:
        glb = _HERE / "work" / f"{tag}_lod{level}.glb"
    return [Part(n, v, f) for n, v, f in SC.load(str(glb))]


# --------------------------------------------------------------------------- Procedural WW2 Mauser Luger P08 paint

def paint(p, n, ids, names, AO, edge, noise):
    """WW2 Mauser P08: deep blue-black salt-blued steel with crisp silver edge wear,
    straw/dark-blued trigger & safety, bright brushed aluminum magazine floor button,
    rich dark oiled walnut diamond-checkered grips, knurled toggle knobs, and Mauser '1941' / '42' markings."""
    import surf as SF
    import sculta as SC
    import surface_maps as SM

    noise = SF.par(noise)
    show = SM.Shown(globals().get("SHOWN"))                                                            # for the normal and the specular map (tools/hand_maps.py)
    def is_(*q):
        return np.isin(ids, [names.index(s) for s in q if s in names])

    x, y, z = p[..., 0], p[..., 1], p[..., 2]
    is_grip = is_("grip")
    is_br = is_("round")
    is_alum = is_("magbtn")
    is_mag = is_("mag", "follow")
    is_dk = is_("core")
    is_knob = is_("knob")
    is_supp = is_("supp")
    is_ctrl = is_("trigger", "tdlev", "tsafe", "splate", "extr", "pin", "screw")

    # Lift baked AO on parts enclosed during bake that become exposed during firing/reload!
    AO_eff = AO.copy()
    AO_eff[is_mag] = np.maximum(AO_eff[is_mag], 0.72)
    AO_eff[is_br] = np.maximum(AO_eff[is_br], 0.78)
    AO_eff[is_("breech", "link1", "link2")] = np.maximum(AO_eff[is_("breech", "link1", "link2")], 0.62)

    # Distinct authentic WW2 Luger P08 material contrast (like RH's contrasting metal parts!):
    # - Deep lustrous salt-blued barrel & receiver
    # - Slightly warmer charcoal-blued frame & sideplate
    # - Classic Luger strawed/warm-burnished trigger, takedown lever, safety lever & ejector!
    # - Brighter machined satin steel breechblock & toggle links (so the toggle-lock pops in FPV!)
    c = np.zeros(p.shape)
    c[:] = (42, 47, 56)                            # deep German salt-blued steel (barrel, receiver, knobs)
    c[is_("frame", "splate")] = (50, 53, 57)       # charcoal-blued lower frame & sideplate
    c[is_("breech", "link1", "link2")] = (58, 63, 70)  # lighter machined blued toggle assembly
    c[is_("trigger", "tdlev", "tsafe", "extr")] = (84, 74, 54)  # authentic Luger straw-heat-treated controls!
    c[is_("pin", "screw")] = (64, 66, 70)
    c[is_mag] = (62, 66, 72)                       # blued sheet-steel magazine
    if is_supp.any():
        c[is_supp] = (46, 48, 47)                  # matte parkerized WW2 suppressor tube

    tag = "p08sil" if SILENCED else "p08"
    glb = _HERE / "work" / f"{tag}.glb"
    P_parts = [type("P", (), {"v": v, "f": f})() for _, v, f in SC.load(str(glb))]
    d = SF.edges(str(_HERE), P_parts, p, deg=22, reach=0.0014)

    m_steel = ~(is_grip | is_br | is_alum | is_dk)
    blank = c.copy()
    c = SF.metal(c, p, n, AO_eff, d, noise, m_steel, sheen=1.25, keep=show.kept)
    show.steel(m_steel, blank, np.where(is_supp, .60, .36), AO_eff)

    # Darken inside 9mm bore & suppressor aperture!
    r_bore = np.hypot(x - XC * 1e-3, y - BORE_Y * 1e-3)
    in_bore = (is_("barrel") & (r_bore < 0.0049) & (z > 0.040)) | (is_supp & (r_bore < 0.0056) & (z > 0.200))
    if in_bore.any():
        c[in_bore] = (13, 13, 15)
        show.tell(in_bore, .03, .7)

    # Crisp fine diamond knurling on the Luger circular toggle knobs (side outer rims & circumference)!
    if is_knob.any():
        pk, nk = p[is_knob], n[is_knob]
        kz, ky = G3(1350, 274)
        dz = pk[:, 2] - kz * 1e-3
        dy = pk[:, 1] - ky * 1e-3
        rad = np.hypot(dz, dy)
        ang = np.arctan2(dy, dz)
        # Outer flat rim (r in 6.5..11.5 mm) & cylindrical edge get crisp diamond knurling!
        on_rim = (np.abs(nk[:, 0]) > 0.6) & (rad > 0.0042) & (rad < 0.0100)
        on_cyl = np.abs(nk[:, 0]) <= 0.6
        k_side = np.minimum(np.abs(((dz + dy) * 780.0) % 1.0 - 0.5) * 2.0, np.abs(((dz - dy) * 780.0) % 1.0 - 0.5) * 2.0)
        k_cyl = np.minimum(np.abs(((ang * 14.0 / math.pi) + pk[:, 0] * 600.0) % 1.0 - 0.5) * 2.0,
                           np.abs(((ang * 14.0 / math.pi) - pk[:, 0] * 600.0) % 1.0 - 0.5) * 2.0)
        knurl = np.where(on_rim, 0.45 + 0.85 * k_side, np.where(on_cyl, 0.48 + 0.80 * k_cyl, 1.0))
        c[is_knob] *= knurl[:, None]
        show.deeper(is_knob, np.where(on_rim, .18 * (1 - k_side), np.where(on_cyl, .18 * (1 - k_cyl), 0)))

    # Subtle knurling band on rear suppressor locking collar
    if is_supp.any():
        ks = is_supp & (z > ZP(245) * 1e-3 + 0.002) & (z < ZP(245) * 1e-3 + 0.011)
        if ks.any():
            ang = np.arctan2(y[ks] - BORE_Y * 1e-3, x[ks] - XC * 1e-3)
            rib = 0.68 + 0.48 * (0.5 + 0.5 * np.cos(ang * 44.0))
            c[ks] *= rib[:, None]
            show.deeper(ks, .10 - .10 * np.cos(ang * 44.0))

    # Iconic bright brushed aluminum Luger magazine base button!
    if is_alum.any():
        c[is_alum] = SF.bare(p[is_alum], n[is_alum], np.maximum(AO_eff[is_alum], 0.78), d[is_alum], noise) * 0.92
        show.bright(is_alum, p, np.maximum(AO_eff, .78), noise, light=.42, rough=.44)

    # 9x19mm Parabellum brass casing + copper FMJ bullet
    if is_br.any():
        z_rd, _ = G3(1238, 546)
        tip = is_br & (z > (z_rd + 6.5) * 1e-3)
        q = (0.85 + 0.20 * noise(p[is_br], 260, 3))[:, None] * (0.45 + 0.55 * AO_eff[is_br])[:, None]
        c[is_br] = np.where(tip[is_br][:, None], (164, 104, 68), (188, 148, 76)) * q
        show.brass(is_br, np.where(tip[is_br][:, None], (164, 104, 68), (188, 148, 76)).astype(float), p, AO_eff, noise)

    # Dark oiled walnut, chequered: long diamonds that run down the grip, smooth and reddish only around the screw
    if is_grip.any():
        pg, ng, aog = p[is_grip], n[is_grip], AO_eff[is_grip]
        grip_edge = SF.edges(str(_HERE), [type("P", (), {"v": v, "f": f})() for q, v, f in SC.load(str(glb)) if q == "grip"], pg, deg=30, reach=0.0014)
        w = SF.walnut(pg, ng, aog, grip_edge, noise, (0.0, 0.86, 0.50), (0.02, -0.02), 31) * np.array([0.72, 0.60, 0.56])
        axis = math.radians(27.0); half = math.radians(21.0)                       # the grip leans back 27 degrees
        def across_(t):                                                              # distance across lines that lean t from upright
            return pg[:, 2] * math.cos(t) - pg[:, 1] * math.sin(t)
        q1, q2 = across_(axis + half) / 0.00170, across_(axis - half) / 0.00170
        f1, f2 = q1 % 1.0, q2 % 1.0
        h = np.minimum(1 - np.abs(2 * f1 - 1), 1 - np.abs(2 * f2 - 1))              # 0 in the groove, 1 on the point
        sz, sy = G3(1525, 1025)
        d_sc = np.hypot(pg[:, 2] - sz * 1e-3, pg[:, 1] - sy * 1e-3)
        chk = SF.ss(0.0085, 0.0098, d_sc) * SF.ss(0.45, 0.75, np.abs(ng[:, 0]))
        worn_ = SF.ss(0.42, 0.72, 0.6 * noise(pg, 45, 90) + 0.4 * noise(pg, 130, 91))      # points rubbed flat where the palm lies
        lit = np.where(f1 < 0.5, 1.22, 0.80) * np.where(f2 < 0.5, 0.92, 1.10)
        lit = lit * (1 - 0.45 * worn_) + 0.45 * worn_
        depth = 0.34 + 0.92 * np.clip(h * (1.6 + 1.3 * worn_), 0, 1) ** 0.8
        w = w * (1 + chk * (lit * depth - 1))[:, None]
        tip = chk * np.clip((h - 0.62) / 0.38, 0, 1) * (0.16 + 0.30 * worn_)
        w = w * (1 - tip[:, None]) + np.array([132.0, 96.0, 70.0]) * tip[:, None]
        red = (1 - SF.ss(0.0080, 0.0112, d_sc))[:, None]
        w = w * (1 - 0.5 * red) + np.array([96.0, 50.0, 30.0]) * (0.4 + 0.6 * aog[:, None]) * 0.5 * red
        c[is_grip] = SF.used_wood(w, pg, ng, aog, grip_edge, noise, 47, steel=p[is_("frame", "pin")][::5], used=0.55, keep=show.kept)
        show.wood(is_grip, AO_eff, .28 * chk * (1 - np.clip(h * (1.4 + .8 * worn_), 0, 1)))

    # Chequered heads of the takedown lever and the magazine catch
    for part_, (px, py), r in (("tdlev", (830, 436), 0.0044), ("pin", (1070, 584), 0.0050)):
        z0, y0 = G3(px, py); k = is_(part_) & (n[..., 0] < -0.75) & (np.hypot(z - z0 * 1e-3, y - y0 * 1e-3) < r)
        if k.any():
            a_, b_ = (z[k] + y[k]) / 0.0009, (z[k] - y[k]) / 0.0009
            show.deeper(k, .15 * (1 - np.minimum(1 - np.abs(2 * (a_ % 1) - 1), 1 - np.abs(2 * (b_ % 1) - 1))))
            c[k] *= (0.45 + 0.95 * np.minimum(1 - np.abs(2 * (a_ % 1) - 1), 1 - np.abs(2 * (b_ % 1) - 1)))[:, None]

    # Authentic WW2 Mauser Luger P08 markings!
    # 1) "1941" stamped on top of chamber ring (visible in FPV!)
    a_c, b_c = G3(725, 258), G3(835, 258)
    kc = is_("recv") & (n[..., 1] > 0.85) & (z < a_c[0] * 1e-3) & (z > b_c[0] * 1e-3) & (np.abs(x - XC * 1e-3) < 0.0055)
    if kc.any():
        u_ = (x[kc] - (XC - 5.5) * 1e-3) / 0.0110
        v_ = (a_c[0] * 1e-3 - z[kc]) / ((a_c[0] - b_c[0]) * 1e-3)
        t = SF.stamp("1941", u_, v_, 11.0 / (a_c[0] - b_c[0]))
        show.deeper(kc, .12 * t)
        c[kc] = c[kc] * (1.0 - 0.45 * t[:, None]) + np.array([115.0, 118.0, 122.0]) * (0.45 * t[:, None])

    # 2) "42" (Mauser Oberndorf WW2 code, matching stock w_parafpv01.bmp!) on top of front toggle link!
    a_t, b_t = G3(1145, 248), G3(1270, 248)
    kt = is_("link1") & (n[..., 1] > 0.85) & (z < a_t[0] * 1e-3) & (z > b_t[0] * 1e-3) & (np.abs(x - XC * 1e-3) < 0.0055)
    if kt.any():
        u_ = (x[kt] - (XC - 5.5) * 1e-3) / 0.0110
        v_ = (a_t[0] * 1e-3 - z[kt]) / ((a_t[0] - b_t[0]) * 1e-3)
        t = SF.stamp("42", u_, v_, 11.0 / (a_t[0] - b_t[0]))
        show.deeper(kt, .12 * t)
        c[kt] = c[kt] * (1.0 - 0.45 * t[:, None]) + np.array([115.0, 118.0, 122.0]) * (0.45 * t[:, None])

    # 3) "38" on sideplate (classic matching last-2-digits serial number!)
    a_s, b_s = G3(958, 364), G3(1004, 392)
    ks = is_("splate") & (n[..., 0] < -0.85) & (z < a_s[0] * 1e-3) & (z > b_s[0] * 1e-3) & (y < a_s[1] * 1e-3) & (y > b_s[1] * 1e-3)
    if ks.any():
        u_ = (a_s[0] * 1e-3 - z[ks]) / ((a_s[0] - b_s[0]) * 1e-3)
        v_ = (a_s[1] * 1e-3 - y[ks]) / ((a_s[1] - b_s[1]) * 1e-3)
        t = SF.stamp("38", u_, v_, (a_s[0] - b_s[0]) / (a_s[1] - b_s[1]))
        show.deeper(ks, .12 * t)
        c[ks] = c[ks] * (1.0 - 0.40 * t[:, None]) + np.array([120.0, 122.0, 124.0]) * (0.40 * t[:, None])

    # 4) the serial number on the left of the chamber
    a_s, b_s = G3(754, 314), G3(812, 342)
    ks = is_("recv") & (n[..., 0] < -0.85) & (z < a_s[0] * 1e-3) & (z > b_s[0] * 1e-3) & (y < a_s[1] * 1e-3) & (y > b_s[1] * 1e-3)
    if ks.any():
        t = SF.stamp("438", (a_s[0] * 1e-3 - z[ks]) / ((a_s[0] - b_s[0]) * 1e-3), (a_s[1] * 1e-3 - y[ks]) / ((a_s[1] - b_s[1]) * 1e-3), (a_s[0] - b_s[0]) / (a_s[1] - b_s[1]))
        show.deeper(ks, .12 * t)
        c[ks] = c[ks] * (1.0 - 0.45 * t[:, None]) + np.array([112.0, 114.0, 117.0]) * (0.45 * t[:, None])

    c[is_dk] = (14, 14, 15)
    show.tell(is_dk, .02, .8)
    return c
