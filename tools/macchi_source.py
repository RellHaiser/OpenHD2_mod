"""The shape of the Macchi C.200 Saetta (1941, open cockpit), for Sculta (https://github.com/wrong-nebula/sculta).

    python tools/macchi_source.py LEVEL DIR        writes DIR/Macchi_LEVEL.sculta

LEVEL is 0 (near) to 3 (far). tools/build_fighters.py calls text(LEVEL) and does the rest; a part is named <frame of the model>__<part>.
It flies: wheels and legs are away under their doors. Millimetres; the tables have S (how far behind the propeller's foremost point) and H (over the propeller's axis), as fighter_shapes.py explains.

What it is measured from: a three-view drawing on Wikimedia Commons, brought to the books' span of 10.58 m, and photographs taken in Libya, Sicily and the United States from 1940 to 1943.
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import citroen_source as c          # noqa: E402
import fighter_shapes as g          # noqa: E402
from fighter_shapes import a_, smooth, turned      # noqa: E402

NOSE, AXIS = 4050.0, 1318.0                              # where the game's Macchi has its propeller
P = g.Place(NOSE, AXIS)
SPAN = 5290.0

# ---- the body: S; H of its top (without the fairing behind the pilot) and its bottom, half its width, H where it is widest -----------------
BODY = a_([                                              # (over the wing the belly lies a little higher than it would: the wing is what one sees there)
    (1316, 430, -446, 398, -5), (1398, 463, -448, 424, 0), (1606, 520, -466, 450, 10), (1814, 606, -494, 477, 25), (2021, 665, -514, 496, 40), (2229, 710, -530, 508, 55),
    (2436, 745, -548, 513, 70), (2644, 769, -566, 515, 80), (2852, 783, -568, 515, 88), (3115, 787, -563, 509, 96), (3392, 780, -555, 502, 103), (3669, 772, -543, 493, 110),
    (3945, 764, -526, 479, 117), (4361, 754, -498, 455, 127), (4776, 744, -457, 428, 137), (5136, 733, -416, 398, 146), (5344, 708, -390, 381, 150), (5607, 674, -353, 358, 155),
    (6022, 616, -291, 315, 164), (6437, 559, -219, 267, 172), (6853, 497, -137, 216, 180), (7129, 446, -78, 178, 185), (7337, 398, -12, 149, 187), (7545, 348, 28, 118, 188),
    (7752, 296, 68, 86, 186), (7960, 240, 118, 48, 182), (8099, 203, 160, 19, 181), (8175, 181, 179, 1, 180)], float)
SILL = np.radians(56.0)                                  # the cockpit's edge on the section
COCKPIT = 3300.0, 3836.0                                 # S
FAIRING = a_([(3836, 1101, 288), (3990, 1093, 282), (4305, 1050, 246), (4513, 999, 210), (4721, 932, 160), (4928, 847, 98), (5136, 742, 18)], float)      # S, H of its top, half its width

# ---- wings: span, S of the leading and of the trailing edge, lowest and highest H ---------------------------------------------------------
WING = g.Wing([(0, 1400, 3830, -541, -90), (300, 1405, 3810, -541, -60), (430, 1430, 3780, -540, -20), (490, 1462, 3745, -539, -10), (550, 1503, 3699, -538, -30), (653, 1567, 3598, -532, -140),
               (792, 1616, 3527, -524, -196), (930, 1632, 3501, -513, -203), (1484, 1656, 3435, -462, -180), (2107, 1681, 3358, -405, -152), (2799, 1710, 3276, -343, -123), (3491, 1738, 3190, -279, -93),
               (4184, 1767, 3107, -215, -63), (4599, 1784, 3056, -177, -46), (4800, 1800, 3020, -159, -37), (4876, 1812, 3000, -152, -34), (5014, 1868, 2937, -136, -31), (5100, 1942, 2866, -121, -38),
               (5153, 2023, 2808, -110, -47), (5222, 2131, 2703, -92, -58), (5256, 2214, 2621, -82, -64), (5282, 2330, 2500, -75, -70), (5290, 2415, 2419, -73, -72)], droop=14.0)
TAIL = g.Wing([(0, 6352, 7300, 129, 241), (204, 6355, 7349, 131, 239), (307, 6356, 7428, 134, 236), (515, 6366, 7416, 140, 230), (723, 6401, 7390, 146, 224), (930, 6459, 7346, 152, 218), (1138, 6538, 7282, 158, 212),
               (1311, 6635, 7198, 165, 205), (1415, 6727, 7120, 170, 200), (1470, 6800, 7056, 175, 195), (1498, 6869, 6993, 180, 190), (1512, 6930, 6946, 184, 186)], chord=0.5)
FIN = g.Wing([(230, 6250, 7755, -60, 60), (330, 6270, 7738, -60, 60), (540, 6335, 7718, -57, 57), (602, 6400, 7712, -56, 56), (680, 6490, 7704, -54, 54), (797, 6580, 7690, -51, 51), (1000, 6690, 7660, -45, 45),
              (1182, 6797, 7629, -39, 39), (1350, 6905, 7570, -32, 32), (1475, 7005, 7500, -25, 25), (1550, 7082, 7430, -18, 18), (1590, 7152, 7368, -11, 11), (1606, 7240, 7300, -4, 4)], chord=0.5)
HINGES = {'wing': 2783.0, 'tail': 6945.0, 'fin': 7243.0}  # S of the ailerons' (at their outer end), the elevator's and the rudder's edge
AILERON = 2981.0, 4830.0                                 # span
LEG, WHEEL = (1500.0, 2010.0), (478.0, 2010.0, 300.0)    # span, S of the leg's hinge; span, S and radius of the wheel's door

# ---- the cowling: S, radius outside; the opening; the fourteen lumps over the rocker arms ----------------------------------------------------
COWL = [(302, 444), (276, 456), (270, 470), (276, 492), (296, 510), (346, 530), (415, 548), (498, 560), (720, 560), (831, 547), (914, 533), (1040, 520), (1163, 514), (1316, 506)]
LUMPS = 14
GUNS = 226.0, 532.0                                      # X, H
BLADES = [(100, 92, 90, 58, 0), (190, 104, 82, 54, 0), (330, 158, 58, 47, 4), (520, 214, 40, 39, 8), (760, 238, 30, 32, 10), (1000, 230, 23, 27, 8), (1230, 196, 17, 23, 5), (1390, 146, 12, 21, 2), (1475, 92, 8, 20, 0), (1510, 22, 4, 20, 0)]
AIRSCREW = 125.0, 1510.0                                 # S and radius
EYES = 935.0, 3590.0
CLOTH = 128, 112, 84                                     # the pilot's jacket
DIALS = ((-150, 630, 36), (-62, 640, 40), (32, 640, 40), (124, 632, 36), (-196, 545, 28), (-112, 545, 40), (-16, 540, 44), (82, 545, 40), (172, 548, 30), (-60, 466, 26), (24, 462, 28), (108, 466, 26))      # X, H, radius
# Frames that the game or a camera needs, metres in the game's axes
POINTS = {'vrtule': P(0, 0, 60) / 1e3, 'bluur': P(0, 0, AIRSCREW[0]) / 1e3, 'bilboard_l00': P(-GUNS[0], GUNS[1], 1290) / 1e3, 'bilboard_r00': P(GUNS[0], GUNS[1], 1290) / 1e3}

MATS = {'Camo': (0.2, 0.17, 0.12), 'Copper': (0.3, 0.15, 0.06), 'Hub': (0.35, 0.4, 0.42), 'Blade': (0.03, 0.05, 0.06), 'Black': (0.02, 0.02, 0.02), 'Engine': (0.2, 0.2, 0.2), 'Inside': (0.2, 0.24, 0.18), 'Dial': (0.1, 0.1, 0.1),
        'Leather': (0.12, 0.06, 0.03), 'Jacket': (0.3, 0.26, 0.18), 'Skin': (0.5, 0.3, 0.2), 'Webbing': (0.4, 0.37, 0.28), 'Rubber': (0.03, 0.03, 0.03), 'Steel': (0.2, 0.2, 0.2), 'Rust': (0.12, 0.07, 0.04), 'Red': (0.4, 0.02, 0.02),
        'Green': (0.02, 0.3, 0.08), 'Glass': (0.3, 0.35, 0.4), 'Wire': (0.05, 0.05, 0.05)}
OWN = ('skin', 'fairing', 'cowl', 'lumps')               # build_fighters.py lays these surfaces out itself


def body(s, i):
    return smooth(s, BODY[:, 0], BODY[:, i])


def section(s, n):
    t, b, w, m = (float(body(s, i)) for i in range(1, 5))
    q = g.oval(n, t - m, m - b, w, 2.0, 2.15, sill=SILL)
    return P(q[:, 0], m + q[:, 1], s)


def opening(x, h, s):
    """Where the skin is cut out for the cockpit."""
    m = body(s, 4)
    return (COCKPIT[0] < s) & (s < COCKPIT[1]) & (h > m + (body(s, 1) - m) * np.sin(SILL) + 2)


def sill(n):
    """The cockpit's edge from its right front corner to the left one, round the back (X, H, S)."""
    s = np.linspace(COCKPIT[0], COCKPIT[1], n)
    m = body(s, 4)
    h, x = m + (body(s, 1) - m) * np.sin(SILL), body(s, 3) * np.cos(SILL)
    return x, h, s


