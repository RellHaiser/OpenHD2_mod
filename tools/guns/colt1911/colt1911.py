"""colt1911.py : WW2 Colt M1911A1 (.45 ACP) built with Sculta for HD2 (A1 remake of w_coltfpv.4ds / w_colt.4ds).

Calibrated to M1911A1.png (1530x958, muzzle left, tang right)
and matched 1:1 to stock w_coltfpv.4ds & #FPVColt*.5DS pivots.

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

# Frame grouping for w_coltfpv.4ds (stock #FPVColt* frame names!)
FRAMES = {
    "fpv": (
        (lambda p, n: (np.array(p, float), np.array(n, float))),
        {
            "fpv_weapon": None,
            "gunlock": [
                "slide", "fsight", "rsight", "bushing", "plug", "fpstop", "fpin", "extr",
            ],
            "hammer": ["hammer"],
            "cock": ["trigger"],
            "pojistka": ["sstop"],
            "magazine": ["mag", "magbase", "follow", "round"],
        },
    ),
    "world": (
        (lambda p, n: (np.array(p, float), np.array(n, float))),
        {"w_colt": None},
    ),
}

# --------------------------------------------------------------------------- Photo pixel -> mm mapping
# M1911A1.png (1530x958): muzzle x=0 -> z=+107.8 mm, tang x=1525 -> z=-107.8 mm; rear sight top y=0 -> y=+74.8 mm
K_MM = 215.6 / 1525.0  # 0.141377 mm/px
Z0_MM = 107.8
Y0_MM = 74.8

# Bore axis in mm (matches barrel center & stock blsdum/cardum/shdum)
BORE_Y = 58.6
PLUG_Y = 44.8

# Exact #FPVColtShot.5DS f=0 hammer pivot in gun space (mm)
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
    """Side cutter going in from surf to floor with a flared mouth so hollows get crisp edges."""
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


def slot_x(px, py, deg, w, l, x0, x1):
    """Screw-slot cutter along X at photo pixel (px, py)."""
    z, y = G3(px, py)
    return "box(%.3f,%.3f,%.3f) | rot(0,%.2f,0) | move(%.3f,%.3f,%.3f)" % (
        l, abs(x1 - x0), w, -deg, z, -(x0 + x1) / 2.0, y
    )


def rot_2d(pts, pivot, deg):
    """Rotate 2D (z, y) points counter-clockwise in (z, y) plane around pivot (pz, py)."""
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    pz, py = pivot
    return [(pz + (z - pz) * c - (y - py) * s, py + (z - pz) * s + (y - py) * c) for z, y in pts]


# --------------------------------------------------------------------------- Sculta model script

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
    # 1. SLIDE (gunlock) — slab sides, round top dome, 20 vertical serrations,
    #    front scallops, GI ejection port, rear firing pin stop, sights, bushing & plug
    # =========================================================================
    # Cross-section of slide in (x_right, y_up):
    # Flat sides at x = +-11.65 from y=45.6..60.2, cylindrical dome R=11.65 centered at y=59.35 -> top y=71.0
    SW = 11.65
    SY_BOT = 45.6
    SY_C = 59.35
    SR = SW

    def slide_sec(shrink=0.0, bot_y=SY_BOT):
        w = SW - shrink
        r = SR - shrink
        # Right half bottom -> arc top -> left half bottom
        pts = [(w, bot_y + shrink)]
        n_arc = 22
        for k in range(n_arc + 1):
            ang = math.pi * k / n_arc
            pts.append((r * math.cos(ang), SY_C + r * math.sin(ang)))
        pts.append((-w, bot_y + shrink))
        return pts

    # Front lower recoil-spring tunnel below slide (from dustcover step px=316 to muzzle px=24)
    # Only spans the lower half (y <= 52.5) so it never creates a vertical seam across the upper slide dome!
    def slide_nose_sec(shrink=0.0):
        r_bot = 7.4 - shrink * 0.7
        pts = [(r_bot, 52.5), (-r_bot, 52.5), (-r_bot, 46.2)]
        for k in range(1, 12):
            ang = math.pi + math.pi * k / 12.0
            pts.append((r_bot * math.cos(ang), PLUG_Y + r_bot * math.sin(ang)))
        pts.append((r_bot, 46.2))
        return pts

    z_sl_front = ZP(24)    # +104.4 mm
    z_sl_rear = ZP(1322)   # -79.1 mm (bottom rear of slide)

    # Main slide body (extruded cleanly from rear to muzzle with zero mid-slide seams!)
    sl_main = along([
        (z_sl_rear - 4.0, slide_sec(0.0)),
        (z_sl_front - 0.5, slide_sec(0.0)),
        (z_sl_front, slide_sec(0.45)),
    ])
    # Lower front recoil-spring housing tunnel (z=+63.1..+104.4, tucked cleanly under slide sides)
    z_nose_back = ZP(316)  # +63.1 mm
    sl_nose = along([
        (z_nose_back, slide_nose_sec(0.0)),
        (z_sl_front - 0.5, slide_nose_sec(0.0)),
        (z_sl_front, slide_nose_sec(0.40)),
    ])
    sl_raw = tmp(sl_main)
    sl_n = tmp(sl_nose)
    sl_union = "%s | add(%s)" % (sl_raw, sl_n)

    # Cuts into the slide:
    # 1) Slanted rear face + chamfered top-rear edge (from px=1292,py=20 down to px=1336,py=215)
    c_sl_rear = body([(1286, 10), (1380, 10), (1380, 235), (1336, 225), (1324, 175), (1292, 27)], -20, 20, 0.0)
    # 2) Front nose side-scallop reliefs (classic M1911 angled step on both sides near muzzle px=18..330)
    scallop_poly = [(10, 146), (175, 148, 18), (274, 182, 16), (324, 206, 4), (324, 268), (10, 268)]
    c_scal_l = cut_(scallop_poly, -12.5, -7.8, 0.45)
    c_scal_r = cut_(scallop_poly, 12.5, 7.8, 0.45)
    # 3) Hollow interior bore / slide cavity (from muzzle to rear breech face z=-36, and bottom rail channel)
    c_bore = turn(BORE_Y, [(z_sl_front + 2.0, 8.2), (ZP(970), 8.2)], 24)
    c_plug_hole = turn(PLUG_Y, [(z_sl_front + 2.0, 5.75), (ZP(330), 5.75)], 20)
    c_under = body([(312, 126), (1330, 126), (1330, 240), (312, 240)], -8.8, 8.8, 0.0)
    # 4) Ejection port cutout on RIGHT side (+x) and upper-right dome (px=662..928, z=+14.2..-23.4)
    #    Classic GI port: lowered slightly on right side down to py=118 (y=+58.1), curving neatly across top right
    c_eport = body([(662, 16), (928, 16), (928, 118, 2.2), (662, 118, 2.2)], -1.2, 16.0, 0.35)
    # 5) 20 crisp vertical rear cocking serrations on BOTH sides (px=1016..1234, py=60..215)
    serr_cuts = []
    for i in range(20):
        px_s = 1018.0 + i * 11.2
        z_s = ZP(px_s)
        # Triangular/trapezoidal V-groove cut 0.75 mm deep into each side
        g_w = 0.72  # half width at surface
        serr_cuts.append(
            "box(%.3f,%.3f,%.3f) | rot(0,0,45) | move(%.3f,%.3f,%.3f)"
            % (g_w * 1.4, g_w * 1.4, 24.0, z_s, SW + 0.12, 54.0)
        )
        serr_cuts.append(
            "box(%.3f,%.3f,%.3f) | rot(0,0,45) | move(%.3f,%.3f,%.3f)"
            % (g_w * 1.4, g_w * 1.4, 24.0, z_s, -(SW + 0.12), 54.0)
        )
    # 6) Slide stop notch (px=868..914) & disassembly half-moon notch (px=608..652) on LEFT side (-x)
    c_ss_notch = body([(872, 185, 0.6), (912, 185, 0.6), (912, 220), (872, 220)], -13.0, -7.5, 0.0)
    c_dis_notch = pin_(630, 206, [(-13.0, 2.8), (-7.5, 2.8)], 14)
    # 7) Rear firing pin stop vertical mortise (at back of slide so rear face has realistic stepped detail!)
    c_fp_mortise = "box(4.0,8.2,17.5) | move(%.3f,0,%.3f)" % (z_sl_rear + 0.8, 56.8)

    part(
        "slide", sl_union,
        c_sl_rear, c_scal_l, c_scal_r, c_bore, c_plug_hole, c_under, c_eport,
        c_ss_notch, c_dis_notch, c_fp_mortise, *serr_cuts,
    )

    # Firing pin stop plate + recessed firing pin tip + extractor rear disk (high visibility in FPV!)
    part("fpstop", "box(2.2,7.6,16.8) | move(%.3f,0,%.3f)" % (z_sl_rear + 1.8, 56.8))
    part("fpin", turn(BORE_Y, [(z_sl_rear - 0.1, 1.35), (z_sl_rear + 2.8, 1.35)], 16))
    part("extr", along([(z_sl_rear + 0.2, circ(6.1, BORE_Y + 0.8, 1.85, 16)), (z_sl_rear + 4.0, circ(6.1, BORE_Y + 0.8, 1.85, 16))]))

    # Barrel bushing (muzzle face collar + lower lug around recoil spring plug)
    b_flange = turn(BORE_Y, [(z_sl_front - 1.0, 9.4), (z_sl_front + 1.8, 9.4), (z_sl_front + 2.4, 8.8)], 32)
    b_lug = body([(12, 108), (34, 108), (34, 214), (12, 214)], -5.2, 5.2, 0.35)
    b_u = "%s | add(%s)" % (tmp(b_flange), tmp(b_lug))
    part("bushing", b_u, turn(BORE_Y, [(z_sl_front - 4.0, 7.45), (z_sl_front + 4.0, 7.45)], 28),
         turn(PLUG_Y, [(z_sl_front - 4.0, 5.5), (z_sl_front + 4.0, 5.5)], 20))

    # Recoil spring plug (below muzzle)
    part("plug", turn(PLUG_Y, [(z_sl_front - 14.0, 5.45), (z_sl_front + 1.6, 5.45), (z_sl_front + 2.2, 4.9)], 24))

    # Front sight (narrow rounded GI blade, px=34..102, top py=10 -> y=+73.4 mm)
    part("fsight", body([(36, 36), (56, 13, 2.2), (82, 13, 1.8), (104, 34)], -0.95, 0.95, 0.22))

    # Rear sight (GI dovetailed trapezoid at px=1192..1250, top py=0 -> y=+74.8 mm, with square U-notch!)
    rs_base = body([(1192, 34), (1200, 22, 0.4), (1244, 22, 0.4), (1252, 34)], -7.6, 7.6, 0.35)
    rs_blade = body([(1202, 24), (1216, 0, 0.8), (1230, 0, 0.8), (1244, 24)], -6.4, 6.4, 0.35)
    rs_u = "%s | add(%s)" % (tmp(rs_base), tmp(rs_blade))
    # Aiming notch: 2.3 mm wide, 2.6 mm deep right on centerline x=0
    c_notch = "box(14.0,2.3,4.2) | move(%.3f,0,%.3f)" % (ZP(1222), YP(0) - 0.5)
    part("rsight", rs_u, c_notch)

    # =========================================================================
    # 2. BARREL (part of fpv_weapon — bare/blued steel with crowned muzzle & curved chamber hood)
    # =========================================================================
    # Outer barrel from chamber (z=-26) to protruding muzzle crown (z=+107.8)
    # Realistic cylindrical chamber hood (R=8.3 mm centered at BORE_Y=58.6 -> top at y=66.9 mm, recessed cleanly inside slide dome!)
    brl_outer = turn(BORE_Y, [
        (ZP(935), 8.35),    # rear chamber hood
        (ZP(672), 8.35),    # chamber front step
        (ZP(662), 7.32),    # barrel cylinder
        (ZP(4), 7.32),      # muzzle protruding ~3mm past slide
        (ZP(0), 6.95),      # crowned muzzle rim
    ], 32)
    # Deeply hollowed .45 ACP bore (11.43 mm ID -> R=5.72) with 11-deg muzzle crown
    c_brl_bore = turn(BORE_Y, [(ZP(420), 5.72), (ZP(8), 5.72), (ZP(-4), 6.28)], 24)
    part("barrel", brl_outer, c_brl_bore)
    # Dark interior bore plug & recoil spring guide rod
    part("core", turn(BORE_Y, [(ZP(430), 5.8), (ZP(350), 5.8)], 18))
    part("core", turn(PLUG_Y, [(ZP(650), 4.2), (ZP(330), 4.2)], 14))

    # =========================================================================
    # 3. FRAME (fpv_weapon) — dustcover, trigger guard with finger scallops,
    #    grip frame, hollow mag well, arched mainspring housing, beavertail grip safety,
    #    thumb safety, plunger tube, mag catch, pins
    # =========================================================================
    # Dustcover (semi-circular bottom, flat sides +-9.7 mm, px=316..670)
    def dc_sec(shrink=0.0):
        w = 9.7 - shrink
        r = w
        pts = [(w, 46.8), (-w, 46.8)]
        for k in range(17):
            ang = math.pi + math.pi * k / 16.0
            pts.append((r * math.cos(ang), 45.2 + r * math.sin(ang)))
        return pts

    part("frame", along([
        (ZP(675), dc_sec(0.0)),
        (ZP(321), dc_sec(0.0)),
        (ZP(316), dc_sec(0.45)),
    ]), turn(PLUG_Y, [(ZP(300), 6.0), (ZP(660), 6.0)], 18))

    # Main receiver & grip frame outline (px=625..1495, from dustcover junction to heel of grip)
    FRAME_PROF = [
        (610, 206),
        (1345, 206),
        (1366, 240, 3.0),
        (1402, 260, 4.0),
        (1476, 270, 2.5),  # base of tang (beavertail added separately as grip safety)
        (1425, 315, 6.0),
        (1375, 355, 8.0),  # web of hand curve
        (1360, 430, 8.0),
        (1408, 560, 8.0),  # rear strap above mainspring housing
        (1510, 865, 6.0),  # arched mainspring housing lower curve
        (1512, 916, 3.0),  # heel corner
        (1176, 954, 2.5),  # front bottom of grip
        (1062, 540, 8.0),  # front strap
        (986, 492, 6.0),   # bottom behind trigger guard
        (895, 496, 4.0),   # rear of trigger guard junction
        (890, 310),        # inside rear of trigger guard
        (720, 310),        # inside top of trigger guard
        (666, 318, 5.0),   # front of trigger guard junction
        (625, 294, 4.0),   # dustcover step
    ]
    # M1911A1 finger-relief scallops cut behind trigger guard on BOTH sides!
    c_scallop_l = pin_(955, 405, [(-11.0, 9.2), (-8.8, 7.6)], 20)
    c_scallop_r = pin_(955, 405, [(11.0, 9.2), (8.8, 7.6)], 20)
    # Hollow magazine well cut straight up along the 19.6-deg grip axis!
    MW_POLY = [(1078, 540), (1330, 540), (1446, 965), (1200, 975)]
    c_magwell = body(MW_POLY, -6.6, 6.6, 0.0)
    # Frame rails extending above y=45.6 (inside slide)
    frame_body = body(FRAME_PROF, -9.6, 9.6, 0.75, m=2)
    frame_rails = body([(620, 174), (1325, 174), (1325, 215), (620, 215)], -8.4, 8.4, 0.25)
    part("frame", "%s | add(%s)" % (tmp(frame_body), tmp(frame_rails)), c_scallop_l, c_scallop_r, c_magwell)

    # Trigger guard (smooth curved loop, px=676..930, py=304..505)
    TG_OUT = [
        (665, 298), (740, 298), (925, 305), (930, 495),
        (865, 506, 8.0), (775, 506, 10.0), (710, 476, 14.0), (684, 412, 16.0), (684, 344, 12.0), (656, 304, 4.0),
    ]
    TG_IN = [
        (736, 326, 8.0), (882, 326, 8.0), (906, 395, 10.0), (885, 470, 9.0),
        (792, 480, 10.0), (732, 456, 12.0), (706, 398, 12.0), (714, 344, 10.0),
    ]
    part("frame", body(TG_OUT, -5.6, 5.6, 1.1, m=2), body(TG_IN, -8.0, 8.0, 0.0))

    # Grip safety & extended M1911A1 beavertail tang (px=1340..1525, py=252..580)
    GSAFE_PROF = [
        (1345, 246), (1440, 266, 4.0), (1515, 286, 2.2), (1525, 308, 2.0), (1492, 320, 3.0),
        (1425, 342, 6.0), (1388, 395, 8.0), (1412, 545, 4.0), (1392, 558, 2.0), (1350, 540), (1335, 330),
    ]
    part("gsafe", body(GSAFE_PROF, -7.2, 7.2, 1.2, m=2))

    # Arched M1911A1 mainspring housing (rear lower backstrap, px=1395..1525, py=565..924) with lanyard loop!
    MSH_PROF = [
        (1386, 566, 2.0), (1416, 570, 2.0), (1462, 680, 12.0), (1516, 845, 10.0),
        (1522, 908, 3.5), (1496, 922, 2.5), (1462, 916, 2.0), (1386, 610),
    ]
    part("msh", body(MSH_PROF, -7.4, 7.4, 1.5, m=2))
    # Lanyard loop at heel (px=1490, py=936)
    lany_pts = [
        (-4.0, 912, 1482), (-4.2, 934, 1485), (-2.6, 954, 1488),
        (2.6, 954, 1488), (4.2, 934, 1485), (4.0, 912, 1482),
    ]
    T.append("msh_9 = tube([%s],r=1.15,segs=8)" % ",".join(
        "(%.3f,%.3f,%.3f)" % (G3(p_, v)[0], -x, G3(p_, v)[1]) for x, v, p_ in lany_pts
    ))

    # Plunger tube on LEFT side (px=1004..1234, py=224, x=-9.6..-12.3)
    part("pin", along([
        (ZP(1234), circ(-10.8, YP(224), 2.1, 14)),
        (ZP(1004), circ(-10.8, YP(224), 2.1, 14)),
    ]))

    # Thumb safety on LEFT side (px=1232..1366, py=208..315)
    part("tsafe", body([(1234, 212, 1.5), (1325, 224, 2.0), (1358, 265, 2.5), (1345, 305, 2.5), (1296, 302, 2.5), (1245, 256, 2.0)], -12.8, -9.2, 0.55))
    # Checkered thumb shelf sticking out on left side
    part("tsafe", body([(1236, 214, 1.0), (1292, 236, 1.2), (1285, 254, 1.0), (1232, 230, 1.0)], -16.4, -11.5, 0.45))

    # Magazine release button (left side behind trigger guard px=998, py=452) + right-side lock screw
    part("pin", pin_(998, 452, [(-9.0, 4.1), (-12.6, 4.1), (-13.1, 3.6)], 20))
    part("screw", pin_(998, 452, [(9.0, 3.8), (10.3, 3.8), (10.6, 3.5)], 18), slot_x(998, 452, 25, 0.7, 7.0, 9.8, 12.0))

    # Frame pins (hammer pin, sear pin, mainspring housing pin, slide stop pin right end)
    for px_, py_, r_, x_out in (
        (1312, 250, 2.0, 10.2),   # hammer pin
        (1272, 292, 1.6, 10.1),   # sear pin
        (1450, 886, 1.9, 10.2),   # mainspring housing pin
    ):
        for s in (-1, 1):
            part("pin", pin_(px_, py_, [(s * 9.0, r_), (s * (x_out - 0.3), r_), (s * x_out, r_ * 0.75)], 14))
    # Slide stop pin flush-protruding on right side (+x)
    part("pin", pin_(962, 246, [(9.0, 2.5), (10.4, 2.5), (10.8, 1.8)], 16))

    # =========================================================================
    # 4. CHECKERED GRIP PANELS (left & right, dark reddish-brown WW2 bakelite/plastic)
    #    Full authentic M1911A1 width (parallel to front strap & backstrap!), beveled edges,
    #    countersunk slotted grip screws; +-12.5 mm total thickness -> zero finger clipping!
    # =========================================================================
    GRIP_POLY = [
        (1022, 272, 2.0), (1162, 240, 2.5), (1246, 256, 2.5),
        (1468, 864, 3.0), (1458, 892, 2.5),
        (1230, 930, 2.5), (1214, 914, 2.0),
    ]
    gs1 = (1152, 326)  # upper grip screw (centered in full-width panel)
    gs2 = (1332, 848)  # lower grip screw (centered in full-width panel)
    for s in (-1, 1):
        x_in, x_out = (s * 9.3, s * 12.5) if s > 0 else (s * 12.5, s * 9.3)
        c1 = pin_(gs1[0], gs1[1], [(s * 14.0, 4.6), (s * 11.4, 4.2)], 18)
        c2 = pin_(gs2[0], gs2[1], [(s * 14.0, 4.6), (s * 11.4, 4.2)], 18)
        part("grip", body(GRIP_POLY, x_in, x_out, 1.1, m=2), c1, c2)
        # Slotted grip screws sitting cleanly in the countersinks
        for gx, gy, deg in ((gs1[0], gs1[1], -42 * s), (gs2[0], gs2[1], 32 * s)):
            part(
                "screw",
                pin_(gx, gy, [(s * 9.5, 3.8), (s * 12.2, 3.8), (s * 12.55, 3.3)], 18),
                slot_x(gx, gy, deg, 0.85, 8.2, s * 11.7, s * 13.5),
            )

    # =========================================================================
    # 5. MOVING PARTS (exact stock frame names & pivots!)
    # =========================================================================
    # --- 5a. Trigger (`cock`, straight-pull M1911A1 short curved checkered trigger)
    TRIG_PROF = [
        (876, 322, 1.0), (918, 322, 1.0), (938, 366, 4.0), (936, 424, 4.0),
        (912, 466, 2.5), (878, 474, 1.5), (870, 464, 1.5),
        (898, 434, 6.0), (908, 396, 6.0), (898, 354, 6.0),
    ]
    part("trigger", body(TRIG_PROF, -3.5, 3.5, 0.65, m=2))

    # --- 5b. Slide stop (`pojistka`, left side at px=764..1000, py=224..285)
    SSTOP_PROF = [
        (766, 240, 3.5), (784, 224, 3.0), (910, 224, 1.5), (998, 222, 1.2),
        (1002, 268, 1.5), (924, 272, 2.0), (892, 280, 2.5), (784, 280, 3.5), (766, 260, 3.5),
    ]
    part("sstop", body(SSTOP_PROF, -12.6, -9.2, 0.55))
    # Raised serrated thumb pad on rear of slide stop
    part("sstop", body([(914, 232, 0.8), (996, 232, 0.8), (996, 262, 0.8), (914, 262, 0.8)], -14.4, -11.8, 0.40))

    # --- 5c. Hammer (`hammer`, classic M1911A1 spurred hammer)
    # Drawn in its UNCOCKED silhouette from M1911A1.png, then rotated BACK (+angle in (z,y) plane!)
    # by +50 deg around HAMMER_PIVOT so at #FPVColtShot f=0 (cocked) the spur curves cleanly back
    # above the beavertail tang (clearing the sights!), and on f=1 (-34 deg forward) it strikes the firing pin!
    HAM_UNCOCKED = rnd([
        (1294, 134, 1.5), (1326, 106, 3.0), (1368, 96, 3.0), (1414, 82, 2.5),
        (1442, 66, 1.8), (1452, 76, 1.5), (1428, 106, 3.0), (1388, 128, 3.0),
        (1366, 166, 3.0), (1358, 215, 2.0), (1328, 240, 3.0), (1294, 218, 2.0),
    ], n=3)
    ham_cocked = rot_2d(HAM_UNCOCKED, (HAMMER_PIVOT[2], HAMMER_PIVOT[1]), +50.0)
    # Add hammer spur side reliefs / crisp chamfer
    part("hammer", body(ham_cocked, -3.1, 3.1, 0.55, m=2, px=False))

    # --- 5d. Magazine (`magazine`: 7-round .45 ACP steel box mag, baseplate, follower & brass round!)
    # Slanted at 19.6 deg matching #FPVColtReload trajectory, tucked inside the hollow mag well!
    # Bottom sits just below grip heel at px=1162..1492, py=922..956
    MAG_BODY = [
        (1038, 380, 1.0), (1240, 380, 1.0),
        (1424, 922, 1.0), (1218, 944, 1.0),
    ]
    # Cut top feed-lip channel open slightly
    c_mag_top = body([(1040, 340), (1235, 340), (1235, 412), (1040, 412)], -4.2, 4.2, 0.0)
    part("mag", body(MAG_BODY, -5.8, 5.8, 0.85, m=2), c_mag_top)
    # Baseplate with classic M1911 front toe lip
    part("magbase", body([(1140, 944, 0.6), (1436, 916, 0.6), (1438, 932, 0.6), (1142, 958, 0.6)], -6.3, 6.3, 0.45))
    # Follower & top .45 ACP brass cartridge seated in feed lips!
    part("follow", body([(1058, 412), (1222, 412), (1222, 434), (1058, 434)], -4.1, 4.1, 0.3))
    z_rd, y_rd = G3(1140, 392)
    part("round", turn(y_rd, [
        (z_rd - 15.0, 5.95), (z_rd - 14.2, 5.95), (z_rd - 13.6, 5.15), (z_rd - 12.6, 5.15),
        (z_rd - 12.0, 5.95), (z_rd + 7.5, 5.85), (z_rd + 11.5, 5.60), (z_rd + 14.5, 4.40),
        (z_rd + 16.5, 2.30), (z_rd + 17.2, 0.50),
    ], 18))

    return "\n".join(T) + "\n"


def script_world(level):
    """Clean solid 4-LOD carried world meshes in Sculta:
    LOD0 (<5m & Equipment screen, ~1,700-2,000t / ~2,200-2,800v): full exterior detail (bored muzzle, notched sights, scalloped slide, bushing/plug, beveled controls, lanyard, screws)
    LOD1 (5-12m, ~780t): crisp exterior silhouette (recessed ejection port, bushing/plug, controls, hammer, beveled grips)
    LOD2 (12-25m, ~320t): mid-distance silhouette (hollow trigger guard, sights, hammer, barrel, grips)
    LOD3 (>25m, ~130t): ultra-light far silhouette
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

    n_arc = (20, 14, 8, 5)[level]
    SW, SY_BOT, SY_C = 11.65, 45.6, 59.35
    def s_sec(sh=0.0):
        w = SW - sh
        return [(w, SY_BOT + sh)] + [
            (w * math.cos(math.pi * k / n_arc), SY_C + w * math.sin(math.pi * k / n_arc))
            for k in range(n_arc + 1)
        ] + [(-w, SY_BOT + sh)]

    # --- Slide
    if level == 0:
        sl = along([(ZP(1322), s_sec(0.0)), (ZP(26), s_sec(0.0)), (ZP(24), s_sec(0.45))])
        c_sl_r = body([(1286, 10), (1380, 10), (1380, 235), (1336, 225), (1324, 175), (1292, 27)], -20, 20, 0.0, n=1)
        c_ep = body([(662, 16), (928, 16), (928, 118, 2.0), (662, 118, 2.0)], -1.2, 16.0, 0.25, n=2)
        scal = [(10, 148), (175, 150, 14), (274, 184, 12), (324, 206, 3), (324, 268), (10, 268)]
        part("slide", sl, c_sl_r, c_ep, cut_(scal, -12.5, -7.8, 0.35, n=2), cut_(scal, 12.5, 7.8, 0.35, n=2))
        part("slide", along([(ZP(316), circ(0.0, PLUG_Y, 7.35, 16)), (ZP(24), circ(0.0, PLUG_Y, 7.35, 16))]))
        brl_o = turn(BORE_Y, [(ZP(935), 8.35), (ZP(672), 8.35), (ZP(662), 7.32), (ZP(4), 7.32), (ZP(0), 6.95)], 20)
        part("barrel", brl_o, turn(BORE_Y, [(ZP(120), 5.7), (ZP(-4), 6.2)], 14))
        part("bushing", turn(BORE_Y, [(ZP(26), 9.3), (ZP(14), 8.8)], 20), turn(BORE_Y, [(ZP(40), 7.45), (ZP(0), 7.45)], 16))
        part("plug", turn(PLUG_Y, [(ZP(45), 5.45), (ZP(14), 5.0)], 14))
        rs_b = body([(1192, 34), (1216, 0, 0.6), (1230, 0, 0.6), (1252, 34)], -6.4, 6.4, 0.3, n=2)
        part("rsight", rs_b, "box(14.0,2.3,4.2) | move(%.3f,0,%.3f)" % (ZP(1222), YP(0) - 0.5))
        part("fsight", body([(36, 36), (56, 13, 2.0), (82, 13, 1.5), (104, 34)], -1.0, 1.0, 0.2, n=2))
    elif level == 1:
        sl = along([(ZP(1322), s_sec(0.0)), (ZP(26), s_sec(0.0)), (ZP(24), s_sec(0.45))])
        c_ep = body([(665, 18), (926, 18), (926, 118), (665, 118)], -1.0, 15.0, 0.0, n=1)
        part("slide", sl, c_ep)
        part("slide", along([(ZP(316), circ(0.0, PLUG_Y, 7.3, 10)), (ZP(24), circ(0.0, PLUG_Y, 7.3, 10))]))
        part("barrel", turn(BORE_Y, [(ZP(930), 8.2), (ZP(670), 8.2), (ZP(660), 7.2), (ZP(0), 7.0)], 12))
        part("plug", turn(PLUG_Y, [(ZP(45), 5.4), (ZP(14), 5.1)], 10))
        part("rsight", body([(1196, 34), (1214, 0), (1232, 0), (1248, 34)], -6.3, 6.3, 0.0, n=1))
        part("fsight", body([(38, 34), (58, 12), (82, 12), (102, 34)], -1.1, 1.1, 0.0, n=1))
    elif level == 2:
        part("slide", along([(ZP(1322), s_sec(0.0)), (ZP(24), s_sec(0.0))]))
        part("slide", along([(ZP(316), circ(0.0, PLUG_Y, 7.2, 8)), (ZP(24), circ(0.0, PLUG_Y, 7.2, 8))]))
        part("barrel", turn(BORE_Y, [(ZP(32), 7.2), (ZP(0), 7.0)], 8))
        part("rsight", body([(1200, 32), (1216, 0), (1232, 0), (1246, 32)], -6.0, 6.0, 0.0, n=1))
        part("fsight", body([(38, 34), (60, 12), (82, 12), (102, 34)], -1.1, 1.1, 0.0, n=1))
    else:
        part("slide", along([(ZP(1322), s_sec(0.0)), (ZP(24), s_sec(0.0))]))

    # --- Frame + trigger guard + grip
    FR_SIMP = [
        (316, 206), (1345, 206), (1410, 260), (1515, 290), (1495, 318),
        (1400, 360), (1405, 550), (1512, 870), (1500, 922),
        (1176, 954), (1062, 540), (960, 494), (885, 496),
        (885, 312), (685, 312), (625, 294), (316, 286),
    ]
    part("frame", body(FR_SIMP, -9.5, 9.5, 0.7 if level == 0 else (0.5 if level == 1 else 0.0), n=2 if level == 0 else 1))

    if level <= 2:
        n_tg = (3, 2, 1)[level]
        TG_O = [(670, 302), (922, 305), (924, 498), (775, 506, 8.0), (694, 456, 10.0), (680, 360, 10.0)]
        TG_I = [(724, 328, 6.0), (892, 328, 6.0), (892, 474, 6.0), (775, 478, 8.0), (716, 434, 8.0), (712, 355, 8.0)]
        part("frame", body(TG_O, -5.5, 5.5, 0.8 if level == 0 else 0.0, n=n_tg), body(TG_I, -8.0, 8.0, 0.0, n=n_tg))
        part("trigger", body([(882, 328), (922, 328), (930, 400), (922, 462), (880, 468)], -3.4, 3.4, 0.4 if level == 0 else 0.0, n=2 if level == 0 else 1))
        HAM_W = rot_2d(rnd([
            (1294, 134), (1330, 104), (1380, 94), (1446, 68),
            (1432, 106), (1380, 134), (1362, 215), (1294, 218),
        ], n=2 if level == 0 else 1), (HAMMER_PIVOT[2], HAMMER_PIVOT[1]), +50.0)
        part("hammer", body(HAM_W, -3.0, 3.0, 0.4 if level == 0 else 0.0, n=1, px=False))
    else:
        part("frame", body([(680, 304), (918, 305), (918, 498), (740, 496), (682, 415)], -5.0, 5.0, 0.0, n=1))

    # Controls on LOD0 & LOD1
    if level <= 1:
        b_c = 0.4 if level == 0 else 0.0
        part("sstop", body([(768, 232), (998, 224), (1000, 268), (784, 278)], -13.6, -9.2, b_c, n=1))
        part("tsafe", body([(1234, 212), (1355, 260), (1345, 304), (1245, 256)], -15.4, -9.2, b_c, n=1))
        part("pin", along([(ZP(1234), circ(-10.8, YP(224), 2.0, 10 if level == 0 else 6)), (ZP(1004), circ(-10.8, YP(224), 2.0, 10 if level == 0 else 6))]))
        part("pin", pin_(998, 452, [(-9.0, 4.0), (-12.6, 4.0)], 12 if level == 0 else 8))
        part("msh", body([(1392, 570), (1458, 680), (1518, 860), (1502, 922), (1462, 916), (1388, 610)], -7.3, 7.3, 0.8 if level == 0 else 0.0, n=2 if level == 0 else 1))
        part("magbase", body([(1146, 946), (1434, 918), (1436, 934), (1148, 958)], -6.2, 6.2, 0.3 if level == 0 else 0.0, n=1))
    if level == 0:
        part("gsafe", body([(1345, 246), (1440, 266, 4.0), (1520, 294, 2.0), (1492, 320, 3.0), (1395, 385, 6.0), (1410, 545, 3.0), (1350, 540), (1335, 330)], -7.2, 7.2, 0.9, n=2))
        for gx, gy in ((1152, 326), (1332, 848)):
            for s in (-1, 1):
                part("screw", pin_(gx, gy, [(s * 11.2, 3.8), (s * 12.6, 3.4)], 10))

    # Beveled full-width grip panels on LOD0/LOD1, flat panels on LOD2/LOD3
    GP_S = [(1022, 272), (1162, 242), (1246, 256), (1466, 878), (1222, 926)]
    for s in (-1, 1):
        x0, x1 = (9.3, 12.5) if s > 0 else (-12.5, -9.3)
        part("grip", body(GP_S, x0, x1, 1.1 if level == 0 else (0.9 if level == 1 else 0.0), m=2 if level == 0 else 1, n=1))

    return "\n".join(T) + "\n"


