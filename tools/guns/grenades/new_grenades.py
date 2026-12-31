"""new_grenades.py : Remaining iconic WW2 Grenades (B1 + stock w_m1gran upgrade) built with Sculta for HD2:
  - srcm35 : Italian SRCM Mod. 35 "Red Devil"       -> w_srcm35fpv.4ds / w_srcm35.4ds (#FPV69GB* rig)
  - mk2    : US Mk 2 "Pineapple" Fragmentation      -> w_m1granfpv.4ds / w_m1gran.4ds (#FPV69GB* rig)
  - f1     : Soviet F-1 "Limonka" Defensive         -> w_f1granfpv.4ds / w_f1gran.4ds (#FPV69GB* rig)
  - m39egg : German Eihandgranate 39 (M39 Egg)      -> w_m39eggfpv.4ds / w_m39egg.4ds (#FPVGnew69* rig)

Calibrated to museum photos in  and matched 1:1 to stock #FPV69GB* & #FPVGnew69* rigs!
Set environment variable GREN_VARIANT=srcm35|mk2|f1|m39egg to choose variant.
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
import cast as CA
import shapes as SH

VARIANT = os.environ.get("GREN_VARIANT", "srcm35").lower()
assert VARIANT in ("srcm35", "mk2", "f1", "m39egg"), f"Unknown GREN_VARIANT={VARIANT!r}"

# Baker settings (read by tools/bake.py)
WEIGHTED = True
UVANGLE = 66
UVMARGIN = 0.0016
GAIN = {"srcm35": (0.68, 0.60), "mk2": (0.86, 0.87), "f1": (0.74, 0.78), "m39egg": (0.71, 0.76)}[VARIANT]                  # share of the painted brightness, first person and carried: the guide wants 0.12-0.20 and 0.17-0.22
UVPACK = "ADD"                  # "FRACTION" searches for minutes on some meshes
WORLD_LODS = 4
FLAT = ()
FLATCOL = (12, 12, 13)


def _id(p, n):
    return np.array(p, float), np.array(n, float)


_WLD_ROOTS = {
    "srcm35": "w_srcm35",
    "mk2": "w_m1gran",
    "f1": "w_f1gran",
    "m39egg": "w_m39egg",
}

if VARIANT == "m39egg":
    FRAMES = {
        "fpv": (_id, {"fpv_weapon": None, "safety": ["cap"]}),
        "world": (_id, {_WLD_ROOTS[VARIANT]: None}),
    }
else:
    FRAMES = {
        "fpv": (
            _id,
            {
                "fpv_weapon": None,
                "packa": ["spoon"],
                "zavlacka": ["pin"],
                "kolecko": ["ring"],
            },
        ),
        "world": (_id, {_WLD_ROOTS[VARIANT]: None}),
    }


# --------------------------------------------------------------------------- Sculta-Pipe geometry helpers (direct mm)

def ccw(p):
    p = [tuple(q) for q in p]
    area = sum(p[i - 1][0] * p[i][1] - p[i][0] * p[i - 1][1] for i in range(len(p)))
    return p if area > 0 else p[::-1]


def rg(h, p):
    return "(%.4f,[%s])" % (h, ",".join("(%.4f,%.4f)" % q for q in ccw(p)))


ACR = " | rot(90,0,0)"
ALG = " | rot(90,0,90)"


def vertical(R):
    """Loft along game +Y (Sculta +Z): R = [(y_mm, [(game_x, game_z), ...])]."""
    return "loft([%s])" % ",".join(rg(y, [(z, -x) for x, z in p]) for y, p in sorted(R, key=lambda r: r[0]))


def across(R):
    return "loft([%s])" % ",".join(rg(h, p) for h, p in sorted(R, key=lambda r: r[0])) + ACR


def along(R):
    return "loft([%s])" % ",".join(rg(z, [(-x, y) for x, y in p]) for z, p in sorted(R, key=lambda r: r[0])) + ALG


def circ(u, v, r, n=32, o=0.5):
    return [(u + r * math.cos((j + o) * 2 * math.pi / n), v + r * math.sin((j + o) * 2 * math.pi / n)) for j in range(n)]


def turn_y(prof, n=32):
    return vertical([(y, circ(0.0, 0.0, r, n)) for y, r in prof])


def body_zy(pts_zy, x0, x1, b=0.40):
    if b > 0:
        return across([
            (x0, SH.inset(pts_zy, b)),
            (x0 + b, pts_zy),
            (x1 - b, pts_zy),
            (x1, SH.inset(pts_zy, b)),
        ])
    return across([(x0, pts_zy), (x1, pts_zy)])


def tube_game(pts_xyz, r=1.35, segs=10):
    return "tube([%s],r=%.3f,segs=%d)" % (
        ",".join("(%.3f,%.3f,%.3f)" % (z, -x, y) for x, y, z in pts_xyz), r, segs
    )


def seg_egg_ring(r_out, y, y_lo, y_hi, n_cols=8, groove_d=2.2, sub=3):
    if y < y_lo or y > y_hi:
        gd = 0.0
    else:
        gd = groove_d * min(1.0, (y - y_lo) / 4.0, (y_hi - y) / 4.0)
    pts = []
    for k in range(n_cols):
        a0 = k * 2.0 * math.pi / n_cols
        da = 2.0 * math.pi / n_cols
        if sub >= 3:
            ang_r = [
                (a0 + 0.00 * da, r_out - gd),
                (a0 + 0.14 * da, r_out),
                (a0 + 0.50 * da, r_out + 0.35 * (gd > 0)),
                (a0 + 0.86 * da, r_out),
            ]
        else:
            ang_r = [(a0, r_out - gd), (a0 + 0.5 * da, r_out)]
        for ang, rr in ang_r:
            pts.append((rr * math.cos(ang), rr * math.sin(ang)))
    return pts


def _common_pin_and_ring(part):
    """Exact #FPV69GB* cotter pin (`zavlacka`) and steel pull ring (`kolecko`) aligned to left index finger hook!"""
    pin_pts = [
        (12.2, 41.6, -14.8), (6.0, 41.2, -14.8), (-14.5, 41.2, -14.8),
        (-17.8, 42.6, -14.8), (-20.4, 41.8, -14.8), (-21.2, 40.2, -14.8),
        (-20.4, 38.6, -14.8), (-17.8, 37.8, -14.8),
        (-14.5, 39.2, -14.8), (6.0, 39.2, -14.8), (12.2, 38.8, -14.8),
    ]
    part("pin", tube_game(pin_pts, r=0.90, segs=10))
    r_ring = 14.0
    cx, cy, cz = -19.2, 39.2, -15.6
    tilt = math.radians(14.0)
    n_seg = 28
    rpts = [
        (cx + r_ring * math.cos(i * math.radians(352.0) / (n_seg - 1)) * math.sin(tilt),
         cy + r_ring * math.sin(i * math.radians(352.0) / (n_seg - 1)),
         cz + r_ring * math.cos(i * math.radians(352.0) / (n_seg - 1)) * math.cos(tilt))
        for i in range(n_seg)
    ]
    part("ring", tube_game(rpts, r=1.45, segs=12))