def fuselage(L, part):
    n = (44, 26, 14, 8)[L]
    more = (6, 3, 1, 0)[L]
    S = [np.linspace(a, b, more + 1, endpoint=False) for a, b in zip(BODY[:-1, 0], BODY[1:, 0])]
    S = np.concatenate(S) if L < 2 else a_((1316, 1606, 2229, 2852, 4361, 5344, 6437, 7337, 8099) if L == 2 else (1316, 2229, 5344, 7337), float)
    if L < 2:                                            # evenly, but closer where the engine's end meets the body
        S = np.unique(np.r_[np.linspace(1316, 2229, (12, 6)[L]), np.linspace(2229, 7129, (34, 16)[L]), np.linspace(7129, 8099, (9, 5)[L])])
    S = np.unique(np.r_[S[np.abs(S[:, None] - COCKPIT).min(1) > (60, 100, 180, 300)[L]], COCKPIT, 8175.0])
    part('fuselage__skin', 'Camo', g.loft([section(s, n) for s in S]))
    k = (20, 14, 8, 6)[L]
    R = []
    for s in np.linspace(FAIRING[0, 0], FAIRING[-1, 0], (13, 8, 5, 3)[L]):
        top, w = smooth(s, FAIRING[:, 0], FAIRING[:, 1]), smooth(s, FAIRING[:, 0], FAIRING[:, 2])
        foot = body(s, 1) - 150
        q = g.oval(k, top - foot, 40, w * 1.06, 1.55, 2.0)
        R.append(P(q[:, 0], foot + q[:, 1], s))
    part('fuselage__fairing', 'Camo', g.loft(R))
    # the tail wheel
    at = P(0, -205, 7447)
    part('fuselage__tyre', 'Rubber', turned([(92, -34), (140, -44), (160, -26), (166, 0), (160, 26), (140, 44), (92, 34), (0, 30), (0, -30)], at, (1, 0, 0), 18), last=2)
    part('fuselage__disc', 'Hub', turned([(0, -36), (86, -30), (86, 30), (0, 36)], at, (1, 0, 0), 14), last=1)
    part('fuselage__fork', 'Hub', *[P.rod([(0, -10, 7300), (k * 28, -60, 7330), (k * 58, -120, 7385), (k * 58, -205, 7447)], 13, 6) for k in (-1, 1)], P.rod([(-66, -205, 7447), (66, -205, 7447)], 15, 6), last=1)
    part('fuselage__fork', 'Hub', P.rod([(0, -10, 7300), (0, -205, 7447)], 24, 4), first=2, last=2)
    # the aerial: mast and wire
    part('fuselage__mast', 'Camo', g.loft([P(w * a_((0, 1, 0, -1)), h, s + d * a_((-1, 0, 1, 0))) for h, s, w, d in ((1040, 3960, 15, 34), (1520, 3995, 9, 18), (1536, 3997, 4, 8))]), last=2)
    part('fuselage__wire', 'Wire', P.rod([(0, 1512, 4000), (0, 1580, 7160)], 3.2, 3), last=0)
    for k in (-1, 1):                                    # vents, a step, the filler's cap
        part('fuselage__scoops', 'Camo', g.drop(P, [(k * 505, 40, 3270, 4, 30, 90 * k), (k * 512, 40, 3296, 26, 42, 90 * k), (k * 506, 40, 3350, 14, 40, 90 * k), (k * 492, 40, 3420, 2, 24, 90 * k)], 8), last=0)


