"""tokarev.py : WW2 Soviet Tokarev TT-33 (7.62x25mm, 1941 Tula) built with Sculta for HD2
(A1 stock replacement for w_tokarevfpv.4ds / w_tokarev.4ds).

Calibrated 1:1 to tt33_side.jpg (1920x1233, 1941 Tula, muzzle left, tang right)
and matched to stock w_tokarevfpv.4ds & #FPVTok*.5DS pivots.

Game axes: x right, y up, z forward (muzzle), metres.
Sculta axes: x forward (muzzle), y LEFT (-game_x), z up (game_y), millimetres.
"""
import math
import os
import sys
from pathlib import Path

import numpy as np

# Ensure workspace tools are importable both standalone and inside Blender bake.py
_HERE = Path(__file__).resolve().parent
_ROOT = _HERE.parents[1]
for _p in (str(_ROOT),):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import config
import shapes as SH  # inset()

# Baker settings (read by tools/bake.py)
WEIGHTED = True
UVANGLE = 48
UVMARGIN = 0.0025
WORLD_LODS = 4
FLAT = ("core",)
FLATCOL = (12, 12, 13)

# Frame grouping for w_tokarevfpv.4ds (stock #FPVTok* frame names!)
# Note: on stock w_tokarevfpv.4ds, pojistka is a DUMMY (real TT-33 has no manual safety),
# so slide stop (sstop) & right-side wire retaining clip (clip) stay on fpv_weapon.
FRAMES = {
    "fpv": (
        (lambda p, n: (np.array(p, float), np.array(n, float))),
        {
            "fpv_weapon": None,
            "gunlock": [
                "slide", "fsight", "rsight", "bushing", "plug", "fpin", "extr", "slpin",
            ],
            "hammer": ["hammer"],
            "cock": ["trigger"],
            "magazine": ["mag", "magbase", "follow", "round"],
        },
    ),
    "world": (
        (lambda p, n: (np.array(p, float), np.array(n, float))),
        {"w_tokarev": None},
    ),
}

# --------------------------------------------------------------------------- Photo pixel -> mm mapping
# tt33_side.jpg (1920x1233): muzzle px=50 -> z=+104.0 mm, tang px=1806 -> z=-99.0 mm
# Rear sight top py=27 -> y=+72.0 mm, grip heel py=1142 -> y=-56.9 mm
K_MM = 203.0 / 1756.0   # 0.115603645 mm/px
Z0_MM = 104.0 + 50.0 * K_MM   # 109.78018 mm
Y0_MM = 72.0 + 27.0 * K_MM    # 75.12130 mm

# Bore & recoil spring axes in mm
BORE_Y = Y0_MM - 164.0 * K_MM   # 56.16 mm (matches stock gunlock center 56.35 mm)
PLUG_Y = Y0_MM - 256.0 * K_MM   # 45.53 mm

# Exact #FPVTokShot.5DS f=0 hammer pivot in gun space (mm)
HAMMER_PIVOT = (0.16, 47.14, -76.72)


def G3(px, py):
    """Photo pixel (px, py) -> (z_mm, y_mm) in game axes."""
    return (Z0_MM - px * K_MM, Y0_MM - py * K_MM)


def ZP(px):
    return Z0_MM - px * K_MM


def YP(py):
    return Y0_MM - py * K_MM


# --------------------------------------------------------------------------- Sculta-Pipe geometry helpers

def rnd(q, n=3):
    """Photo outline [(px, py[, r_mm]), ...] -> rounded 2D polygon [(z_mm, y_mm)]."""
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
        u /= lu
        v /= lv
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


ACR = " | rot(90,0,0)"    # loft across the gun (loft height = game +x = right)
ALG = " | rot(90,0,90)"   # loft along the gun  (loft height = game +z = forward/muzzle)


def across(R):
    return "loft([%s])" % ",".join(rg(h, p) for h, p in sorted(R, key=lambda r: r[0])) + ACR


def along(R):
    return "loft([%s])" % ",".join(rg(z, [(-x, y) for x, y in p]) for z, p in sorted(R, key=lambda r: r[0])) + ALG


def body(q, x0, x1, b=0.40, n=3, m=1, b0=None, px=True):
    """Side-profile outline extruded from game x0 to x1 with chamfered/rounded side edges."""
    p = rnd(q, n) if px else q
    b0 = b if b0 is None else b0
    A = [i * math.pi / 2.0 / m for i in range(m + 1)]
    f = lambda t, k: (k * (1.0 - math.cos(t)), k * (1.0 - math.sin(t)))
    L = [(x0 + f(t, b0)[0], SH.inset(p, f(t, b0)[1])) for t in A] if b0 else [(x0, p)]
    R = [(x1 - f(t, b)[0], SH.inset(p, f(t, b)[1])) for t in A] if b else [(x1, p)]
    return across(L + R)


def cut_(q, surf, floor, b=0.30, n=3, px=True):
    """Side cutter going in from surf to floor with a flared mouth."""
    p = rnd(q, n) if px else q
    s = 1.0 if surf > floor else -1.0
    return across([
        (surf + s * 0.6, SH.inset(p, -(b + 0.6))),
        (surf - s * b, p),
        (floor, p),
    ])


def circ(u, v, r, n=24, o=0.5):
    return [(u + r * math.cos((j + o) * 2 * math.pi / n), v + r * math.sin((j + o) * 2 * math.pi / n)) for j in range(n)]


def turn(y, prof, n=28):
    """Turned revolution along game Z axis at height y: prof = [(z_mm, r_mm)]."""
    return along([(z, circ(0.0, y, r, n)) for z, r in prof])


def pin_(px, py, prof, n=18):
    """Turned pin across the gun (game X axis): prof = [(x_mm, r_mm)]."""
    z, y = G3(px, py)
    return across([(x, circ(z, y, r, n)) for x, r in prof])


def pill_zy(z_c, y_bot, y_top, hw, n=6):
    """Vertical stadium / capsule polygon in (z, y) for authentic TT-33 oval-ended cocking flutes."""
    pts = []
    # Top semicircle (center y_top - hw)
    yt = y_top - hw
    yb = y_bot + hw
    for k in range(n + 1):
        a = math.pi * k / n
        pts.append((z_c + hw * math.cos(a), yt + hw * math.sin(a)))
    # Bottom semicircle (center y_bot + hw)
    for k in range(n + 1):
        a = math.pi + math.pi * k / n
        pts.append((z_c + hw * math.cos(a), yb + hw * math.sin(a)))
    return pts


# --------------------------------------------------------------------------- Sculta FPV model script