# --------------------------------------------------------------------------- shapes, traced from photos (0.96 of the real size, and about 7 mm lower than the Mills bomb,
# so that the pin of the stock animation, at y = 40.2, z = -14.8, meets the fuze above the body)

# Mk 2: "MK2 grenade DoD" and "MkII 07" on Wikimedia Commons, with the M10A3 fuze
MK2 = dict(R=CA.radius([(-51.0, 9.0), (-49.6, 12.4), (-45.0, 15.0), (-38.0, 18.0), (-32.0, 20.4), (-24.5, 23.7), (-17.0, 26.0), (-10.0, 27.3), (-2.6, 27.7), (4.0, 27.4), (11.0, 26.8),
                        (17.0, 25.2), (20.6, 21.6), (23.0, 17.4), (26.0, 14.0), (30.0, 11.8), (34.0, 10.6)]),
           rows=[-32.0, -16.8, -2.4, 11.2], depth=2.5, w0=1.3, w1=2.9, lo=-48.0, hi=27.0,
           ys=[-51.0, -50.4, -49.6, -48.0, -45.0, -41.0, -37.5, -28.5, -24.5, -20.5, -13.0, -9.6, -6.0, 1.0, 4.4, 7.8, 14.6, 17.0, 19.0, 20.6, 22.0, 23.4, 25.0, 27.0, 29.5, 32.0, 34.0])
MK2_LEVER = [(17.0, 56.9), (8.0, 57.6), (-8.0, 57.6), (-16.0, 56.0), (-21.4, 51.4), (-25.0, 44.0), (-28.0, 34.0), (-30.0, 22.0), (-31.0, 8.0), (-31.2, -6.0), (-30.6, -18.0), (-30.0, -27.0)]
MK2_EAR = [(16.8, 57.2), (17.2, 53.6), (13.0, 53.4), (6.0, 52.6), (-2.0, 50.6), (-8.0, 46.6), (-10.6, 40.6), (-11.0, 37.2), (-18.6, 37.2), (-22.6, 44.0), (-20.8, 51.0), (-15.6, 56.0), (-8.0, 57.6)]

# F-1: "F1 hand grenade (DOSAAF Museum in Minsk) 2", the grenade on the right, with the UZRG fuze
F1 = dict(R=CA.radius([(-51.0, 12.6), (-47.0, 13.2), (-43.4, 14.0), (-40.4, 17.6), (-35.6, 21.9), (-28.4, 24.6), (-21.0, 26.2), (-12.3, 26.8), (-3.0, 26.4), (5.0, 25.1), (11.0, 23.2), (15.0, 20.4),
                       (18.4, 16.2), (23.0, 13.0), (29.0, 12.0), (33.5, 11.0)]),
          rows=[-28.4, -12.3, 2.8], depth=2.7, w0=1.1, w1=2.9, lo=-42.5, hi=18.0,
          ys=[-51.0, -50.2, -47.0, -44.4, -42.4, -40.4, -38.0, -35.0, -32.0, -24.8, -20.4, -16.0, -8.6, -4.8, -1.0, 6.4, 9.0, 11.6, 13.6, 15.4, 17.0, 18.6, 21.0, 24.0, 28.0, 32.2, 33.5])