def cockpit(L, part):
    s0, s1 = COCKPIT
    x, h, s = sill((9, 5, 2, 2)[L])
    if L < 3:
        w = 248.0
        part('cockpit__tub', 'Inside', P.box(-w - 14, w + 14, 120, 132, s0 - 60, s1 + 10), P.box(-w - 14, -w, 120, h.min() + 6, s0 - 60, s1 + 10), P.box(w, w + 14, 120, h.min() + 6, s0 - 60, s1 + 10), P.box(-w, w, 120, 700, s1, s1 + 12),
             P.box(-w - 14, w + 14, 120, 700, s0 - 66, s0 - 54))
        rim = [P(a, b + 4, q) for a, b, q in zip(x, h, s)]
        rim = rim + [P(-a, b + 4, q) for a, b, q in zip(x, h, s)][::-1]
        part('cockpit__rim', 'Leather', 'sweep(circle2d(%s,segs=%d),%s,closed=true)' % ((17, 18, 20)[L], (8, 6, 4)[L], c.pts(rim)))
    else:
        part('cockpit__tub', 'Inside', P.box(-268, 268, 610, h.min() - 6, s0 - 10, s1 + 6))
    # the wall under the deck in front, over the panel
    m, a = float(body(s0 - 24, 4)), np.linspace(-1, 1, (15, 11, 7, 5)[L]) * (float(x[0]) - 3)
    top = m + (float(body(s0 - 24, 1)) - m) * np.sqrt(1 - (a / float(body(s0 - 24, 3))) ** 2) - 2
    part('cockpit__cover', 'Black', g.loft([P(np.r_[a, a[-1], a[0]], np.r_[top, 600, 600], q) for q in (s0 - 24, s0 - 14)]))
    # the panel with its dials, the sight, the stick, the seat
    part('cockpit__panel', 'Black', P.box(-240, 240, 430, 712, s0 - 26, s0 + 4), last=2)
    for dx, dh, r in DIALS:
        part('cockpit__dials', 'Dial', turned([(0, 0), (r, 0), (r, 7), (r - 5, 9), (r - 6, 5), (0, 5)], P(dx, dh, s0 + 4), (0, 0, -1), 14), last=0)
    part('cockpit__sight', 'Black', turned([(0, 0), (26, 0), (26, 60), (34, 66), (34, 92), (0, 92)], P(0, 770, s0 - 40), (0, 1, 0), 10), P.box(-26, 26, 860, 930, s0 - 46, s0 - 40), last=0)
    part('cockpit__stick', 'Black', P.rod([(0, 140, 3480), (0, 330, 3470), (0, 440, 3455)], 14, 6), turned([(16, 0), (20, 40), (18, 100), (0, 108)], P(0, 430, 3456), (0, 1, 0.12), 8), last=0)
    part('cockpit__seat', 'Inside', P.box(-215, 215, 200, 235, 3500, 3800), P.box(-215, 215, 200, 660, 3770, 3800), P.box(-222, -205, 200, 380, 3520, 3800), P.box(205, 222, 200, 380, 3520, 3800), last=1)
    part('cockpit__levers', 'Black', *[P.rod([(-250, 480, q), (-232, 580, q - 20)], 8, 5) for q in (3400, 3440, 3480)], last=0)
    part('cockpit__headrest', 'Leather', g.loft([P(w * a_((-1, -0.8, 0.8, 1, 0.8, -0.8)), 960 + t * a_((0, 1, 1, 0, -1, -1)), q) for q, w, t in ((3840, 130, 96), (3806, 130, 96), (3790, 100, 74))]), last=2)
    g.pilot(P, 0.0, EYES[0], EYES[1], L, part, 'cockpit', ((-196, 470, 3440), (24, 500, 3445)))