def script():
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
    # 1. SLIDE (gunlock) — sleek slab-sided TT-33 slide with round dome,
    #    iconic rounded rear contour, 7 wide + 8 narrow WW2 scalloped flutes,
    #    firing pin retaining pin, ejection port, external extractor, bushing, sights
    # =========================================================================
    SW = 10.60            # authentic slim TT-33 slide half-width (21.2 mm total)
    SY_BOT = YP(252)      # +45.99 mm (slide-frame seam)
    SY_C = 55.15          # center of semicircular top dome -> top y = 65.75 mm (py = 81!)

    def slide_sec(shrink=0.0, bot_y=SY_BOT):
        w = SW - shrink
        pts = [(w, bot_y + shrink)]
        n_arc = 22
        for k in range(n_arc + 1):
            ang = math.pi * k / n_arc
            pts.append((w * math.cos(ang), SY_C + w * math.sin(ang)))
        pts.append((-w, bot_y + shrink))
        return pts

    # Lower recoil-spring nose housing (ONLY below y=50.5 so zero vertical seam on upper dome!)
    def slide_nose_sec(shrink=0.0):
        r_bot = 6.95 - shrink * 0.7
        pts = [(r_bot, 50.5), (-r_bot, 50.5), (-r_bot, PLUG_Y)]
        for k in range(1, 13):
            ang = math.pi + math.pi * k / 12.0
            pts.append((r_bot * math.cos(ang), PLUG_Y + r_bot * math.sin(ang)))
        pts.append((r_bot, PLUG_Y))
        return pts

    z_sl_front = ZP(58)    # +103.08 mm
    z_sl_rear = ZP(1790)   # -97.15 mm
    z_nose_back = ZP(458)  # +56.83 mm

    sl_main = along([
        (z_sl_rear - 2.0, slide_sec(0.0)),
        (z_sl_front - 0.5, slide_sec(0.0)),
        (z_sl_front, slide_sec(0.45)),
    ])
    sl_nose = along([
        (z_nose_back, slide_nose_sec(0.0)),
        (z_sl_front - 0.5, slide_nose_sec(0.0)),
        (z_sl_front, slide_nose_sec(0.40)),
    ])
    sl_union = "%s | add(%s)" % (tmp(sl_main), tmp(sl_nose))

    # Cuts into the slide:
    # 1) Iconic TT-33 rounded rear dome contour (curves smoothly down from px=1635,py=81 -> px=1786,py=252)
    c_sl_rear = body([
        (1620, 60), (1840, 60), (1840, 275), (1790, 275),
        (1786, 245, 2.0), (1764, 168, 7.0), (1714, 108, 9.0), (1642, 82, 6.0),
    ], -16, 16, 0.0)
    # 2) Subtle rounded top-front muzzle corner bevel
    c_sl_front_top = body([(42, 60), (88, 60), (62, 86, 2.0), (54, 118), (42, 118)], -16, 16, 0.0)
    # 3) Front lower side step / scallop transition from dustcover to forward recoil nose (px=45..465)
    scallop_poly = [(40, 200), (415, 206, 10.0), (458, 250, 3.0), (458, 330), (40, 330)]
    c_scal_l = cut_(scallop_poly, -11.6, -7.2, 0.45)
    c_scal_r = cut_(scallop_poly, 11.6, 7.2, 0.45)
    # 4) Hollow interior bore & slide rail tunnel + recoil spring plug cavity
    c_bore = turn(BORE_Y, [(z_sl_front + 2.0, 7.85), (ZP(1120), 7.85)], 24)
    c_plug_hole = turn(PLUG_Y, [(z_sl_front + 2.0, 5.15), (ZP(470), 5.15)], 20)
    c_under = body([(455, 168), (1780, 168), (1780, 275), (455, 275)], -8.1, 8.1, 0.0)
    # 5) Top-right ejection port (px=785..1085, curving across right dome down to py=165)
    c_eport = body([(785, 65), (1085, 65), (1085, 166, 2.4), (785, 166, 2.4)], -1.8, 15.0, 0.35)
    # 6) Left-side semicircular slide-stop takedown notch at px=838, py=246
    c_dis_notch = pin_(838, 248, [(-12.0, 2.5), (-7.0, 2.5)], 14)
    # 7) Rear hammer clearance slot at bottom-rear of slide (so cocked/striking hammer nests inside cleanly!)
    c_ham_slot = body([(1660, 152), (1815, 152), (1815, 265), (1660, 265)], -3.8, 3.8, 0.0)

    # 8) Authentic WW2 1941 Tula TT-33 alternating WIDE (7) + NARROW (8) oval-ended scalloped flutes!
    flute_cuts = []
    # 7 WIDE flutes (hw=1.35 mm, depth=0.85 mm, py=112..236)
    wide_px = [1338, 1394, 1450, 1506, 1562, 1618, 1674]
    y_fl_bot = YP(234)
    y_fl_top = YP(114)
    for wpx in wide_px:
        zw = ZP(wpx)
        poly = pill_zy(zw, y_fl_bot, y_fl_top, 1.35, n=5)
        flute_cuts.append(cut_(poly, -SW - 0.1, -SW + 0.85, 0.25, px=False))
        flute_cuts.append(cut_(poly,  SW + 0.1,  SW - 0.85, 0.25, px=False))
    # 8 NARROW flutes nestled between the wide flutes (hw=0.45 mm, depth=0.45 mm, py=120..228)
    narr_px = [1310, 1366, 1422, 1478, 1534, 1590, 1646, 1702]
    for npx in narr_px:
        zn = ZP(npx)
        poly = pill_zy(zn, YP(228), YP(122), 0.48, n=4)
        flute_cuts.append(cut_(poly, -SW - 0.1, -SW + 0.45, 0.15, px=False))
        flute_cuts.append(cut_(poly,  SW + 0.1,  SW - 0.45, 0.15, px=False))

    # External extractor slot on right side behind ejection port (px=1085..1345, py=150..176)
    c_extr_slot = body([(1082, 150, 0.6), (1345, 150, 0.6), (1345, 176, 0.6), (1082, 176, 0.6)], 8.2, 12.0, 0.15)

    part(
        "slide", sl_union,
        c_sl_rear, c_sl_front_top, c_scal_l, c_scal_r, c_bore, c_plug_hole,
        c_under, c_eport, c_dis_notch, c_ham_slot, c_extr_slot, *flute_cuts,
    )

    # External extractor seated in right-side slide slot
    part("extr", body([(1086, 152, 0.5), (1340, 152, 0.5), (1340, 174, 0.5), (1086, 174, 0.5)], 8.4, 10.65, 0.25))
    # Firing-pin retaining cross-pin visible at top of 3rd wide flute (px=1450, py=126)
    part("slpin", pin_(1450, 126, [(-10.5, 1.55), (10.5, 1.55)], 14))
    # Recessed firing pin tail inside rear hammer slot (visible above cocked hammer in FPV!)
    part("fpin", turn(BORE_Y, [(ZP(1745), 1.45), (ZP(1690), 1.45)], 14))

    # Barrel bushing (muzzle collar + lower recoil-spring lug, px=50..64)
    b_flange = turn(BORE_Y, [(z_sl_front - 1.2, 8.6), (z_sl_front + 1.1, 8.6), (z_sl_front + 1.6, 8.0)], 30)
    b_lug = body([(48, 165), (66, 165), (66, 270), (48, 270)], -4.6, 4.6, 0.30)
    part("bushing", "%s | add(%s)" % (tmp(b_flange), tmp(b_lug)),
         turn(BORE_Y, [(z_sl_front - 4.0, 6.70), (z_sl_front + 4.0, 6.70)], 26),
         turn(PLUG_Y, [(z_sl_front - 4.0, 5.05), (z_sl_front + 4.0, 5.05)], 18))

    # Recoil spring plug tucked flush below muzzle
    part("plug", turn(PLUG_Y, [(z_sl_front - 14.0, 4.95), (z_sl_front + 0.9, 4.95), (z_sl_front + 1.3, 4.4)], 22))

    # Front sight (low rounded Soviet half-moon blade, px=120..190, top py=57)
    part("fsight", body([(120, 86), (144, 57, 2.2), (176, 57, 1.6), (192, 86)], -0.95, 0.95, 0.22))

    # Rear sight (tall dovetailed TT-33 trapezoid, px=1500..1570, top py=27, with crisp aiming notch!)
    rs_base = body([(1496, 86), (1508, 68, 0.4), (1562, 68, 0.4), (1574, 86)], -7.0, 7.0, 0.30)
    rs_blade = body([(1508, 70), (1522, 27, 0.7), (1546, 27, 0.7), (1562, 70)], -5.8, 5.8, 0.35)
    c_notch = "box(14.0,2.2,4.0) | move(%.3f,0,%.3f)" % (ZP(1534), YP(27) - 0.6)
    part("rsight", "%s | add(%s)" % (tmp(rs_base), tmp(rs_blade)), c_notch)

    # =========================================================================
    # 2. BARREL (part of fpv_weapon — bare-steel chamber hood + blued/bright barrel, 7.62mm bore!)
    # =========================================================================
    brl_outer = turn(BORE_Y, [
        (ZP(1092), 7.75),    # rear chamber hood (visible through ejection port!)
        (ZP(785),  7.75),    # chamber step
        (ZP(772),  6.55),    # outer barrel cylinder
        (ZP(52),   6.55),    # muzzle face just past bushing
        (ZP(48),   6.15),    # crowned muzzle bevel
    ], 30)
    # 7.62x25mm Tokarev bore (ID 7.8 mm -> R=3.9 mm) with crisp crown
    c_brl_bore = turn(BORE_Y, [(ZP(560), 3.95), (ZP(58), 3.95), (ZP(44), 4.55)], 22)
    part("barrel", brl_outer, c_brl_bore)
    part("core", turn(BORE_Y, [(ZP(570), 4.05), (ZP(490), 4.05)], 16))
    part("core", turn(PLUG_Y, [(ZP(760), 3.8), (ZP(465), 3.8)], 14))

    # =========================================================================
    # 3. FRAME (fpv_weapon) — slim 17.8 mm frame (+-8.9 mm), dustcover, oval trigger guard,
    #    compact Soviet tang, hollow mag well, left slide stop, right wire clip,
    #    mag release button, bottom-left lanyard loop (NO manual safety!)
    # =========================================================================
    FW = 8.90

    # Dustcover (rounded semi-circular bottom, flat sides +-8.9 mm, px=456..830)
    def dc_sec(shrink=0.0):
        w = FW - shrink
        pts = [(w, SY_BOT + 1.0), (-w, SY_BOT + 1.0)]
        for k in range(17):
            ang = math.pi + math.pi * k / 16.0
            pts.append((w * math.cos(ang), YP(304) + w * math.sin(ang)))
        return pts

    part("frame", along([
        (ZP(835), dc_sec(0.0)),
        (ZP(462), dc_sec(0.0)),
        (ZP(456), dc_sec(0.45)),
    ]), turn(PLUG_Y, [(ZP(440), 5.3), (ZP(820), 5.3)], 16))

    # Main receiver & grip frame outline (traced cleanly from grid_check.png!)
    FRAME_PROF = [
        (805, 252),
        (1784, 252),
        (1802, 286, 2.5),
        (1786, 336, 4.0),   # compact rounded Soviet tang
        (1714, 386, 8.0),
        (1652, 446, 10.0),  # web of hand arch
        (1648, 520, 8.0),
        (1744, 1085, 6.0),  # straight Soviet backstrap
        (1736, 1138, 3.0),  # heel corner
        (1344, 1142, 2.5),  # front bottom of grip
        (1264, 718, 10.0),  # front strap
        (1218, 650, 8.0),   # under mag release
        (1152, 632, 4.0),   # rear of trigger guard junction
        (1148, 378),        # inside rear of trigger guard
        (835, 378),         # inside top of trigger guard
        (805, 374, 4.0),
    ]
    # Hollow magazine well cut along the grip angle
    MW_POLY = [(1302, 630), (1592, 630), (1686, 1158), (1388, 1158)]
    c_magwell = body(MW_POLY, -5.9, 5.9, 0.0)
    # Recessed lanyard cutout corner on lower-rear left side of frame (px=1640..1730, py=1045..1115)
    frame_body = body(FRAME_PROF, -FW, FW, 0.70, m=2)
    frame_rails = body([(810, 212), (1750, 212), (1750, 260), (810, 260)], -7.8, 7.8, 0.25)
    part("frame", "%s | add(%s)" % (tmp(frame_body), tmp(frame_rails)), c_magwell)

    # Trigger guard (smooth thin TT-33 oval loop, px=805..1185, py=368..642)
    TG_OUT = [
        (782, 368), (855, 368), (1182, 374), (1182, 636),
        (1085, 642, 8.0), (960, 642, 12.0), (866, 610, 16.0),
        (824, 524, 18.0), (812, 434, 14.0), (776, 374, 4.0),
    ]
    TG_IN = [
        (865, 396, 8.0), (1126, 396, 8.0), (1152, 490, 12.0), (1122, 608, 10.0),
        (970, 614, 12.0), (892, 584, 14.0), (854, 508, 14.0), (848, 434, 12.0),
    ]
    part("frame", body(TG_OUT, -5.2, 5.2, 1.0, m=2), body(TG_IN, -8.0, 8.0, 0.0))

    # Left-side external slide stop (`sstop`, static on fpv_weapon since pojistka is a dummy!)
    # Traced directly from grid_check.png: px=948..1276, py=258..342
    SSTOP_PROF = [
        (952, 286, 3.0), (984, 266, 3.0), (1270, 262, 1.2), (1274, 304, 1.5),
        (1196, 326, 3.0), (1030, 338, 3.0), (964, 332, 3.5), (948, 308, 3.0),
    ]
    part("sstop", body(SSTOP_PROF, -11.1, -8.5, 0.45))
    # Raised horizontal thumb shelf along upper rear of slide stop
    part("sstop", body([(1042, 266, 0.8), (1268, 264, 0.8), (1268, 290, 0.8), (1042, 294, 0.8)], -12.6, -10.5, 0.35))

    # Iconic TT-33 right-side wire/flat U-shaped slide-stop retaining clip (`clip`, +x side!)
    # Locks onto the protruding slide-stop cross-pin at px=986, py=302
    part("pin", pin_(986, 302, [(8.2, 2.4), (10.3, 2.4), (10.7, 1.8)], 16))
    CLIP_PROF = [
        (960, 292, 1.0), (1178, 292, 1.2), (1186, 306, 1.2), (1178, 320, 1.2),
        (960, 320, 1.0), (956, 306, 1.0),
    ]
    CLIP_SLOT = [(986, 300, 0.4), (1152, 300, 0.4), (1152, 312, 0.4), (986, 312, 0.4)]
    part("clip", body(CLIP_PROF, 8.6, 10.1, 0.25), body(CLIP_SLOT, 8.2, 11.0, 0.0))

    # Round magazine release button (left side behind trigger guard px=1224, py=560) + right end
    part("pin", pin_(1224, 560, [(-8.2, 3.6), (-11.4, 3.6), (-11.8, 3.1)], 20))
    part("pin", pin_(1224, 560, [(8.2, 3.3), (9.4, 3.3), (9.7, 2.9)], 16))

    # Left-bottom grip lanyard loop (iconic angled steel bail at px=1636..1708, py=1044..1098)
    lany_g = [
        (-8.6, 1088, 1648), (-10.6, 1084, 1656), (-11.1, 1068, 1676),
        (-10.6, 1054, 1696), (-8.6, 1056, 1702),
    ]
    T.append("pin_9 = tube([%s],r=1.15,segs=10)" % ",".join(
        "(%.3f,%.3f,%.3f)" % (G3(p_, v)[0], -x, G3(p_, v)[1]) for x, v, p_ in lany_g
    ))

    # =========================================================================
    # 4. ICONIC SOVIET BLACK RIBBED BAKELITE GRIP PANELS (left & right)
    #    Slim +-11.3 mm total (22.6 mm -> zero finger clipping!), sculpted
    #    circular Soviet 5-pointed star & CCCP medallion raised on both flanks!
    # =========================================================================
    # Left panel has the authentic lower-rear diagonal cutout for the grip lanyard loop!
    GRIP_L = [
        (1272, 412, 3.5), (1338, 368, 4.0), (1516, 368, 4.0), (1564, 404, 3.5),
        (1692, 956, 3.5), (1672, 992, 4.0), (1628, 1036, 4.0), (1608, 1094, 3.0),
        (1408, 1102, 3.0), (1388, 1084, 3.0),
    ]
    # Right panel fills the lower-rear corner cleanly (no lanyard on right side!)
    GRIP_R = [
        (1272, 412, 3.5), (1338, 368, 4.0), (1516, 368, 4.0), (1564, 404, 3.5),
        (1712, 1072, 3.5), (1696, 1096, 3.0),
        (1408, 1102, 3.0), (1388, 1084, 3.0),
    ]
    MED_PX = (1482, 725)  # center of iconic circular Soviet star/CCCP medallion!

    # Left grip + medallion
    part("grip", body(GRIP_L, -11.3, -8.6, 1.05, m=2))
    part("medallion", pin_(MED_PX[0], MED_PX[1], [(-10.5, 11.4), (-11.75, 11.4), (-12.05, 10.7)], 28))
    part("medallion", pin_(MED_PX[0], MED_PX[1], [(-11.8, 2.7), (-12.35, 2.4)], 16))
    # Right grip + medallion
    part("grip", body(GRIP_R, 8.6, 11.3, 1.05, m=2))
    part("medallion", pin_(MED_PX[0], MED_PX[1], [(10.5, 11.4), (11.75, 11.4), (12.05, 10.7)], 28))
    part("medallion", pin_(MED_PX[0], MED_PX[1], [(11.8, 2.7), (12.35, 2.4)], 16))

    # =========================================================================
    # 5. MOVING PARTS (exact stock #FPVTok* frame names & pivots!)
    # =========================================================================
    # --- 5a. Trigger (`cock`, classic TT-33 straight-pull smooth curved trigger)
    TRIG_PROF = [
        (1042, 386, 1.5), (1134, 386, 1.5), (1166, 458, 5.0), (1162, 546, 5.0),
        (1126, 608, 3.0), (1016, 616, 1.5), (1006, 604, 1.5),
        (1046, 558, 8.0), (1062, 496, 8.0), (1048, 434, 8.0),
    ]
    part("trigger", body(TRIG_PROF, -3.2, 3.2, 0.65, m=2))

    # --- 5b. Hammer (`hammer`, iconic rounded circular knurled TT-33 hammer!)
    # Positioned in COCKED pose for #FPVTokShot f=0 (peeking behind rear of slide above tang,
    # centered at z=-96.6, y=+46.8 -> rotates +33.9 deg up/forward on f=1 straight into firing pin!).
    hz_piv, hy_piv = HAMMER_PIVOT[2], HAMMER_PIVOT[1]
    hz_c, hy_c = hz_piv - 19.6, hy_piv - 0.5   # head center (-96.3, +46.6)
    r_head = 6.7
    # Build smooth neck + circular checkered crest with perimeter serration teeth!
    ham_pts = [
        (hz_piv + 4.5, hy_piv - 4.0),
        (hz_piv + 4.5, hy_piv + 4.5),
        (hz_c + 4.5,   hy_c + 5.6),
    ]
    # Rounded rear arc of hammer head with crisp tactile knurling grooves along outer edge!
    n_knurl = 11
    a_start, a_end = math.radians(65), math.radians(275)
    for k in range(n_knurl * 2 + 1):
        t = k / (n_knurl * 2)
        ang = a_start + (a_end - a_start) * t
        rr = r_head if (k % 2 == 0) else (r_head - 0.55)
        ham_pts.append((hz_c + rr * math.cos(ang), hy_c + rr * math.sin(ang)))
    ham_pts.append((hz_c + 5.0, hy_c - 5.0))
    part("hammer", body(ham_pts, -2.9, 2.9, 0.50, m=2, px=False))

    # --- 5c. Magazine (`magazine`: 8-round 7.62x25mm steel box mag, baseplate,
    #         iconic bottom lanyard loop, follower, & bottlenecked brass cartridge!)
    MAG_BODY = [
        (1322, 470, 1.0), (1546, 470, 1.0),
        (1666, 1142, 1.0), (1422, 1146, 1.0),
    ]
    c_mag_top = body([(1325, 430), (1542, 430), (1542, 508), (1325, 508)], -3.8, 3.8, 0.0)
    part("mag", body(MAG_BODY, -5.3, 5.3, 0.75, m=2), c_mag_top)
    # Steel floorplate with front lip (px=1332..1722, py=1142..1166)
    part("magbase", body([(1332, 1142, 0.6), (1720, 1138, 0.6), (1722, 1162, 0.6), (1334, 1166, 0.6)], -6.0, 6.0, 0.40))
    # Iconic TT-33 magazine bottom lanyard D-loop (px=1492..1566, py=1160..1212)
    lany_m = [
        (0.0, 1158, 1502), (0.0, 1188, 1504), (0.0, 1206, 1528),
        (0.0, 1188, 1552), (0.0, 1158, 1554),
    ]
    T.append("magbase_9 = tube([%s],r=1.35,segs=10)" % ",".join(
        "(%.3f,%.3f,%.3f)" % (G3(p_, v)[0], -x, G3(p_, v)[1]) for x, v, p_ in lany_m
    ))
    # Follower & bottlenecked 7.62x25mm Tokarev brass cartridge seated in feed lips!
    part("follow", body([(1342, 508), (1528, 508), (1528, 528), (1342, 528)], -3.6, 3.6, 0.3))
    z_rd, y_rd = G3(1434, 486)
    part("round", turn(y_rd, [
        (z_rd - 15.5, 4.95), (z_rd - 14.6, 4.95), (z_rd - 14.0, 4.25), (z_rd - 13.0, 4.25),
        (z_rd - 12.4, 4.95), (z_rd + 2.5,  4.80),   # brass body
        (z_rd + 4.8,  4.18), (z_rd + 8.5,  4.15),   # iconic 7.62x25 bottleneck shoulder & neck!
        (z_rd + 11.5, 3.90), (z_rd + 15.5, 3.10),   # copper FMJ bullet ogive
        (z_rd + 18.0, 1.50), (z_rd + 18.8, 0.35),
    ], 18))

    return "\n".join(T) + "\n"