F1_LEVER = [(-5.2, 49.0), (-6.6, 45.2), (-9.6, 40.0), (-14.0, 34.6), (-20.0, 28.6), (-26.2, 22.4), (-29.8, 16.0), (-30.9, 6.0), (-31.0, -8.0), (-30.6, -20.0), (-29.9, -29.0)]
F1_EAR = [(4.6, 37.0), (4.6, 46.0), (-6.4, 47.6), (-10.0, 43.6), (-18.6, 42.4), (-18.6, 37.8), (-13.0, 36.0)]

# M39: "German grenade m39"; the igniter knob is 1.15 times the photo's, the fingers of the No.69 animation close on it
M39_R = lambda y, r_=CA.radius([(-39.6, 0.6), (-39.0, 5.4), (-37.6, 10.8), (-34.2, 16.9), (-28.5, 22.0), (-20.9, 25.8), (-11.4, 28.0), (0.0, 28.7), (7.6, 28.4), (20.9, 27.0), (29.0, 24.7), (34.4, 21.4), (37.4, 17.6), (38.6, 14.6)]): 0.97 * r_(y)
M39_KNOB = CA.smooth([(39.5, 8.0), (42.4, 8.1), (45.4, 9.8), (48.6, 12.4), (51.0, 13.4)], 3) + [(52.0, 13.8), (53.2, 13.5), (53.7, 11.6)] + CA.smooth([(54.2, 10.4), (57.0, 9.5), (59.4, 7.2), (60.8, 4.0), (61.2, 0.6)], 3)


# --------------------------------------------------------------------------- Sculta FPV model script