HOOP = [(286, 668), (268, 742), (226, 850), (178, 962), (136, 1052), (108, 1104), (74, 1136), (0, 1149)]      # the windscreen's frame at S = 3290: X, H
FOOT, TOP = (96.0, 776.0, 2926.0), (74.0, 1136.0, 3262.0)                                                        # the flat pane's lower and upper corner
EDGE = [(287, 668, 3830), (258, 780, 3834), (222, 893, 3830), (218, 896, 3690), (202, 930, 3570), (170, 998, 3500), (128, 1082, 3470), (100, 1122, 3462), (68, 1140, 3462)]      # the side windows' rear edge


def screen(L, part):
    r, n = (12, 13, 15, 0)[L], (6, 5, 4, 3)[L]
    if L == 3:
        part('glass__screen', 'Glass', g.loft([P(a_((-w, w, u, -u)), a_((h0, h0, h1, h1)), a_((s, s, s + d, s + d))) for s, w, h0, u, h1, d in ((2930, 96, 700, 90, 776, 0), (3270, 284, 640, 74, 1140, 0), (3700, 284, 640, 180, 960, 0))]))
        return
    for k in (-1, 1):
        hoop = [(k * x, h, 3290) for x, h in HOOP]
        front = [tuple(g.between((k * FOOT[0], *FOOT[1:]), (k * TOP[0], *TOP[1:]), t)) for t in (0, 0.2, 0.42, 0.64, 0.82, 0.93, 1)]
        pick = slice(None) if L == 0 else a_((0, 2, 4, 6))
        A, B = a_([P(*q) for q in hoop[:-1]])[pick], a_([P(*q) for q in front])[pick]
        part('glass__side', 'Glass', g.pane(A, B))
        edge = [(k * x, h, s) for x, h, s in EDGE]
        low = [(k * 286, 668, 3290), (k * 268, 742, 3290), (k * 212, 893, 3290)]
        part('glass__side', 'Glass', g.pane([P(*q) for q in low], [P(*q) for q in edge[:3]]))
        up = [(k * 212, 893, 3290), (k * 194, 925, 3290), (k * 164, 994, 3290), (k * 124, 1078, 3290), (k * 100, 1118, 3290), (k * 74, 1136, 3290)]
        part('glass__side', 'Glass', g.pane([P(*q) for q in up], [P(*q) for q in edge[3:]]))
        part('cockpit__frames', 'Camo', P.rod(front if L == 0 else front[::3], r, n), P.rod(edge if L == 0 else edge[::2], r, n), P.rod([(k * 287, 668, 3556), (k * 262, 780, 3556), (k * 218, 893, 3556), (k * 203, 926, 3570)], r * 0.8, n),
             P.rod([(k * FOOT[0], FOOT[1] - 4, FOOT[2]), (k * 200, 728, 3110), (k * 286, 668, 3290)], r, n), P.rod([(k * 160, 1004, 3290), (k * 167, 1004, 3497)], r * 0.8, n))
    part('glass__front', 'Glass', g.pane([P(-FOOT[0], *FOOT[1:]), P(-TOP[0], *TOP[1:])], [P(FOOT[0], *FOOT[1:]), P(TOP[0], *TOP[1:])]))
    part('cockpit__frames', 'Camo', P.rod([(-x, h, 3290) for x, h in HOOP[:-1]] + [(x, h, 3290) for x, h in HOOP[::-1]], r + 2, n), P.rod([(-FOOT[0], *FOOT[1:]), (FOOT[0], *FOOT[1:])], r, n), P.rod([(-68, 1140, 3462), (0, 1150, 3462), (68, 1140, 3462)], r, n))
    part('cockpit__roof', 'Camo', g.shell(a_([P(a_((-70, 0, 70)), a_((1136, 1152, 1136)) + 4, s) for s in (3262, 3468)]), a_([P(a_((-70, 0, 70)), a_((1136, 1152, 1136)) - 4, s) for s in (3262, 3468)])))