# --------------------------------------------------------------------------- Build hook (for bake.py / look.py)

def build(level):
    """Return list of Part(name, v, f) objects for bake.py / look.py.
    level == -1 : full FPV Sculta mesh (work/colt1911.glb)
    level 0/1/2 : clean solid carried world LODs (work/colt1911_lod{level}.glb)
    """
    import sculta as SC
    if level < 0:
        glb = _HERE / "work" / "colt1911.glb"
    else:
        glb = _HERE / "work" / f"colt1911_lod{level}.glb"
    return [Part(n, v, f) for n, v, f in SC.load(str(glb))]


# --------------------------------------------------------------------------- Procedural WW2 M1911A1 surface paint

def paint(p, n, ids, names, AO, edge, noise):
    """WW2 Parkerized USGI M1911A1: grey-charcoal parkerized steel, bright edge wear,
    dark reddish-brown diamond-checkered bakelite grips, bare steel chamber & barrel, Colt rollmarks."""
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
    is_bare = is_("barrel", "extr", "fpin")
    is_mag = is_("mag", "magbase", "follow")
    is_dk = is_("core")
    is_ctrl = is_("hammer", "trigger", "sstop", "tsafe", "gsafe", "msh", "bushing", "plug", "fsight", "rsight", "fpstop", "pin", "screw")

    # Lift baked AO on parts that sit enclosed during bake but become exposed during firing/reload!
    AO_eff = AO.copy()
    AO_eff[is_mag] = np.maximum(AO_eff[is_mag], 0.72)
    AO_eff[is_br] = np.maximum(AO_eff[is_br], 0.78)
    r_bore = np.hypot(x, y - BORE_Y * 1e-3)
    in_bore = is_("barrel") & (r_bore < 0.0061) & (z > 0.045)
    AO_eff[is_("barrel") & ~in_bore] = np.maximum(AO_eff[is_("barrel") & ~in_bore], 0.74)

    # Distinct WW2 USGI Colt M1911A1 sub-part contrast (like RH's contrasting steel parts!):
    # - Classic USGI charcoal-olive parkerized slide (with subtle darker forward heat-treat tip!)
    # - Slightly lighter grey-green parkerized frame
    # - Darker satin-blued controls (slide stop, thumb safety, hammer, bushing, plug, trigger, MSH)
    # - Contrasting blued/two-tone GI magazine + bright brushed barrel/extractor
    c = np.zeros(p.shape)
    c[:] = (52, 56, 54)                # parkerized USGI slide
    c[is_("frame")] = (60, 63, 61)     # slightly lighter parkerized frame
    c[is_ctrl] = (44, 47, 51)          # darker blued/parkerized controls
    c[is_mag] = (66, 70, 75)           # blued GI magazine (clearly readable during reload!)
    # Authentic WW2 Colt M1911A1 forward slide heat-treat hardening band (darker front ~45 mm of slide!)
    ht = is_("slide") & (z > 0.056)
    if ht.any():
        ht_w = SF.ss(0.056, 0.066, z[ht])
        c[ht] = c[ht] * (1.0 - 0.16 * ht_w[:, None]) + np.array([38.0, 41.0, 44.0]) * (0.16 * ht_w[:, None])

    # Real geometric distance to every convex edge for crisp worn-metal highlights!
    glb = _HERE / "work" / "colt1911.glb"
    P_parts = [type("P", (), {"v": v, "f": f})() for _, v, f in SC.load(str(glb))]
    d = SF.edges(str(_HERE), P_parts, p, deg=22, reach=0.0014)

    # Apply RH-grade mottled patina, bold broken edge wear, scratches & baked studio specular!
    m_steel = ~(is_grip | is_br | is_bare | is_dk)
    blank = c.copy()
    c = SF.metal(c, p, n, AO_eff, d, noise, m_steel, sheen=1.20, keep=show.kept)
    show.steel(m_steel, blank, np.where(is_ctrl | is_mag, .46, .58), AO_eff)       # phosphated: duller than blued steel

    # Bare machined steel barrel hood / extractor / firing pin + oiled steel outer barrel!
    if is_bare.any():
        hood = is_bare & (z < 0.020) & ~in_bore
        muzz = is_bare & ~hood & ~in_bore
        if hood.any():
            c[hood] = SF.bare(p[hood], n[hood], AO_eff[hood], d[hood], noise) * 0.86
            show.bright(hood, p, AO_eff, noise)
        if muzz.any():
            c[muzz] = SF.bare(p[muzz], n[muzz], AO_eff[muzz], d[muzz], noise) * 0.68
            show.bright(muzz, p, AO_eff, noise, light=.40)
        if in_bore.any():
            c[in_bore] = (14, 14, 16)
            show.tell(in_bore, .03, .7)

    # Magazine witness holes painted cleanly on both sides of the magazine!
    if is_mag.any():
        for k_h in range(5):
            px_h = 1140 + k_h * 44
            py_h = 520 + k_h * 76
            zh, yh = G3(px_h, py_h)
            dist_h = np.hypot(z - zh * 1e-3, y - yh * 1e-3)
            hole = is_mag & (np.abs(n[..., 0]) > 0.7) & (dist_h < 0.0019)
            c[hole] = (14, 14, 15)
            show.tell(hole, .02, .8, .25)
            rim = is_mag & (np.abs(n[..., 0]) > 0.7) & (dist_h >= 0.0019) & (dist_h < 0.0025)
            c[rim] = c[rim] * 1.28

    # .45 ACP brass casing + copper FMJ bullet
    if is_br.any():
        z_rd, _ = G3(1140, 392)
        tip = is_br & (z > (z_rd + 7.2) * 1e-3)
        q = (0.85 + 0.20 * noise(p[is_br], 260, 3))[:, None] * (0.45 + 0.55 * AO_eff[is_br])[:, None]
        c[is_br] = np.where(tip[is_br][:, None], (162, 102, 68), (188, 148, 76)) * q
        show.brass(is_br, np.where(tip[is_br][:, None], (162, 102, 68), (188, 148, 76)).astype(float), p, AO_eff, noise)

    # WW2 M1911A1 dark reddish-brown 3D-lit diamond-checkered Coltwood/Keyes bakelite grip panels!
    if is_grip.any():
        pg, ng, aog, dg = p[is_grip], n[is_grip], AO_eff[is_grip], d[is_grip]
        ang = math.radians(19.6)
        u_g = pg[:, 2] * math.cos(ang) - pg[:, 1] * math.sin(ang)
        v_g = pg[:, 2] * math.sin(ang) + pg[:, 1] * math.cos(ang)
        s1z, s1y = G3(1152, 326)
        s2z, s2y = G3(1332, 848)
        d_s1 = np.hypot(pg[:, 2] - s1z * 1e-3, pg[:, 1] - s1y * 1e-3)
        d_s2 = np.hypot(pg[:, 2] - s2z * 1e-3, pg[:, 1] - s2y * 1e-3)
        in_check = (np.abs(ng[:, 0]) > 0.78) & (d_s1 > 0.0062) & (d_s2 > 0.0062) & (dg > 0.0012)
        freq = 640.0
        ph1 = ((u_g + v_g) * freq) % 1.0 - 0.5
        ph2 = ((u_g - v_g) * freq) % 1.0 - 0.5
        d1 = 1.0 - np.abs(ph1) * 2.0
        d2 = 1.0 - np.abs(ph2) * 2.0
        pyr = np.minimum(d1, d2)
        slope_lit = np.where((ph1 < 0) & (ph2 > 0), 1.38, np.where((ph1 > 0) & (ph2 < 0), 0.52, 0.90))
        chk = np.where(in_check, (0.22 + 0.96 * (pyr ** 0.65)) * slope_lit, 0.84)
        n_var = 0.86 + 0.24 * noise(pg, 130, 9)
        base_col = np.array([84.0, 47.0, 34.0]) * (chk * n_var)[:, None]
        tip_hi = np.where(in_check, np.clip((pyr - 0.64) / 0.36, 0, 1) * 0.36, 0.0)
        edge_hi = SF.ss(0.0012, 0.0001, dg) * 0.28
        base_col = base_col * (1.0 - (tip_hi + edge_hi)[:, None]) + np.array([148.0, 98.0, 72.0]) * (tip_hi + edge_hi)[:, None]
        spec = SF._studio_spec(ng, np.full(len(pg), 0.48)) * np.clip(aog, 0, 1)
        show.tell(is_grip, .15 * (.85 + .3 * noise(pg, 130, 9)) * aog ** .8, .46 + .10 * edge_hi, np.where(in_check, .26 * (1 - np.clip(pyr * 1.25, 0, 1)), 0))
        c[is_grip] = base_col * ((0.36 + 0.64 * np.clip(aog, 0, 1) ** 1.10) * (0.95 + 0.18 * ng[:, 1]))[:, None] + (spec * 18.0)[:, None] * np.array([1.05, 0.88, 0.72])

    # Vertical serration grooves on mainspring housing (rear of grip)
    if is_("msh").any():
        km = is_("msh") & (n[..., 2] < -0.5)
        if km.any():
            rib = 0.72 + 0.36 * (0.5 + 0.5 * np.cos(p[km, 0] * 4800.0))
            c[km] *= rib[:, None]
            show.deeper(km, .10 - .10 * np.cos(p[km, 0] * 4800.0))

    # Slide rollmarks (WW2 Colt M1911A1):
    # Left side of slide: COLT'S PT. F.A. MFG. CO. / HARTFORD, CT. U.S.A.
    is_sl = is_("slide")
    a_l, b_l = G3(735, 118), G3(975, 148)
    kl = is_sl & (n[..., 0] < -0.85) & (z < a_l[0] * 1e-3) & (z > b_l[0] * 1e-3) & (y < a_l[1] * 1e-3) & (y > b_l[1] * 1e-3)
    if kl.any():
        u_ = (a_l[0] * 1e-3 - z[kl]) / ((a_l[0] - b_l[0]) * 1e-3)
        v_ = (a_l[1] * 1e-3 - y[kl]) / ((a_l[1] - b_l[1]) * 1e-3)
        t = SF.stamp("COLT'S PT. F.A. MFG. CO.", u_, v_, (a_l[0] - b_l[0]) / (a_l[1] - b_l[1]))
        show.deeper(kl, .10 * t)
        c[kl] = c[kl] * (1.0 - 0.35 * t[:, None]) + np.array([18.0, 19.0, 19.0]) * (0.35 * t[:, None])

    # Right side of frame: UNITED STATES PROPERTY / M1911A1 U.S. ARMY
    is_fr = is_("frame")
    a_r, b_r = G3(655, 226), G3(955, 256)
    kr = is_fr & (n[..., 0] > 0.85) & (z < a_r[0] * 1e-3) & (z > b_r[0] * 1e-3) & (y < a_r[1] * 1e-3) & (y > b_r[1] * 1e-3)
    if kr.any():
        u_ = (z[kr] - b_r[0] * 1e-3) / ((a_r[0] - b_r[0]) * 1e-3)
        v_ = (a_r[1] * 1e-3 - y[kr]) / ((a_r[1] - b_r[1]) * 1e-3)
        t = SF.stamp("M 1911 A1  U.S. ARMY", u_, v_, (a_r[0] - b_r[0]) / (a_r[1] - b_r[1]))
        show.deeper(kr, .10 * t)
        c[kr] = c[kr] * (1.0 - 0.35 * t[:, None]) + np.array([18.0, 19.0, 19.0]) * (0.35 * t[:, None])

    c[is_dk] = (14, 14, 15)
    show.tell(is_dk, .02, .8)
    return c