def script(variant=None):
    if variant is None:
        variant = VARIANT
    assert variant in ("srcm35", "mk2", "f1", "m39egg")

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
    # 1. ITALIAN SRCM MOD. 35 "RED DEVIL" (Matched to SRCM_Mod_35_Red_devil.JPG!)
    # =========================================================================
    if variant == "srcm35":
        # 1a. Inner vermilion-red painted aluminum cylindrical body with rounded top & bottom domes (r = 25.4 mm)
        INNER = [
            (-47.5, 16.0), (-46.9, 19.6), (-45.6, 22.4), (-43.6, 24.3), (-41.2, 25.2), (-38.0, 25.4),
            (+34.0, 25.4), (+38.4, 24.8), (+42.0, 23.0), (+44.8, 20.2), (+46.8, 16.0), (+48.0, 11.0), (+48.5, 6.0),
        ]
        part("body", turn_y(INNER, 56))
        # Subtle rolled crimp bead near top of inner red body + bottom filler plug disc
        part("body", turn_y([(25.0, 25.4), (26.5, 26.2), (28.0, 25.4)], 36))
        part("alum", turn_y([(-48.2, 11.0), (-47.2, 11.5), (-45.5, 11.5)], 20))

        # 1b. Iconic Outer Stamped Aluminum Perforated Wind-Vane Safety Shroud (`shroud`, y = -12..+49 mm, r = 29.0 mm)!
        #     Features the unmistakable ring of 8 circular vent holes around lower skirt + 4 arched upper cutouts!
        SH_OUT = [
            (-12.5, 28.6), (-11.8, 29.2), (+31.0, 29.2), (+34.6, 28.9), (+38.0, 28.0), (+41.2, 26.5), (+44.0, 24.4),
            (+46.4, 21.7), (+48.2, 18.6), (+49.4, 15.2), (+50.0, 11.5),
        ]
        c_sh_in = turn_y([(-15.0, 26.8), (+36.0, 26.8), (+40.0, 25.0), (+44.0, 21.0), (+47.0, 14.0)], 56)
        c_sh_top = turn_y([(44.0, 10.2), (54.0, 10.2)], 20)
        # 8 circular vent holes cut around lower skirt (y = -2.5 mm, r = 5.4 mm)
        c_holes = []
        for k in range(8):
            ang = k * 45.0
            c_holes.append("cyl(5.4,70.0,segs=14) | rot(0,90,0) | rot(0,0,%.1f) | move(0,0,-2.5)" % ang)
        # 4 tall arched window cutouts around upper shroud shoulder (y = +14..+35 mm)
        for k in range(4):
            ang = k * 90.0 + 45.0
            c_holes.append("box(70.0,11.5,20.0) | rot(0,0,%.1f) | move(0,0,24.0)" % ang)
        part("shroud", turn_y(SH_OUT, 56), c_sh_in, c_sh_top, *c_holes)

        # 1c. Iconic Outer Wire Retaining Loop around upper shroud crown (`wire`, y = +32 mm, visible in photo!)
        wpts = [(30.4 * math.cos(i * math.radians(352.0) / 31), 32.0, 30.4 * math.sin(i * math.radians(352.0) / 31)) for i in range(32)]
        part("wire", tube_game(wpts, r=1.15, segs=8))

        # 1d. Top safety crossbar lug (`bridge`, aligns with #FPV69GB* pin/spoon!)
        c_pinhole = across([(-16.0, circ(-14.8, 40.2, 2.2, 12)), (16.0, circ(-14.8, 40.2, 2.2, 12))])
        part("shroud", body_zy(CA.smooth([(8.0, 50.2), (-9.0, 50.6), (-15.0, 47.0), (-18.6, 41.0), (-18.6, 36.0), (-11.0, 36.0), (-8.0, 43.0), (8.0, 47.0)], 1), -6.6, 6.6, b=0.45), c_pinhole)

        # 1e. Animated SRCM Safety Bar / Cap Latch (`packa` -> "spoon") hugging the -Z flank under the right hand!
        SRCM_STRAP = [(6.0, 51.6), (-8.0, 51.8), (-17.0, 50.4), (-24.0, 45.8), (-28.8, 38.6), (-30.8, 29.0), (-31.0, 14.0), (-31.0, -4.0), (-31.0, -24.0)]
        oval = "loft([%s])" % ",".join(rg(z_, [(-3.9 * math.cos(q), -14.0 + 5.2 * math.sin(q)) for q in (j * math.pi / 14 for j in range(28))]) for z_ in (-36.0, -26.0)) + ALG
        part("spoon", across(CA.plate(SRCM_STRAP, 1.5, 8.6, 1.2, round_=3.5, n=9)), oval)

        # 1f. Animated Pin (`zavlacka`) + Pull Ring (`kolecko`)
        _common_pin_and_ring(part)

    # =========================================================================
    # 2. US MK 2 "PINEAPPLE" FRAGMENTATION GRENADE (w_m1granfpv / w_m1gran)
    # =========================================================================
    elif variant == "mk2":
        body_ = lambda q: CA.blocks(q["R"], q["rows"], 8, q["depth"], q["w0"], q["w1"], q["lo"], q["hi"], q["ys"], phase=math.pi / 8)
        part("body", vertical(body_(MK2)))
        hole = across([(-16.0, circ(-14.8, 40.2, 2.0, 16)), (16.0, circ(-14.8, 40.2, 2.0, 16))])
        # cast fuze head: round at the front, a narrow block towards the lever
        part("fuze", turn_y([(31.5, 11.4), (33.4, 11.6), (34.6, 11.6), (35.2, 10.6), (53.4, 10.2), (54.6, 9.2)], 36))
        part("fuze", body_zy([(0.0, 35.4), (0.0, 54.2), (-11.5, 54.2), (-18.6, 48.6), (-20.8, 42.0), (-20.4, 35.4)], -7.4, 7.4, b=0.8), hole)
        part("fuze", body_zy([(9.0, 50.0), (9.0, 54.4), (14.6, 56.0), (15.6, 53.6), (12.6, 50.4)], -4.0, 4.0, b=0.5))
        # the lever: a strip over the top, hooked in front, with an ear on each side
        part("spoon", across(CA.plate(MK2_LEVER, 1.5, 7.0, 0.9, round_=2.0, n=7)))
        for s_ in (-1, 1):
            part("spoon", body_zy(CA.smooth(MK2_EAR, 2)[:-1], *sorted((s_ * 7.7, s_ * 9.0)), b=0.35), hole)
            part("fuze", across([(q, circ(-13.6, 49.6, 1.7, 14)) for q in sorted((s_ * 7.0, s_ * 9.5))]))
        _common_pin_and_ring(part)

    # =========================================================================
    # 3. SOVIET F-1 "LIMONKA" DEFENSIVE GRENADE (Matched to F1_hand_grenade_...jpg!)
    # =========================================================================
    elif variant == "f1":
        body_ = lambda q: CA.blocks(q["R"], q["rows"], 8, q["depth"], q["w0"], q["w1"], q["lo"], q["hi"], q["ys"], phase=math.pi / 8)
        part("body", vertical(body_(F1)))
        hole = across([(-16.0, circ(-14.8, 40.2, 2.0, 16)), (16.0, circ(-14.8, 40.2, 2.0, 16))])
        # UZRG fuze: a slim tube with a slot, on a round flange
        part("fuze", turn_y([(32.0, 8.8), (33.8, 9.2), (35.2, 9.2), (35.8, 6.8), (37.0, 6.1), (61.4, 5.5), (63.6, 5.2), (64.6, 4.4)], 30), body_zy([(-9.0, 52.0), (-9.0, 61.0), (-3.6, 61.0), (-3.6, 52.0)], -1.2, 1.2, b=0.0))
        part("spoon", across(CA.plate(F1_LEVER, 1.5, 6.4, 0.7, round_=1.6, n=7)))
        for s_ in (-1, 1):
            part("spoon", body_zy(F1_EAR, *sorted((s_ * 6.0, s_ * 7.2)), b=0.3), hole)
        _common_pin_and_ring(part)

    # =========================================================================
    # 4. GERMAN EIHANDGRANATE 39 (M39 "EGG" GRENADE — Matched to German_grenade_m39.JPG!)
    #    Uses #FPVGnew69* rig so the blue Brennzünder 39 top igniter cap (`safety`) twists right off!
    # =========================================================================
    else:
        ys = [-39.6, -39.3, -38.6, -37.6, -36.0, -34.0, -31.5, -28.5, -25.0, -21.0, -16.5, -11.5, -6.0, -1.2, 9.0, 15.0, 20.9, 25.4, 29.0, 32.0, 34.4, 36.2, 37.6, 38.6]
        rim = [(0.2, 28.0), (0.9, 29.3), (1.6, 29.7), (2.6, 29.7), (3.3, 29.3), (4.0, 28.0)]                # the pressed seam round the middle
        part("body", turn_y(sorted([(y, M39_R(y)) for y in ys] + rim), 72))
        # carrying ring, folded against the bottom
        part("collar", turn_y([(-41.4, 3.6), (-40.4, 5.0), (-38.0, 5.6)], 20))
        part("collar", tube_game([(12.0 * math.sin(a), -39.2 + 0.32 * (12.0 - 12.0 * math.cos(a)) * 0.9, 12.0 * math.cos(a) - 12.0) for a in (i * math.radians(352.0) / 39 for i in range(40))], r=1.15, segs=10))
        # plate of the igniter with its two bent wings
        part("collar", turn_y([(37.6, 14.2), (39.6, 14.2), (40.2, 13.4)], 40))
        WING = [(-24.4, 48.4), (-21.6, 44.6), (-17.0, 41.6), (-11.0, 40.6), (0.0, 40.5), (11.0, 40.6), (17.0, 41.6), (21.6, 44.6), (24.4, 48.4)]
        strip = CA.smooth(WING, 3)
        part("collar", body_zy([(q, y + 0.75) for q, y in strip] + [(q, y - 0.75) for q, y in strip[::-1]], -5.0, 5.0, b=0.4))
        # the knob that is screwed off (`safety`)
        part("cap", turn_y(M39_KNOB, 48))

    return "\n".join(T) + "\n"