def engine(L, part):
    o = lambda q: P(0, 0, 0) - (0, 0, q)                                     # noqa: E731
    n = (56, 28, 14, 8)[L]
    if L < 3:
        inner = [(1316, 494), (900, 520), (498, 540), (360, 505), (310, 462)]
        out = COWL if L == 0 else COWL[::2] + COWL[-1:] if L == 1 else [COWL[i] for i in (0, 3, 6, 8, 10, 13)]
        part('engine__cowl', 'Camo', turned([(r, -s) for s, r in out] + [(r, -s) for s, r in (inner if L < 2 else inner[::4])] + [(out[0][1], -out[0][0])], P(0, 0, 0), (0, 0, 1), 8, exactly=n))
        part('engine__gills', 'Black', turned([(370, -1290), (500, -1290), (500, -1296), (370, -1296), (370, -1290)], P(0, 0, 0), (0, 0, 1), 8, exactly=n), last=1)
        for i in range(LUMPS):
            t = np.radians(360 / LUMPS * (i + 0.5))
            rows = [(492, 552, 2, 3), (506, 556, 30, 24), (540, 560, 50, 40), (610, 562, 62, 52), (700, 561, 61, 52), (800, 551, 50, 44), (910, 534, 34, 32), (1040, 519, 16, 18), (1160, 512, 2, 4)]
            rows = rows if L == 0 else [rows[k] for k in (0, 3, 5, 8)] if L == 1 else [rows[k] for k in (0, 3, 8)]
            part('engine__lumps', 'Camo', g.drop(P, [(r * np.sin(t), r * np.cos(t), s, w, d, np.degrees(t)) for s, r, w, d in rows], (14, 7, 4)[L]))
        # what stands behind the ring: two rows of seven cylinders, pushrods, wires, the crankcase
        for row, (s, first) in enumerate(((470, 0.0), (700, 180 / 7))):
            for i in range(7):
                t = np.radians(first + i * 360 / 7)
                d = a_((np.sin(t), np.cos(t), 0))
                at = P(0, 0, s)
                if L == 0:
                    fins = [(74 if q % 2 else 88, 215 + 12.5 * q) for q in range(15)] if row == 0 else [(82, 215), (82, 400)]
                    part('engine__cylinders', 'Engine', turned([(0, 190), (62, 190), (62, 212)] + fins + [(70, 412), (58, 440), (0, 444)], at, d, 12, exactly=12 if row == 0 else 8))
                elif L == 1 and row == 0:
                    part('engine__cylinders', 'Engine', turned([(0, 190), (84, 215), (84, 405), (56, 440), (0, 444)], at, d, 8, exactly=8))
                if L == 0 and row == 0:
                    side = a_((np.cos(t), -np.sin(t), 0))
                    for k in (-1, 1):
                        part('engine__rods', 'Black', c.rod([at + d * 196 + side * 34 * k + (0, 0, 104), at + d * 400 + side * 52 * k + (0, 0, 84)], 10, 5))
                        part('engine__caps', 'Engine', turned([(0, 392), (34, 392), (34, 428), (0, 434)], at + side * 50 * k + (0, 0, 62), d, 8, exactly=6))
        part('engine__back', 'Black', turned([(0, -900), (520, -900), (520, -906), (0, -906)], P(0, 0, 0), (0, 0, 1), 8, exactly=n))
        part('engine__case', 'Hub', turned([(0, -240), (96, -246), (120, -262), (150, -286), (186, -330), (204, -372), (208, -440), (208, -900), (0, -900)], P(0, 0, 0), (0, 0, 1), 28))
        part('engine__casebolts', 'Steel', *[turned([(0, -4), (9, -4), (9, 8), (0, 10)], P(178 * np.sin(t), 178 * np.cos(t), 322), (0.66 * np.sin(t), 0.66 * np.cos(t), 0.75), 6, exactly=5) for t in np.linspace(0, 2 * np.pi, 14, endpoint=False)], last=0)
        # the intake under the cowling, the two exhausts
        lip = 2 if L else 4
        mouth = lambda s, d, r=1.0: P(*(a_([(-86, -500), (-86, -640), (-60, -690), (60, -690), (86, -640), (86, -500)]).T * a_([[r], [1]])), s) + a_((0, d, 0))      # noqa: E731
        part('engine__intake', 'Camo', g.loft([mouth(548, 0), mouth(560, -8), mouth(1180, -8), mouth(1290, 40), mouth(1400, 130)][:: 1 if L < 2 else 4]))
        part('engine__mouth', 'Black', P.box(-68, 68, -672, -560, 544, 560), last=lip)
        for k in (-1, 1):
            way = [(k * 300, -330, 1130), (k * 372, -420, 1190), (k * 372, -505, 1262), (k * 352, -556, 1350), (k * 340, -572, 1420)]
            part('engine__exhausts', 'Rust', P.rod(way if L == 0 else way[::2], 46, 10))
            part('engine__exhaustholes', 'Black', turned([(0, -2), (38, -2), (38, 2), (0, 2)], P(k * 339.6, -572.6, 1423), (k * -0.17, -0.22, -1), 10), last=0)
    else:
        part('engine__cowl', 'Camo', turned([(0, -330), (440, -330), (500, -280), (560, -498), (560, -720), (506, -1316), (0, -1316)], P(0, 0, 0), (0, 0, 1), 8, exactly=n))
    part('vrtule__hub', 'Hub', turned([(0, 0), (34, -2), (40, -10), (40, -38), (92, -42), (104, -60), (104, -196), (92, -212), (150, -222), (156, -232), (150, -244), (0, -244)][:: 1 if L < 2 else 2] + [(0, -244)] * (L > 1), P(0, 0, 0), (0, 0, 1), (20, 14, 8, 5)[L] if L < 2 else 8))