# --------------------------------------------------------------------------- Clean solid World LODs (800 / 320 / 130 tris)

def script_world(level):
    """Clean solid 4-LOD carried world meshes in Sculta:
    LOD0 (<5m & Equipment screen, ~1,700-2,000t / ~2,200-2,800v): bored muzzle, notched sights, scalloped slide, wide cocking flutes, wire clip, beveled grips + medallions + lanyard loops
    LOD1 (5-12m, ~750t): recessed ejection port, barrel, controls, hammer, beveled grips + medallions
    LOD2 (12-25m, ~310t): mid-distance silhouette (hollow trigger guard, sights, hammer, barrel, grips)
    LOD3 (>25m, ~115t): ultra-light far silhouette
    """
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

    n_arc = (18, 12, 7, 5)[level]
    SW = 10.60
    SY_BOT = YP(252)
    SY_C = 55.15

    def s_sec(sh=0.0):
        w = SW - sh
        return [(w, SY_BOT + sh)] + [
            (w * math.cos(math.pi * k / n_arc), SY_C + w * math.sin(math.pi * k / n_arc))
            for k in range(n_arc + 1)
        ] + [(-w, SY_BOT + sh)]

    # --- Slide
    c_sl_r = body([(1650, 65), (1830, 65), (1830, 265), (1788, 255), (1755, 155), (1685, 84)], -14, 14, 0.0, n=1)
    if level == 0:
        sl = along([(ZP(1790), s_sec(0.0)), (ZP(60), s_sec(0.0)), (ZP(58), s_sec(0.42))])
        c_ep = body([(785, 65), (1085, 65), (1085, 166, 2.0), (785, 166, 2.0)], -1.8, 15.0, 0.25, n=2)
        scal = [(40, 200), (415, 206, 8.0), (458, 250, 3.0), (458, 330), (40, 330)]
        # 7 iconic wide WW2 flutes carved in 3D on LOD0!
        fl_cuts = []
        for wpx in (1338, 1394, 1450, 1506, 1562, 1618, 1674):
            poly = pill_zy(ZP(wpx), YP(234), YP(114), 1.35, n=3)
            fl_cuts.append(cut_(poly, -SW - 0.1, -SW + 0.80, 0.20, px=False))
            fl_cuts.append(cut_(poly,  SW + 0.1,  SW - 0.80, 0.20, px=False))
        part("slide", sl, c_sl_r, c_ep, cut_(scal, -11.6, -7.2, 0.35, n=1), cut_(scal, 11.6, 7.2, 0.35, n=1), *fl_cuts)
        part("slide", along([(ZP(458), circ(0.0, PLUG_Y, 6.9, 14)), (ZP(58), circ(0.0, PLUG_Y, 6.9, 14))]))
        brl_o = turn(BORE_Y, [(ZP(1092), 7.75), (ZP(785), 7.75), (ZP(772), 6.55), (ZP(52), 6.55), (ZP(48), 6.15)], 18)
        part("barrel", brl_o, turn(BORE_Y, [(ZP(140), 3.95), (ZP(44), 4.5)], 12))
        part("bushing", turn(BORE_Y, [(ZP(62), 8.5), (ZP(50), 8.0)], 18), turn(BORE_Y, [(ZP(70), 6.7), (ZP(42), 6.7)], 14))
        part("plug", turn(PLUG_Y, [(ZP(75), 4.95), (ZP(52), 4.5)], 12))
        part("extr", body([(1088, 152), (1338, 152), (1338, 174), (1088, 174)], 8.6, 10.65, 0.2, n=1))
        rs_b = body([(1500, 86), (1522, 27, 0.6), (1546, 27, 0.6), (1570, 86)], -5.8, 5.8, 0.3, n=2)
        part("rsight", rs_b, "box(14.0,2.2,4.0) | move(%.3f,0,%.3f)" % (ZP(1534), YP(27) - 0.6))
        part("fsight", body([(120, 86), (144, 57, 2.0), (176, 57, 1.5), (192, 86)], -1.0, 1.0, 0.2, n=2))
    elif level == 1:
        sl = along([(ZP(1790), s_sec(0.0)), (ZP(60), s_sec(0.0)), (ZP(58), s_sec(0.40))])
        c_ep = body([(788, 68), (1082, 68), (1082, 166), (788, 166)], -1.5, 14.0, 0.0, n=1)
        part("slide", sl, c_sl_r, c_ep)
        part("slide", along([(ZP(458), circ(0.0, PLUG_Y, 6.8, 10)), (ZP(58), circ(0.0, PLUG_Y, 6.8, 10))]))
        part("barrel", turn(BORE_Y, [(ZP(1088), 7.6), (ZP(785), 7.6), (ZP(772), 6.5), (ZP(48), 6.2)], 12))
        part("rsight", body([(1502, 84), (1522, 27), (1548, 27), (1568, 84)], -5.8, 5.8, 0.0, n=1))
        part("fsight", body([(124, 84), (146, 57), (176, 57), (190, 84)], -1.0, 1.0, 0.0, n=1))
    elif level == 2:
        part("slide", along([(ZP(1790), s_sec(0.0)), (ZP(58), s_sec(0.0))]), c_sl_r)
        part("slide", along([(ZP(458), circ(0.0, PLUG_Y, 6.7, 7)), (ZP(58), circ(0.0, PLUG_Y, 6.7, 7))]))
        part("barrel", turn(BORE_Y, [(ZP(75), 6.5), (ZP(48), 6.2)], 8))
        part("rsight", body([(1506, 82), (1524, 28), (1546, 28), (1564, 82)], -5.5, 5.5, 0.0, n=1))
        part("fsight", body([(126, 84), (148, 58), (174, 58), (188, 84)], -1.0, 1.0, 0.0, n=1))
    else:
        part("slide", along([(ZP(1790), s_sec(0.0)), (ZP(58), s_sec(0.0))]))

    # --- Frame + trigger guard + grip
    FR_SIMP = [
        (456, 252), (1784, 252), (1802, 290), (1784, 336), (1652, 446),
        (1742, 1085), (1734, 1138), (1344, 1142), (1264, 718), (1152, 632),
        (1148, 378), (805, 376), (456, 368),
    ]
    part("frame", body(FR_SIMP, -8.8, 8.8, 0.65 if level == 0 else (0.45 if level == 1 else 0.0), n=2 if level == 0 else 1))

    if level <= 2:
        n_tg = (3, 2, 1)[level]
        TG_O = [(785, 368), (1180, 374), (1180, 636), (960, 642, 10.0), (836, 560, 12.0), (812, 434, 10.0)]
        TG_I = [(860, 398, 6.0), (1135, 398, 6.0), (1135, 608, 6.0), (965, 614, 8.0), (866, 540, 8.0), (848, 438, 8.0)]
        part("frame", body(TG_O, -5.0, 5.0, 0.7 if level == 0 else 0.0, n=n_tg), body(TG_I, -8.0, 8.0, 0.0, n=n_tg))
        part("trigger", body([(1042, 392), (1134, 392), (1162, 510), (1124, 606), (1016, 612)], -3.1, 3.1, 0.45 if level == 0 else 0.0, n=2 if level == 0 else 1))
        hz_c, hy_c = HAMMER_PIVOT[2] - 19.6, HAMMER_PIVOT[1] - 0.5
        part("hammer", body(circ(hz_c, hy_c, 6.6, (16, 10, 6)[level]), -2.8, 2.8, 0.4 if level == 0 else 0.0, n=1, px=False))
    else:
        part("frame", body([(805, 370), (1176, 374), (1176, 636), (885, 626), (812, 480)], -4.6, 4.6, 0.0, n=1))

    # Controls on LOD0 & LOD1
    if level <= 1:
        b_c = 0.4 if level == 0 else 0.0
        part("sstop", body([(954, 272), (1270, 264), (1272, 310), (966, 334)], -12.2, -8.6, b_c, n=1))
        part("pin", pin_(1224, 560, [(-8.2, 3.5), (-11.4, 3.3)], 12 if level == 0 else 8))
        part("magbase", body([(1336, 1142), (1718, 1138), (1720, 1164), (1338, 1166)], -5.9, 5.9, 0.3 if level == 0 else 0.0, n=1))
    if level == 0:
        part("clip", body([(960, 294), (1182, 294), (1182, 318), (960, 318)], 8.6, 10.1, 0.2, n=1))
        part("pin", pin_(986, 302, [(8.4, 2.4), (10.5, 2.0)], 10))
        lany_m = [(0.0, 1158, 1502), (0.0, 1188, 1504), (0.0, 1206, 1528), (0.0, 1188, 1552), (0.0, 1158, 1554)]
        T.append("magbase_9 = tube([%s],r=1.35,segs=6)" % ",".join("(%.3f,%.3f,%.3f)" % (G3(p_, v)[0], -x, G3(p_, v)[1]) for x, v, p_ in lany_m))

    # Grip panels + medallion on LOD0 & LOD1
    GP_S = [(1278, 395), (1558, 395), (1702, 1088), (1402, 1096)]
    for s in (-1, 1):
        x0, x1 = (8.7, 11.3) if s > 0 else (-11.3, -8.7)
        part("grip", body(GP_S, x0, x1, 1.0 if level == 0 else (0.85 if level == 1 else 0.0), m=2 if level == 0 else 1, n=1))
        if level <= 1:
            part("medallion", pin_(1482, 725, [(s * 10.6, 11.3), (s * 11.9, 11.0)], 20 if level == 0 else 12))

    return "\n".join(T) + "\n"