# --------------------------------------------------------------------------- Clean solid 4-LOD carried world meshes

def script_world(level, variant=None):
    """Watertight 4-LOD carried world meshes (~850t / ~420t / ~190t / ~95t)."""
    if variant is None:
        variant = VARIANT
    assert variant in ("srcm35", "mk2", "f1", "m39egg")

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

    n_rad = (20, 14, 10, 8)[level]

    if variant == "srcm35":
        part("body", turn_y([(-47.0, 18.0), (-41.0, 25.0), (+35.0, 25.4), (+46.5, 16.0)], n_rad))
        part("shroud", turn_y([(-12.0, 29.0), (+34.0, 29.0), (+48.5, 17.5)], n_rad))
        if level <= 2:
            part("spoon", across(CA.plate([(5.0, 50.4), (-17.0, 49.6), (-28.8, 38.6), (-31.0, 20.0), (-31.0, -22.0)], 1.7, 8.4, 1.0, n=(4, 2, 2)[level], k=1)))
    elif variant in ("mk2", "f1"):
        q = MK2 if variant == "mk2" else F1
        if level == 0:
            mid = [(u + v) / 2 for u, v in zip(q["rows"], q["rows"][1:])]
            ys = [-51.0, -49.0, (q["rows"][0] - 48.0) / 2] + q["rows"] + mid + ([18.0, 22.0, 27.0, 34.0] if variant == "mk2" else [11.0, 16.0, 21.0, 33.5])
            part("body", vertical(CA.blocks(q["R"], q["rows"], 8, q["depth"], 0.0, 3.0, q["lo"], q["hi"], sorted(ys), phase=math.pi / 8, fine=0)))
        else:
            ys = ([-51.0, -44.0, -32.0, -18.0, -3.0, 11.0, 19.0, 34.0], [-51.0, -36.0, -12.0, 12.0, 21.0, 34.0], [-51.0, -24.0, 9.0, 34.0])[level - 1]
            part("body", vertical([(y, circ(0.0, 0.0, q["R"](min(y, 33.5)), (14, 10, 7)[level - 1])) for y in ys]))
        if variant == "mk2":
            part("fuze", turn_y([(32.0, 11.4), (54.4, 9.6)], (14, 10, 6, 5)[level]))
            if level < 3:
                part("fuze", body_zy([(0.0, 35.4), (0.0, 54.2), (-11.5, 54.2), (-20.8, 42.0), (-20.4, 35.4)], -8.6, 8.6, b=0.0))
                part("spoon", across(CA.plate(MK2_LEVER[(1, 2, 3)[level]::(1, 2, 3)[level]], 1.7, 7.0, 0.8, n=(3, 2, 2)[level], k=1)))
        else:
            part("fuze", turn_y([(32.0, 9.2), (36.0, 6.4), (64.4, 5.2)], (14, 9, 6, 5)[level]))
            if level < 3:
                part("spoon", across(CA.plate(F1_LEVER[::(1, 2, 3)[level]], 1.7, 6.4, 0.6, n=(3, 2, 2)[level], k=1)))
            if level == 0:
                part("spoon", body_zy(F1_EAR, -7.2, 7.2, b=0.0))
    else:
        ys = ([-39.6, -37.6, -31.5, -21.0, -9.0, 0.4, 9.0, 20.9, 31.0, 38.6], [-39.6, -34.0, -20.0, 0.4, 18.0, 31.0, 38.6], [-39.6, -28.0, 2.0, 28.0, 38.6], [-39.6, -22.0, 20.0, 38.6])[level]
        rim = [(0.6, 29.6), (3.6, 29.6), (4.2, 27.9)] if level < 2 else []
        part("body", turn_y(sorted([(y, M39_R(y)) for y in ys] + rim), (22, 14, 10, 7)[level]))
        if level < 2:
            w_ = [(-24.4, 48.4), (-17.0, 41.4), (17.0, 41.4), (24.4, 48.4)]
            part("collar", body_zy([(q, y + 0.9) for q, y in w_] + [(q, y - 0.9) for q, y in w_[::-1]], -5.0, 5.0, b=0.0))
        part("cap", turn_y([(38.0, 8.2), (45.4, 9.8), (52.0, 13.6), (54.2, 10.4), (60.6, 4.0)] if level < 2 else [(38.0, 8.0), (52.0, 13.4), (60.0, 5.0)], (16, 10, 7, 5)[level]))

    # Add pull ring on LOD0-1 for pin-pull grenades
    if variant != "m39egg" and level <= 1:
        r_ring = 14.0
        cx, cy, cz = -19.2, 39.2, -15.6
        tilt = math.radians(14.0)
        n_s = 16 if level == 0 else 10
        rpts = [(cx + r_ring * math.cos(i * math.radians(348.0) / (n_s - 1)) * math.sin(tilt),
                 cy + r_ring * math.sin(i * math.radians(348.0) / (n_s - 1)),
                 cz + r_ring * math.cos(i * math.radians(348.0) / (n_s - 1)) * math.cos(tilt)) for i in range(n_s)]
        part("ring", tube_game(rpts, r=1.55, segs=6))

    return "\n".join(T) + "\n"