def airscrew(L, part):
    s, _ = AIRSCREW
    for t in (0, 120, 240):
        part('listy__blades', 'Blade', g.blade(P, s, t + 180, BLADES if L == 0 else BLADES[::2] + BLADES[-1:] if L == 1 else [BLADES[i] for i in (0, 4, 9)], (12, 8, 5, 4)[L]))
        q = np.radians(t + 180)
        part('listy__roots', 'Hub', turned([(62, 60), (62, 128), (52, 134), (50, 178), (0, 178)], P(0, 0, s), (np.sin(q), np.cos(q), 0), 10), last=1)


def wings(L, part):
    n = (17, 10, 6, 3)[L]
    r = WING.rows[:, 0]
    spans = [np.unique(np.r_[r, np.linspace(1200, 4500, 8)]), r[[0, 1, 2, 4, 5, 6, 7, 9, 11, 13, 15, 16, 18, 20, 22]], r[[0, 2, 5, 7, 13, 16, 18, 22]], r[[0, 7, 14, 18]]][L]
    for side, name in ((-1, 'left'), (1, 'right')):
        w = name + '_wing__'
        part(w + 'skin', 'Camo', g.flat_wing(WING, P, side, n, spans))
        z, s = LEG
        part(w + 'legdoor', 'Camo', g.plate(WING, P, side, lambda t: ((760 + 760 * t, s - 92 + 22 * t), (760 + 760 * t, s + 92 - 22 * t)), 9, (6, 2) if L == 0 else (2, 1)), last=1)
        x, s, q = WHEEL
        half = lambda t: q * np.sqrt(np.clip(1 - (1 - 2 * t) ** 2, 0.004, 1))                                                                                        # noqa: E731
        ends = lambda t: ((x + q * (2 * t - 1), s - half(t)), (x + q * (2 * t - 1), s + half(t)))                                                                      # noqa: E731
        part(w + 'wheeldoor', 'Camo', g.plate(WING, P, side, lambda t: ends(0.5 - 0.5 * np.cos(np.pi * t)), 9, (12, 4) if L == 0 else (6, 2)), last=1)
        at = float(WING.height(5010, 1880, 1) + WING.height(5010, 1880, -1)) / 2
        part(w + 'light', 'Red' if side < 0 else 'Green', g.drop(P, [(side * 5010, at, 1838, 2, 2, 0), (side * 5010, at, 1850, 20, 18, 0), (side * 5010, at, 1900, 22, 20, 0)], 8), last=0)
        for v in (3000, 3900, 4800) if L < 2 else ():      # the ailerons' brackets with their balances
            le, te, _, _ = WING.at(v)
            q = HINGES['wing'] + (4830 - v) * 0.0405
            b = float(WING.height(v, q, -1))
            part(w + 'brackets', 'Camo', g.loft([P(side * v + 9 * a_((-1, 1, 1, -1)), b + a_((8, 8, -d, -d)), s_) for s_, d in ((q - 70, 2), (q - 20, 34), (q + 30, 30), (q + 90, 2))]), last=0)
    part('left_wing__pitot', 'Steel', P.rod([(-4159, -150, 1800), (-4159, -159, 1420)], 15, 6), P.rod([(-4159, -159, 1424), (-4159, -160, 1302)], 8, 5), last=1)