# --------------------------------------------------------------------------- Build hook (for bake.py / look.py)

def build(level):
    """Return list of Part(name, v, f) objects for bake.py / look.py."""
    import sculta as SC
    if level < 0:
        glb = _HERE / "work" / "tokarev.glb"
    else:
        glb = _HERE / "work" / f"tokarev_lod{level}.glb"
    return [Part(n, v, f) for n, v, f in SC.load(str(glb))]


# --------------------------------------------------------------------------- Procedural WW2 TT-33 surface paint

def _star_mask(du, dv, r_out, r_in):
    """Signed distance / filled mask for a classic 5-pointed Soviet star pointing UP (+v)."""
    ang = np.arctan2(dv, du)  # 0 = +u, pi/2 = +v (top point!)
    # Shift so angle 0 is straight up (+pi/2)
    a = (ang - math.pi / 2.0) % (2.0 * math.pi)
    sec = 2.0 * math.pi / 5.0
    t = np.abs((a % sec) - sec * 0.5) / (sec * 0.5)  # 0 at inner valley, 1 at outer tip
    # Exact straight-edge polygon radius at local angle phi = (1 - t) * (sec/2)
    phi = (1.0 - t) * (sec * 0.5)
    # Line connecting (r_out, 0) to (r_in * cos(sec/2), r_in * sin(sec/2))
    x0, y0 = r_out, 0.0
    x1, y1 = r_in * math.cos(sec * 0.5), r_in * math.sin(sec * 0.5)
    # Ray (r*cos(phi), r*sin(phi)) intersects segment (x0,y0)->(x1,y1)
    dx, dy = x1 - x0, y1 - y0
    denom = np.cos(phi) * dy - np.sin(phi) * dx
    r_edge = (x0 * dy - y0 * dx) / np.where(np.abs(denom) > 1e-6, denom, 1e-6)
    r = np.hypot(du, dv)
    return r, r_edge