# --------------------------------------------------------------------------- Build hook

def build(level):
    import sculta as SC
    tag = f"gren_{VARIANT}"
    glb = _HERE / "work" / (f"{tag}.glb" if level < 0 else f"{tag}_lod{level}.glb")
    return [Part(n, v, f) for n, v, f in SC.load(str(glb))]


# --------------------------------------------------------------------------- Procedural RH-grade WW2 Grenade paint

def paint(p, n, ids, names, AO, edge, noise):
    """Authentic WW2 military finishes tailored to each grenade:
    - srcm35 : Iconic Italian "Red Devil" bright vermilion-red enamel chipped off brushed raw aluminum body & shroud!
    - mk2    : WW2 US Olive Drab gritty cast-iron 40-block pineapple w/ bright yellow early-war HE neck band!
    - f1     : Soviet 4BO olive-green lacquered 32-block cast-iron lemon w/ bare steel UZRG fuze & curved spoon!
    - m39egg : Wehrmacht Feldgrau stamped-steel smooth egg w/ crimped waist & bright cerulean-blue Brennzünder 39 cap!
    """
    import surf as SF
    import surface_maps
    import sculta as SC

    noise = SF.par(noise)
    show = surface_maps.Shown(globals().get("SHOWN"))                                                            # for the normal and the specular map (tools/hand_maps.py)

    def is_(*q):
        return np.isin(ids, [names.index(s) for s in q if s in names])

    x, y, z = p[..., 0], p[..., 1], p[..., 2]
    is_body   = is_("body")
    is_shroud = is_("shroud")
    is_alum   = is_("alum")
    is_fuze   = is_("fuze")
    is_spoon  = is_("spoon")
    is_pin    = is_("pin", "ring", "wire")
    is_collar = is_("collar")
    is_cap    = is_("cap")

    c = np.zeros(p.shape)
    if VARIANT == "srcm35":
        c[is_body]   = (166, 38, 28)       # iconic Italian "Red Devil" vermilion enamel body!
        c[is_shroud] = (146, 150, 154)     # stamped satin raw aluminum perforated wind-vane shroud (matches Red Devil photo!)
        c[is_alum]   = (142, 146, 150)     # raw aluminum base plug
        c[is_spoon]  = (136, 140, 144)     # brushed aluminum/steel safety latch
        c[is_pin]    = (132, 124, 96)      # tarnished steel/brass retaining wire & pull ring
    elif VARIANT == "mk2":
        c[is_body]   = (62, 70, 46)        # WW2 US Army Olive Drab cast iron
        c[is_fuze]   = (98, 102, 100)      # cast zinc/steel US M10A3 fuze body
        c[is_spoon]  = (68, 76, 52)        # OD-painted stamped steel M10A3 spoon
        c[is_pin]    = (132, 136, 140)     # galvanized steel cotter pin & pull ring
    elif VARIANT == "f1":
        c[is_body]   = (58, 76, 44)        # classic Soviet 4BO wartime olive-green cast iron!
        c[is_fuze]   = (134, 138, 142)     # bright machined/zinc-plated steel Soviet UZRG fuze!
        c[is_spoon]  = (124, 128, 132)     # bare stamped steel UZRG spoon (like Minsk museum photo!)
        c[is_pin]    = (136, 140, 144)
    else:
        c[is_body]   = (66, 74, 62)        # Wehrmacht Feldgrau stamped sheet-steel egg
        c[is_collar] = (54, 58, 56)        # dark blued-grey stamped collar wings & carry ring
        c[is_cap]    = (46, 98, 154)       # iconic bright cerulean-blue Brennzünder 39 4.5s fuse cap!

    tag = f"gren_{VARIANT}"
    glb = _HERE / "work" / f"{tag}.glb"
    P_parts = [type("P", (), {"v": v, "f": f})() for _, v, f in SC.load(str(glb))]
    d = SF.edges(str(_HERE), P_parts, p, deg=22, reach=0.0014)
    # On segmented cast-iron bodies (Mk 2 / F-1), keep edge sheen subtle inside grooves & on lower world LODs
    d_eff = d.copy()
    if VARIANT in ("mk2", "f1") and is_body.any():
        d_eff = CA.cast_wear(d, AO, is_body, p, noise)

    c0, every = c, np.ones(len(x), dtype=bool)
    c = SF.metal(c0, p, n, AO, d_eff, noise, every, sheen=1.24 if VARIANT in ("srcm35", "m39egg") else 1.16, keep=show.kept)
    show.steel(every, c0, .42, AO)

    if VARIANT == "srcm35":
        # Vibrant vermilion-red inner body (fine crisp aluminum edge chips) + brushed satin stamped aluminum perforated shroud
        if is_body.any():
            pb, aob, db = p[is_body], AO[is_body], d[is_body]
            cb = c[is_body].copy()
            enamel = np.array([182.0, 42.0, 30.0]) * (0.86 + 0.26 * noise(pb, 140, 3))[:, None] * (0.42 + 0.58 * aob)[:, None]
            cb = cb * 0.24 + enamel * 0.76
            chip = ((db < 0.0012) & (0.5 * noise(pb, 260, 3) + 0.5 * noise(pb, 800, 4) > 0.50)) | (0.45 * noise(pb, 170, 6) + 0.55 * noise(pb, 760, 7) > 0.67)
            if chip.any():
                al_col = np.array([164.0, 168.0, 174.0]) * (0.50 + 0.50 * aob[chip])[:, None]
                cb[chip] = cb[chip] * 0.20 + al_col * 0.80
            c[is_body] = np.clip(cb, 0, 255)
            show.lacquer(is_body, AO, .8 * chip, light=.20, rough=.32, bare=.46, worn=.24)
        if is_shroud.any():
            ps, aos, ds = p[is_shroud], AO[is_shroud], d[is_shroud]
            cs = c[is_shroud] * (0.88 + 0.24 * noise(ps, 180, 3))[:, None]
            # Subtle red enamel paint flecks clinging in recessed seams/holes
            fleck = (aos < 0.68) & (noise(ps, 240, 3) > 0.66)
            if fleck.any():
                red_f = np.array([168.0, 40.0, 28.0]) * (0.45 + 0.55 * aos[fleck])[:, None]
                cs[fleck] = cs[fleck] * 0.35 + red_f * 0.65
                k = is_shroud.copy(); k[is_shroud] = fleck; show.dull(k, .5)
            c[is_shroud] = np.clip(cs, 0, 255)

    elif VARIANT == "mk2":
        # Gritty sand-cast US Olive Drab + iconic WW2 bright yellow HE neck identification band (y in [29, 39] mm)!
        if is_body.any():
            pb, aob, db = p[is_body], AO[is_body], d[is_body]
            grit = noise(pb, 620, 3)
            cb = c[is_body] * (0.82 + 0.34 * grit)[:, None]
            # Earthy mud/rust inside deep pineapple grooves
            in_g = np.clip((0.55 - aob) / 0.35, 0.0, 1.0)
            cb = cb * (1.0 - 0.45 * in_g[:, None]) + np.array([64.0, 50.0, 34.0]) * (0.45 * in_g[:, None])
            # Iconic WW2 US bright yellow HE neck band around upper shoulder (y in [28.5, 38.5] mm)
            wob = (noise(pb, 110, 2) - 0.5) * 0.0018
            in_yel = (pb[:, 1] > 0.0262 + wob) & (0.6 * noise(pb, 190, 3) + 0.4 * noise(pb, 640, 5) > 0.34)
            if in_yel.any():
                y_col = np.array([196.0, 162.0, 44.0]) * (0.45 + 0.55 * aob[in_yel])[:, None]
                cb[in_yel] = cb[in_yel] * 0.22 + y_col * 0.78
            c[is_body] = np.clip(cb, 0, 255)
            show.lacquer(is_body, AO, dirt=in_g, light=.11, rough=.56)
            show.deeper(is_body, .08 * (1 - grit))                                                # the cast skin
        show.lacquer(is_spoon, AO, light=.11, rough=.54)

    elif VARIANT == "f1":
        # Soviet 4BO olive-green enamel over coarse cast iron + organic small chips ONLY on raised ridges (no groove lines!)
        if is_body.any():
            pb, aob, db = p[is_body], AO[is_body], d[is_body]
            grit = noise(pb, 560, 3)
            cb = c[is_body] * (0.82 + 0.34 * grit)[:, None]
            grn = np.array([66.0, 92.0, 46.0]) * (0.85 + 0.28 * noise(pb, 130, 3))[:, None] * (0.38 + 0.62 * aob)[:, None]
            cb = cb * 0.32 + grn * 0.68
            # Warm dark earthy grime inside cast-iron grooves
            in_g = np.clip((0.58 - aob) / 0.38, 0.0, 1.0)
            cb = cb * (1.0 - 0.42 * in_g[:, None]) + np.array([34.0, 38.0, 26.0]) * (0.42 * in_g[:, None])
            # Small dark raw cast-iron paint chips ONLY on exposed raised block surfaces (aob > 0.74!)
            chip = (aob > 0.70) & (((db < 0.0011) & (0.5 * noise(pb, 210, 3) + 0.5 * noise(pb, 700, 4) > 0.52)) | (0.45 * noise(pb, 150, 6) + 0.55 * noise(pb, 760, 7) > 0.70))
            if chip.any():
                iron = np.array([38.0, 42.0, 40.0]) * (0.48 + 0.52 * aob[chip])[:, None]
                cb[chip] = cb[chip] * 0.25 + iron * 0.75
            c[is_body] = np.clip(cb, 0, 255)
            show.lacquer(is_body, AO, .75 * chip, in_g, light=.14, rough=.44, bare=.22, worn=.32)
            show.deeper(is_body, .08 * (1 - grit))

    else:
        # German M39 Egg: weathered Feldgrau stamped sheet steel (fine micro-oxidation, NOT camo blotches!) + blue cap dome
        if is_body.any():
            pb, aob, db = p[is_body], AO[is_body], d[is_body]
            cb = c[is_body] * (0.86 + 0.28 * noise(pb, 140, 3))[:, None]
            # Subtle fine wartime steel speckle & light oxide patina (smooth blend, high frequency!)
            patina = np.clip((noise(pb, 420, 3) - 0.54) * 2.2, 0.0, 0.55)
            ox_col = np.array([86.0, 68.0, 52.0]) * (0.45 + 0.55 * aob)[:, None]
            cb = cb * (1.0 - patina[:, None]) + ox_col * patina[:, None]
            # Worn bare steel along the protruding crimped equatorial flange (y in [2, 6] mm) & sharp rims
            on_flange = (pb[:, 1] > 0.0004) & (pb[:, 1] < 0.0038)
            chip = ((db < 0.0011) & (noise(pb, 260, 3) > 0.44)) | (on_flange & (0.5 * noise(pb, 300, 3) + 0.5 * noise(pb, 900, 4) > 0.56))
            if chip.any():
                cb[chip] = np.array([134.0, 130.0, 122.0]) * (0.50 + 0.50 * aob[chip])[:, None]
            c[is_body] = np.clip(cb, 0, 255)
            show.lacquer(is_body, AO, chip, patina, light=.13, rough=.50)
        if is_cap.any():
            pc, aoc, dc = p[is_cap], AO[is_cap], d[is_cap]
            # Iconic bright cerulean-blue painted top dome (y > 59.2 mm) + dark blued-steel tulip cup/stem (matches German_grenade_m39.JPG!)
            on_dome = pc[:, 1] > 0.0538
            cc = c[is_cap].copy()
            blue = np.array([50.0, 116.0, 186.0]) * (0.84 + 0.30 * noise(pc, 140, 2))[:, None] * (0.45 + 0.55 * aoc)[:, None]
            stem = np.array([50.0, 54.0, 58.0]) * (0.45 + 0.55 * aoc)[:, None]
            cc = np.where(on_dome[:, None], cc * 0.22 + blue * 0.78, cc * 0.42 + stem * 0.58)
            chip = (dc < 0.0010) & (noise(pc, 240, 2) > 0.48)
            cc[chip] = np.array([142.0, 146.0, 152.0]) * (0.5 + 0.5 * aoc[chip])[:, None]
            c[is_cap] = np.clip(cc, 0, 255)
            show.lacquer(is_cap, AO, chip, light=np.where(on_dome, .17, .26), rough=np.where(on_dome, .38, .46), worn=.3)

    return c