def tail(L, part):
    n = (12, 7, 4, 2)[L]
    r, q = TAIL.rows[:, 0], FIN.rows[:, 0]
    pick = [slice(None), a_((0, 2, 4, 6, 7, 9, 11)), a_((0, 2, 6, 8, 11)), a_((0, 5, 9))][L]
    for side in (-1, 1):
        part('elevator__skin', 'Camo', g.flat_wing(TAIL, P, side, n, r[pick]))
    part('rudder__skin', 'Camo', g.upright(FIN, P, n, q[[slice(None), a_((0, 2, 3, 5, 7, 8, 10, 12)), a_((0, 2, 5, 8, 10, 12)), a_((0, 5, 9))][L]]))


def guns(L, part):
    x, h = GUNS
    for k, name in ((-1, 'weapon_l00'), (1, 'weapon_r00')):
        part(name + '__barrel', 'Steel', turned([(9, 0), (19, 0), (19, -60), (15, -64), (15, -96), (27, -100), (27, -330), (0, -330), (0, -20), (9, -20)] if L == 0 else [(0, 0), (19, 0), (26, -110), (26, -330), (0, -330)], P(k * x, h, 1396), (0, 0, 1), 10), last=2)
        if L == 0:
            part(name + '__slots', 'Black', *[turned([(0, 24.5), (6, 24.5), (6, 28.4), (0, 28.4)], P(k * x, h, s), (np.sin(t), np.cos(t), 0), 6, exactly=6) for s in (1520, 1562, 1604) for t in np.radians((-100, -45, 0, 45, 100))])
        part('fuselage__troughs', 'Camo', g.drop(P, [(k * x, h - 14, 1540, 3, 3, 0), (k * x, h - 8, 1580, 42, 26, 0), (k * x, h, 1660, 60, 40, 0), (k * x, h + 6, 1760, 58, 42, 0), (k * x, h + 14, 1890, 30, 26, 0), (k * x, h + 18, 1990, 2, 2, 0)], (12, 8)[min(L, 1)]), last=1)


def text(level):
    """The whole aeroplane at a level as Sculta's text."""
    L = c._STATE['L'] = level
    c._STATE['corner'] = (4, 2, 1, 0)[L]
    out = ['# Written by tools/macchi_source.py, level %d' % L, 'units("mm")', 'smooth(40)']
    count = {}

    def part(name, mat, *e, last=3, first=0):
        if not first <= L <= last:
            return
        for x in [x for x in e if x]:
            i = count[name] = count.get(name, -1) + 1
            out.append('%s_%d = (%s)%s | mat("%s",color=%s,roughness=0.7)' % (name, i, x, '' if name.split('__')[1] in OWN else ' | unwrap()', mat, MATS[mat]))
    for how in (fuselage, cockpit, screen, engine, airscrew, wings, tail, guns):
        how(L, part)
    return '\n'.join(out) + '\n'


if __name__ == '__main__':
    with open(os.path.join(sys.argv[2], 'Macchi_%s.sculta' % sys.argv[1]), 'w', newline='\n', encoding='utf-8') as fp:
        fp.write(text(int(sys.argv[1])))