def paint(p, n, ids, names, AO, edge, noise):
    """WW2 Soviet 1941 Tula Tokarev TT-33: worn wartime Soviet blued steel with subtle
    brownish-plum patina & bright machined edge wear, bare steel chamber hood & trigger,
    black vertically-ribbed bakelite grips with raised 5-pointed Soviet star & CCCP medallion,
    Tula star + 1941 rollmarks."""
    import surf as SF
    import sculta as SC
    import surface_maps as SM

    noise = SF.par(noise)
    show = SM.Shown(globals().get("SHOWN"))                                                            # for the normal and the specular map (tools/hand_maps.py)
    def is_(*q):
        return np.isin(ids, [names.index(s) for s in q if s in names])

    x, y, z = p[..., 0], p[..., 1], p[..., 2]
    is_grip = is_("grip")
    is_med = is_("medallion")
    is_br = is_("round")
    is_bare = is_("barrel", "fpin")
    is_mag = is_("mag", "magbase", "follow")
    is_dk = is_("core")
    is_trig = is_("trigger")
    is_ctrl = is_("hammer", "sstop", "clip", "bushing", "plug", "fsight", "rsight", "extr", "slpin", "pin")

    # Lift baked AO on parts that sit enclosed during bake but become exposed during firing/reload!
    AO_eff = AO.copy()
    AO_eff[is_mag] = np.maximum(AO_eff[is_mag], 0.74)
    AO_eff[is_br] = np.maximum(AO_eff[is_br], 0.80)
    r_bore = np.hypot(x, y - BORE_Y * 1e-3)
    in_bore = is_("barrel") & (r_bore < 0.0044) & (z > 0.035)
    AO_eff[is_("barrel") & ~in_bore] = np.maximum(AO_eff[is_("barrel") & ~in_bore], 0.76)

    # Authentic WW2 Soviet Tula TT-33 steel palette (look at tt33_side.jpg & tt33_right.jpg!):
    # - Deep worn blue-black slide with subtle warm plum/oil-patina variation
    # - Slightly warmer charcoal-blued frame (sub-part material contrast like RH!)
    # - Darker satin-blued controls & extractor
    # - Brighter polished-blued/worn steel trigger & contrasting blued magazine
    c = np.zeros(p.shape)
    c[:] = (43, 46, 51)                # wartime Soviet blued slide
    c[is_("frame")] = (50, 51, 53)     # slightly warmer worn frame steel
    c[is_ctrl] = (36, 39, 44)          # darker blued controls/sights/hammer/clip
    c[is_trig] = (68, 69, 71)          # lighter worn bare-ish steel trigger (just like tt33_side.jpg!)
    c[is_mag] = (58, 62, 68)           # distinct blued-steel magazine (readable during reload!)

    # Real geometric distance to every convex edge for crisp worn-steel highlights!
    glb = _HERE / "work" / "tokarev.glb"
    P_parts = [type("P", (), {"v": v, "f": f})() for _, v, f in SC.load(str(glb))]
    d = SF.edges(str(_HERE), P_parts, p, deg=22, reach=0.0014)

    # Apply RH-grade mottled patina, bold broken edge wear, scratches & baked studio specular!
    m_steel = ~(is_grip | is_med | is_br | is_bare | is_dk)
    blank = c.copy()
    c = SF.metal(c, p, n, AO_eff, d, noise, m_steel, sheen=1.24, keep=show.kept)
    show.steel(m_steel, blank, np.where(is_ctrl, .38, .42), AO_eff)

    # Bare machined steel chamber hood + oiled blued-worn outer barrel!
    if is_bare.any():
        hood = is_bare & (z < 0.022) & ~in_bore
        muzz = is_bare & ~hood & ~in_bore
        if hood.any():
            c[hood] = SF.bare(p[hood], n[hood], AO_eff[hood], d[hood], noise) * 0.90
            show.bright(hood, p, AO_eff, noise)
        if muzz.any():
            c[muzz] = SF.bare(p[muzz], n[muzz], AO_eff[muzz], d[muzz], noise) * 0.72
            show.bright(muzz, p, AO_eff, noise, light=.40)
        if in_bore.any():
            c[in_bore] = (14, 14, 16)
            show.tell(in_bore, .03, .7)

    # Magazine witness holes on both sides of the 8-round TT-33 magazine (like stock & real TT-33!)
    if is_mag.any():
        for k_h in range(5):
            px_h = 1425 + k_h * 34
            py_h = 620 + k_h * 92
            zh, yh = G3(px_h, py_h)
            dist_h = np.hypot(z - zh * 1e-3, y - yh * 1e-3)
            hole = is_mag & (np.abs(n[..., 0]) > 0.7) & (dist_h < 0.0018)
            c[hole] = (14, 14, 15)
            show.tell(hole, .02, .8, .25)
            rim = is_mag & (np.abs(n[..., 0]) > 0.7) & (dist_h >= 0.0018) & (dist_h < 0.0024)
            c[rim] = c[rim] * 1.30

    # Bottlenecked 7.62x25mm Tokarev brass casing + copper-jacketed FMJ bullet
    if is_br.any():
        z_rd, _ = G3(1434, 486)
        tip = is_br & (z > (z_rd + 8.5) * 1e-3)
        q = (0.85 + 0.20 * noise(p[is_br], 260, 3))[:, None] * (0.45 + 0.55 * AO_eff[is_br])[:, None]
        c[is_br] = np.where(tip[is_br][:, None], (164, 98, 64), (192, 152, 78)) * q
        show.brass(is_br, np.where(tip[is_br][:, None], (164, 98, 64), (192, 152, 78)).astype(float), p, AO_eff, noise)

    # -------------------------------------------------------------------------
    # ICONIC SOVIET TT-33 BLACK RIBBED BAKELITE GRIP PANELS
    # Deep glossy-satin vertical parallel grooves aligned with the 12-deg grip slant,
    # crisp smooth recessed border, subtle warm charcoal bakelite specular sheen!
    # -------------------------------------------------------------------------
    ang_g = math.radians(8.5)
    mz, my = G3(1482, 725)
    mz_m, my_m = mz * 1e-3, my * 1e-3

    if is_grip.any():
        pg, ng, aog, dg = p[is_grip], n[is_grip], AO_eff[is_grip], d[is_grip]
        # u_g runs across the ribs (perpendicular to grip spine), v_g runs along the grip
        u_g = (pg[:, 2] - mz_m) * math.cos(ang_g) - (pg[:, 1] - my_m) * math.sin(ang_g)
        v_g = (pg[:, 2] - mz_m) * math.sin(ang_g) + (pg[:, 1] - my_m) * math.cos(ang_g)
        r_med = np.hypot(pg[:, 2] - mz_m, pg[:, 1] - my_m)
        # Ribbed field stays nicely inside the panel border (dg > 1.05 mm, since SF.edges reach=1.4 mm!) and outside medallion ring
        in_rib = (np.abs(ng[:, 0]) > 0.78) & (dg > 0.0011) & (r_med > 0.0114)
        border_groove = (np.abs(ng[:, 0]) > 0.78) & (dg > 0.0008) & (dg <= 0.0012) & (r_med > 0.0114)
        # ~19 sharp parallel vertical ribs across the ~34 mm panel width (period ~1.78 mm -> freq 560/m)
        ph = (u_g * 560.0) % 1.0  # 0..1 across each rib
        # Sculpted rounded-V rib profile with strong glossy directional bakelite highlights (like tt33_side.jpg!)
        ridge = 1.0 - np.abs(ph - 0.5) * 2.0        # 0 in trough, 1 on ridge crest
        slope = np.where(ph < 0.5, 1.45, 0.42)      # crisp lit side vs deep black trough!
        rib_val = np.where(in_rib, (0.14 + 1.08 * (ridge ** 0.75)) * slope, 0.76)
        rib_val = np.where(border_groove, 0.25, rib_val)
        crest_hi = np.where(in_rib, np.clip((ridge - 0.55) / 0.45, 0, 1) ** 1.4 * 0.62, 0.0)
        edge_hi = SF.ss(0.0014, 0.0001, dg) * 0.36
        n_var = 0.88 + 0.20 * noise(pg, 140, 7)
        # Rich glossy-black Soviet bakelite with unmistakable silver-grey specular rib crests!
        base = np.array([42.0, 41.0, 40.0]) * (rib_val * n_var)[:, None]
        base = base * (1.0 - (crest_hi + edge_hi)[:, None]) + np.array([138.0, 134.0, 128.0]) * (crest_hi + edge_hi)[:, None]
        spec = SF._studio_spec(ng, np.full(len(pg), 0.34)) * np.clip(aog, 0, 1)
        show.tell(is_grip, .15 * (.85 + .3 * noise(pg, 140, 7)) * aog ** .8, .40 + .10 * edge_hi, np.where(in_rib, .30 * (1 - np.clip(ridge * 1.2, 0, 1)), np.where(border_groove, .15, 0)))
        c[is_grip] = base * ((0.42 + 0.58 * np.clip(aog, 0, 1) ** 1.02) * (0.95 + 0.20 * ng[:, 1]))[:, None] + (spec * 30.0)[:, None] * np.array([0.96, 0.98, 1.02])

    # -------------------------------------------------------------------------
    # ICONIC RAISED CIRCULAR SOVIET 5-POINTED STAR & "C C C P" MEDALLION!
    # -------------------------------------------------------------------------
    if is_med.any():
        pm, nm, aom, dm = p[is_med], n[is_med], AO_eff[is_med], d[is_med]
        # Local 2D coordinates on medallion face (+u right on screen when viewing each flank, +v up!)
        sgn_x = np.where(pm[:, 0] >= 0, 1.0, -1.0)
        du = (pm[:, 2] - mz_m) * sgn_x     # upright on BOTH left and right flanks!
        dv = (pm[:, 1] - my_m)
        r_m = np.hypot(du, dv)
        face = np.abs(nm[:, 0]) > 0.72

        # Outer raised rim (9.6..11.2 mm), recessed dark dish, raised 5-pointed star outline (R_out=9.3, R_in=3.6),
        # central rivet boss (R=2.5 mm), and crisp CCCP letters between the star points!
        r_s, r_edge = _star_mask(du, dv, 0.0094, 0.0037)
        in_star = face & (r_s <= r_edge) & (r_s >= 0.0024)
        star_rim = face & (np.abs(r_s - r_edge) < 0.00080) & (r_s >= 0.0024)
        outer_ring = face & (r_m >= 0.0094) & (r_m <= 0.0110)
        inner_boss = face & (r_m < 0.0027)

        # Base dark bakelite dish with crisp high-contrast raised Soviet star & CCCP relief
        med_v = np.full(len(pm), 0.42)
        med_v = np.where(in_star, 0.96, med_v)
        med_v = np.where(star_rim, 1.85, med_v)
        med_v = np.where(outer_ring, 1.72, med_v)
        med_v = np.where(inner_boss, 1.55, med_v)

        # Subtle raised "C", "C", "C", "P" letters tucked in the 4 outer valleys around the star!
        letter_hi = np.zeros(len(pm))
        for ch, deg_a in (("C", 126.0), ("C", 54.0), ("C", 198.0), ("P", 342.0)):
            rad_a = math.radians(deg_a)
            lu = 0.0063 * math.cos(rad_a)
            lv = 0.0063 * math.sin(rad_a)
            sz = 0.0024
            m_box = face & (np.abs(du - lu) < sz) & (np.abs(dv - lv) < sz)
            if m_box.any():
                u_l = (du[m_box] - (lu - sz)) / (2.0 * sz)
                v_l = ((lv + sz) - dv[m_box]) / (2.0 * sz)
                t_l = SF.stamp(ch, u_l, v_l, 1.0)
                letter_hi[m_box] = np.maximum(letter_hi[m_box], t_l)

        med_v = np.where(letter_hi > 0.2, 1.85, med_v)
        # Bevel edge highlight + bakelite sheen
        edge_hi = SF.ss(0.0012, 0.0001, dm) * 0.40
        n_var = 0.88 + 0.18 * noise(pm, 180, 5)
        base_m = np.array([48.0, 47.0, 46.0]) * (med_v * n_var)[:, None]
        base_m = base_m * (1.0 - edge_hi[:, None]) + np.array([142.0, 138.0, 132.0]) * edge_hi[:, None]
        spec = SF._studio_spec(nm, np.full(len(pm), 0.34)) * np.clip(aom, 0, 1)
        show.tell(is_med, .15 * aom ** .8, .40, np.where(face, .16 * (1 - np.clip((med_v - .42) / .54, 0, 1)), 0))
        c[is_med] = base_m * ((0.42 + 0.58 * np.clip(aom, 0, 1)) * (0.95 + 0.22 * nm[:, 1]))[:, None] + (spec * 32.0)[:, None]

    # -------------------------------------------------------------------------
    # AUTHENTIC 1941 TULA ROLLMARKS (left frame above grip + top of slide!)
    # -------------------------------------------------------------------------
    is_fr = is_("frame")
    a_f, b_f = G3(1340, 286), G3(1630, 314)
    kf = is_fr & (n[..., 0] < -0.85) & (z < a_f[0] * 1e-3) & (z > b_f[0] * 1e-3) & (y < a_f[1] * 1e-3) & (y > b_f[1] * 1e-3)
    if kf.any():
        u_ = (a_f[0] * 1e-3 - z[kf]) / ((a_f[0] - b_f[0]) * 1e-3)
        v_ = (a_f[1] * 1e-3 - y[kf]) / ((a_f[1] - b_f[1]) * 1e-3)
        t = SF.stamp("PM 556  *  1941", u_, v_, (a_f[0] - b_f[0]) / (a_f[1] - b_f[1]))
        # Crisp bright-edged stamped serial (just like tt33_side.jpg!)
        show.deeper(kf, .12 * t)
        c[kf] = c[kf] * (1.0 - 0.42 * t[:, None]) + np.array([115.0, 118.0, 120.0]) * (0.42 * t[:, None])

    # Top of slide behind ejection port: 1941 Tula arsenal stamp!
    is_sl = is_("slide")
    z_top_a, z_top_b = ZP(1150) * 1e-3, ZP(1310) * 1e-3
    kt = is_sl & (n[..., 1] > 0.85) & (z < z_top_a) & (z > z_top_b) & (np.abs(x) < 0.0042)
    if kt.any():
        u_ = (z_top_a - z[kt]) / (z_top_a - z_top_b)
        v_ = (0.0042 - x[kt]) / 0.0084                  # read with the muzzle at the left
        t = SF.stamp("PM 556  1941", u_, v_, (z_top_a - z_top_b) / 0.0084)
        show.deeper(kt, .12 * t)
        c[kt] = c[kt] * (1.0 - 0.36 * t[:, None]) + np.array([18.0, 19.0, 20.0]) * (0.36 * t[:, None])

    c[is_dk] = (14, 14, 15)
    show.tell(is_dk, .02, .8)
    return c
