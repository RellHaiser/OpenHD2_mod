"""The shape of the Messerschmitt Bf 109 F-4/trop (1942, with the sand filter), for Sculta (https://github.com/wrong-nebula/sculta).

    python tools/bf109_source.py LEVEL DIR        writes DIR/Bf109_LEVEL.sculta

LEVEL is 0 (near) to 3 (far). tools/build_fighters.py calls text(LEVEL) and does the rest; a part is named <frame of the model>__<part>.
It flies: the wheels lie in their wells. Millimetres; the tables have S (how far behind the spinner's tip) and H (over the propeller's axis), as fighter_shapes.py explains.
The F had no guns in its wings, but a cannon that fires through the spinner and two machine guns on the engine.

What it is measured from: a three-view drawing of an F-2 on Wikimedia Commons, brought to 9.92 m of span and 8.85 m of length, and photographs of F-4s in museums.
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import citroen_source as c          # noqa: E402
import fighter_shapes as g          # noqa: E402
from fighter_shapes import a_, smooth, turned      # noqa: E402

NOSE, AXIS = 4340.0, 706.0                               # where the game's Bf 109 has its spinner
P = g.Place(NOSE, AXIS)
SPAN = 4962.0

# ---- the body: S; H of its top and its bottom, half its width, H where it is widest -----------------------------------------------------------
BODY = a_([
    (512, 343, -352, 334, 0), (700, 393, -388, 341, 2), (1007, 450, -434, 356, 6), (1225, 478, -455, 366, 10), (1442, 508, -466, 370, 14), (1660, 532, -473, 372, 18), (1878, 552, -480, 374, 24), (2107, 574, -493, 376, 30),
    (2313, 592, -508, 380, 38), (2531, 605, -520, 384, 46), (2748, 612, -526, 385, 54), (2886, 613, -527, 385, 60), (3400, 613, -526, 381, 60), (3907, 613, -503, 366, 60), (4268, 852, -480, 354, 112), (4354, 846, -473, 351, 124),
    (4710, 818, -436, 336, 152), (5062, 798, -393, 318, 176), (5416, 779, -345, 298, 200), (5770, 759, -292, 276, 224), (6124, 735, -235, 250, 248), (6477, 711, -172, 222, 270), (6831, 684, -105, 191, 290), (7186, 653, -34, 159, 310),
    (7540, 600, 43, 126, 326), (7893, 540, 118, 88, 340), (8246, 480, 196, 44, 346), (8290, 440, 240, 20, 346)], float)
TILT = 0.876                                             # the edge behind the cockpit leans back: S for each mm of H over the sill
HOOD = 2886.0, 3200.0, 3907.0                            # S: windscreen, sliding part (it opens sideways), its end
SILL_H = 440.0
SILL = np.arcsin((SILL_H - 60) / (613 - 60))

# ---- wings: span, S of the leading and of the trailing edge, lowest and highest H ---------------------------------------------------------
WING = g.Wing([(0, 1968, 4180, -495, -196), (389, 1976, 4161, -492, -194), (435, 1980, 4117, -491, -193), (532, 1984, 4072, -489, -190), (726, 1996, 4039, -474, -178), (1116, 2020, 3975, -431, -150), (1375, 2037, 3923, -393, -130),
               (2024, 2077, 3807, -300, -76), (2413, 2100, 3738, -243, -43), (2802, 2130, 3669, -189, -12), (3321, 2161, 3571, -117, 30), (3970, 2201, 3490, -30, 86), (4359, 2226, 3388, 21, 119), (4521, 2240, 3345, 43, 131),
               (4651, 2277, 3266, 61, 140), (4780, 2342, 3142, 80, 149), (4865, 2423, 3020, 95, 152), (4910, 2495, 2926, 105, 151), (4943, 2572, 2832, 115, 148), (4962, 2680, 2712, 130, 134)], droop=12.0)
TAIL = g.Wing([(0, 7526, 8391, 737, 827), (184, 7528, 8391, 738, 826), (286, 7540, 8478, 740, 824), (422, 7556, 8464, 742, 822), (762, 7601, 8452, 749, 815), (1103, 7646, 8393, 757, 807), (1273, 7668, 8374, 762, 802),
               (1362, 7703, 8311, 767, 797), (1402, 7762, 8218, 772, 792), (1420, 7880, 8070, 779, 785)], chord=0.5)
FIN = g.Wing([(206, 8190, 8330, -8, 8), (236, 7980, 8500, -30, 30), (290, 7700, 8700, -44, 44), (345, 7500, 8838, -50, 50), (420, 7360, 8878, -52, 52), (560, 7250, 8872, -52, 52), (653, 7195, 8858, -51, 51), (706, 7345, 8849, -49, 49),
              (760, 7395, 8838, -47, 47), (860, 7465, 8806, -44, 44), (946, 7524, 8777, -41, 41), (1100, 7620, 8705, -36, 36), (1254, 7715, 8630, -30, 30), (1330, 7763, 8578, -27, 27), (1400, 7815, 8500, -22, 22), (1457, 7860, 8424, -17, 17),
              (1494, 7900, 8330, -12, 12), (1512, 7985, 8260, -7, 7), (1519, 8080, 8170, -3, 3)], chord=0.5)
HINGES = {'wing': 3130.0, 'tail': 8130.0, 'fin': 8250.0}
AILERON = 2802.0, 4370.0
SLAT = 2400.0, 4370.0
WHEEL = 1484.0, 2396.0, 322.0                            # span, S and radius of the well

SPINNER = [(0, 12), (20, 62), (60, 124), (136, 212), (245, 275), (353, 318), (440, 338), (500, 344)]
GUNS = 113.0, 545.0
BLADES = [(300, 120, 96, 62, 0), (400, 176, 70, 55, 4), (560, 232, 50, 47, 8), (800, 262, 35, 38, 10), (1050, 250, 25, 31, 8), (1250, 204, 17, 27, 4), (1370, 146, 11, 25, 0), (1430, 84, 7, 24, 0), (1452, 20, 4, 24, 0)]
AIRSCREW = 374.0, 1452.0
EYES = 696.0, 3580.0
CLOTH = 132, 118, 88
INSIDE = 66, 68, 68
GRIME = 0.8
TIP = 172, 170, 162                                      # the blades' tips are white
DIALS = ((-165, 480, 33), (-88, 494, 38), (0, 500, 40), (88, 494, 38), (165, 480, 33), (-190, 400, 28), (-118, 404, 36), (-36, 408, 38), (46, 408, 38), (124, 404, 34), (190, 400, 24), (-150, 326, 26), (-84, 322, 28), (84, 322, 28), (150, 326, 26))
POINTS = {'vrtule': P(0, 0, 400) / 1e3, 'bluur': P(0, 0, AIRSCREW[0]) / 1e3, 'weapon': P(0, 0, -10) / 1e3, 'bilboard': P(0, 0, -90) / 1e3, 'bilboard_l00': P(-GUNS[0], GUNS[1] + 14, 1500) / 1e3, 'bilboard_r00': P(GUNS[0], GUNS[1] + 14, 1500) / 1e3}
OPENED = ('engine__filter', 'engine__duct', 'engine__bath', 'left_wing__radiator', 'right_wing__radiator', 'fuselage__bumps')

MATS = {'Camo': (0.35, 0.25, 0.12), 'Hub': (0.35, 0.4, 0.42), 'Blade': (0.03, 0.05, 0.04), 'Black': (0.02, 0.02, 0.02), 'Engine': (0.2, 0.2, 0.2), 'Inside': (0.1, 0.1, 0.1), 'Dial': (0.1, 0.1, 0.1),
        'Leather': (0.12, 0.06, 0.03), 'Jacket': (0.3, 0.26, 0.18), 'Skin': (0.5, 0.3, 0.2), 'Webbing': (0.4, 0.37, 0.28), 'Rubber': (0.03, 0.03, 0.03), 'Steel': (0.2, 0.2, 0.2), 'Rust': (0.12, 0.07, 0.04), 'Red': (0.4, 0.02, 0.02),
        'Green': (0.02, 0.3, 0.08), 'Glass': (0.3, 0.35, 0.4), 'Wire': (0.05, 0.05, 0.05)}
OWN = ('skin', 'filter', 'duct', 'bath', 'radiator', 'bumps')      # build_fighters.py lays these surfaces out itself


def body(s, i):
    return np.interp(s, BODY[:, 0], BODY[:, i]) if np.size(s) and np.any((np.asarray(s) > 3850) & (np.asarray(s) < 4300)) else smooth(s, BODY[:, 0], BODY[:, i])


def section(b, n):
    """X, H, S of the ring that starts at S = b; behind the cockpit its upper part leans back."""
    half = n // 2
    m = int(round(half * 0.58))
    t = np.r_[np.linspace(-np.pi / 2, SILL, m + 1), np.linspace(SILL, np.pi / 2, half - m + 1)[1:]]
    lean = TILT * np.clip(1 - (b - HOOD[2]) / 1300, 0, 1) if b >= HOOD[2] - 1 else 0.0
    s = np.full(len(t), float(b))
    for _ in range(12):
        top, low, w, mid = (np.array([float(body(q, i)) for q in s]) for i in range(1, 5))
        h = mid + np.where(t > 0, top - mid, mid - low) * np.sign(np.sin(t)) * np.abs(np.sin(t)) ** (2 / np.where(t > 0, 2.0, 2.2))
        s = b + lean * np.maximum(h - SILL_H, 0)
    x = w * np.abs(np.cos(t)) ** (2 / np.where(t > 0, 2.0, 2.2))
    x[0] = x[-1] = 0
    r = np.stack((x, h, s), 1)
    return np.r_[r, (r[1:-1] * (-1, 1, 1))[::-1]], m, half


def on_top(x, s):
    """H of the body's upper side at x."""
    top, w, mid = (float(body(s, i)) for i in (1, 3, 4))
    return mid + (top - mid) * np.sqrt(np.clip(1 - (np.asarray(x) / w) ** 2, 0, 1))


def opening(x, h, s):
    """Where the skin is cut out for the cockpit."""
    return (h > SILL_H + 2) & (s > HOOD[0]) & (s < HOOD[2] + TILT * (h - SILL_H) - 2)


def fuselage(L, part):
    n = (44, 26, 14, 10)[L]
    S = [np.r_[512, np.linspace(620, 2700, 14), np.linspace(3040, 3760, 5), np.linspace(4040, 7893, 22), 8110, 8246], np.r_[512, 760, 1200, 1700, 2250, 3400, np.linspace(4200, 7893, 10), 8246], a_((512, 1100, 2000, 4600, 5770, 7186, 8246)),
         a_((512, 1700, 5062, 8246))][L]
    S = np.unique(np.r_[S, HOOD[0], HOOD[2], 8290.0])
    part('fuselage__skin', 'Camo', g.loft([P(*section(s, n)[0].T) for s in S]))
    part('fuselage__plate', 'Black', turned([(0, -506), (332, -506), (332, -520), (0, -520)], P(0, 0, 0), (0, 0, 1), 8, exactly=(40, 24, 12, 8)[L]), last=1)
    at = P(0, -98, 7930)                                 # the tail wheel
    part('fuselage__tyre', 'Rubber', turned([(80, -32), (122, -42), (140, -25), (145, 0), (140, 25), (122, 42), (80, 32), (0, 28), (0, -28)], at, (1, 0, 0), 18), last=2)
    part('fuselage__disc', 'Hub', turned([(0, -34), (74, -29), (74, 29), (0, 34)], at, (1, 0, 0), 14), last=1)
    part('fuselage__fork', 'Hub', P.rod([(0, 180, 7800), (0, 60, 7836), (54, 10, 7862), (60, -98, 7930)], 17, 7), P.rod([(66, -98, 7930), (-44, -98, 7930)], 13, 6), last=1)
    part('fuselage__fork', 'Hub', P.rod([(0, 180, 7800), (0, -98, 7930)], 24, 4), first=2, last=2)
    # the aerial: mast and wire
    part('fuselage__mast', 'Camo', g.loft([P(w * a_((0, 1, 0, -1)), h, s + d * a_((-1, 0, 1, 0))) for h, s, w, d in ((848, 4210, 16, 32), (1318, 4200, 8, 16), (1330, 4200, 4, 8))]), last=2)
    part('fuselage__wire', 'Wire', P.rod([(0, 1312, 4204), (0, 1500, 7885)], 3.0, 3), last=0)
    # small things: the oil and the fuel cap's rims, a handhold, the bumps over the breeches of the guns
    x, h = GUNS
    for k in (-1, 1):
        part('fuselage__bumps', 'Camo', g.drop(P, [(k * x, h - 30, 1700, 2, 2, 0), (k * x, h - 16, 1745, 38, 30, 0), (k * x, h - 4, 1840, 50, 36, 0), (k * x, h + 12, 1990, 34, 24, 0), (k * x, h + 24, 2150, 2, 2, 0)], (12, 8)[min(L, 1)]), last=1)
        part('fuselage__scoops', 'Camo', g.drop(P, [(k * 372, 175, 2140, 3, 24, 90 * k), (k * 382, 175, 2160, 22, 34, 90 * k), (k * 384, 175, 2210, 12, 32, 90 * k), (k * 380, 175, 2270, 2, 20, 90 * k)], 8), last=0)
        name = ('weapon_l00', 'weapon_r00')[k > 0]
        rows = [(s, k * x + w * a_((-1, -0.4, 0.4, 1))) for s, w in ((1075, 3), (1180, 18), (1330, 30), (1500, 38), (1660, 42), (1760, 40))]
        part(name + '__trough', 'Black', g.shell(*[a_([P(v, on_top(v, s) + d, s) for s, v in rows]) for d in (2.5, -20)]), last=1)
        part(name + '__barrel', 'Steel', turned([(6, 0), (13, 0), (13, -40), (11, -44), (11, -90), (16, -94), (16, -260), (0, -260), (0, -16), (6, -16)] if L == 0 else [(0, 0), (13, 0), (15, -260), (0, -260)], P(k * x, h + 6, 1540), (0, -0.04, 1), 9), last=1)


def cockpit(L, part):
    s0, _, s1 = HOOD
    n = (44, 26, 14, 10)[L]
    r, m, half = section(s0, n)
    deck = r[m:2 * half - m + 1]                         # the edge in front, from the right sill over the top to the left one
    part('cockpit__cover', 'Black', g.loft([P(deck[:, 0] * k, SILL_H - 20 + (deck[:, 1] - SILL_H) * k, np.full(len(deck), q)) for q, k in ((s0 - 10, 1.0), (s0 + 60, 0.985), (3052, 0.93))]))
    r, m, half = section(s1, n)
    back = r[m:2 * half - m + 1]                         # the leaning edge behind
    A = a_([P(back[:, 0] * k, back[:, 1], back[:, 2]) for k in (1.0, 0.3, -0.3, -1.0)][:: 1 if L < 2 else 3]).transpose(1, 0, 2)
    k = len(A) // 2 + 1
    part('cockpit__shelf', 'Inside', g.shell(A[:k], A[:k] - (0, 12, 0)))
    if L < 3:
        w = 252.0
        top = SILL_H - 4
        part('cockpit__tub', 'Inside', P.box(-w - 14, w + 14, -120, -108, s0 - 10, s1 + 16), P.box(-w - 14, -w, -120, top, s0 - 10, s1 + 16), P.box(w, w + 14, -120, top, s0 - 10, s1 + 16), P.box(-w - 14, w + 14, -120, top, s1 + 4, s1 + 16), P.box(-w - 14, w + 14, -120, top - 20, s0 - 10, s0 + 2))
        for k in (-1, 1):
            part('cockpit__ledge', 'Inside', P.box(*sorted((k * 246, k * 279)), SILL_H - 14, SILL_H - 2, s0, s1 + 6), last=2)
    else:
        part('cockpit__tub', 'Inside', P.box(-262, 262, 390, SILL_H - 6, s0 - 6, s1 + 6))
    part('cockpit__panel', 'Black', P.box(-236, 236, 270, 440, 3040, 3056), last=2)
    for dx, dh, q in DIALS:
        part('cockpit__dials', 'Dial', turned([(0, 0), (q, 0), (q, 7), (q - 5, 9), (q - 6, 5), (0, 5)], P(dx, dh, 3052 if dh > 420 else 3056), (0, 0, -1), 14), last=0)
    part('cockpit__sight', 'Black', P.box(-34, 34, 590, 634, 3010, 3080), turned([(0, 0), (22, 0), (24, 26), (0, 26)], P(0, 634, 3040), (0, 1, 0), 10), P.box(-30, 30, 652, 720, 3034, 3040), last=0)
    part('cockpit__stick', 'Black', P.rod([(0, -100, 3420), (0, 120, 3410), (0, 230, 3400)], 14, 6), turned([(16, 0), (20, 40), (19, 110), (0, 118)], P(0, 220, 3401), (0, 1, 0.1), 8), last=0)
    part('cockpit__seat', 'Inside', P.box(-210, 210, -40, -10, 3500, 3800), P.box(-210, 210, -40, 430, 3780, 3806), last=1)
    part('cockpit__levers', 'Black', *[P.rod([(-240, 240, q), (-222, 340, q - 20)], 8, 5) for q in (3300, 3350)], last=0)
    armour = [(-190, 440), (-186, 640), (-120, 766), (-50, 800), (50, 800), (120, 766), (186, 640), (190, 440)]
    part('cockpit__armour', 'Inside', g.loft([P(a_(armour)[:, 0], a_(armour)[:, 1], q) for q in (3858, 3868)]), last=2)
    part('cockpit__headrest', 'Leather', g.loft([P(w * a_((-1, -0.8, 0.8, 1, 0.8, -0.8)), 700 + t * a_((0, 1, 1, 0, -1, -1)), q) for q, w, t in ((3862, 100, 70), (3834, 100, 70), (3818, 80, 54))]), last=1)
    g.pilot(P, 0.0, EYES[0], EYES[1], L, part, 'cockpit', ((-190, 260, 3390), (20, 300, 3392)))


ARCH = [(285, 440), (262, 520), (226, 640), (190, 756), (164, 824), (138, 845), (0, 853), (-138, 845), (-164, 824), (-190, 756), (-226, 640), (-262, 520), (-285, 440)]      # a hoop of the hood: X, H
FRONT = [(281, 444, 2890), (240, 494, 2890), (186, 546, 2890), (122, 588, 2890), (106, 838, 3050)]      # the windscreen's lower edge, up to the flat pane's upper corner


def even(P_, n):
    """n points evenly along the line P_."""
    P_ = a_(P_, float)
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P_, axis=0), axis=1))]
    return np.stack([np.interp(np.linspace(0, d[-1], n), d, P_[:, i]) for i in range(P_.shape[1])], 1)


def hood(L, part):
    r, n = (13, 14, 16, 0)[L], (6, 5, 4, 3)[L]
    _, s1, s2 = HOOD
    at = lambda s, q=ARCH: [(x, h, s) for x, h in q]                         # noqa: E731
    ring, m, half = section(s2, (44, 26, 14, 10)[L])
    back = ring[m:2 * half - m + 1]
    if L == 3:
        part('glass__hood', 'Glass', g.loft([P(a_((-w, w, u, -u)), a_((h0, h0, h1, h1)), a_((s, s, s + d, s + d))) for s, w, h0, u, h1, d in ((2880, 270, 430, 120, 640, 0), (3060, 270, 430, 106, 838, 0), (3907, 280, 430, 160, 846, 0), (4240, 60, 760, 30, 846, 0))]))
        return
    pick = {0: slice(None), 1: slice(None), 2: a_((0, 2, 4, 8, 10, 12))}[L]
    whole = a_([P(*q) for q in at(s1)])
    if L == 0:
        edges = (whole[:5], whole[4:9], whole[8:])
        ends = [a_([P(*q) for q in at(s2)])[k] for k in (slice(0, 5), slice(4, 9), slice(8, 13))]
        for A, B in zip(edges, ends):                    # sides and roof apart: the light breaks at the frame between them
            part('glass__hood', 'Glass', g.pane(A, B))
    else:
        part('glass__hood', 'Glass', g.pane(whole[pick], a_([P(*q) for q in at(s2)])[pick]))
    m_ = (13, 9, 5)[L]
    part('glass__rear', 'Glass', g.pane([P(*q) for q in even(at(s2 + 4), m_)], [P(*q) for q in even(back - (0, 4, 0), m_)]))
    for k in (-1, 1):
        f_ = [(k * x, h, s) for x, h, s in FRONT]
        a = [(k * x, h, s) for x, h, s in at(s1, ARCH[:5])]
        part('glass__side', 'Glass', g.pane([P(*q) for q in f_], [P(*q) for q in a]))
        part('cockpit__frames', 'Camo', P.rod(f_, r, n), P.rod([(k * 284, 444, 2890), (k * 285, 444, 3300), (k * 285, 444, s2)], r * 1.1, n), P.rod([(k * 164, 826, s1), (k * 164, 826, s2)], r * 0.9, n), P.rod([(k * 106, 838, 3050), (k * 150, 834, s1)], r * 0.9, n),
             P.rod([(k * 278, 446, 2900), (k * 192, 742, s1 - 6)], r * 0.8, n) if L < 2 else '')
        part('cockpit__frames', 'Camo', P.rod([(k * (x + 1), h, 3560) for x, h in ARCH[:5]], r * 0.6, n), last=1)
    part('glass__front', 'Glass', g.pane([P(-122, 588, 2890), P(-106, 838, 3050)], [P(122, 588, 2890), P(106, 838, 3050)]))
    part('glass__front', 'Glass', g.pane([P(-106, 838, 3050), P(-60, 846, 3052), P(60, 846, 3052), P(106, 838, 3050)], [P(-148, 838, s1), P(-60, 851, s1), P(60, 851, s1), P(148, 838, s1)]))
    part('cockpit__frames', 'Camo', *[P.rod(at(s, ARCH if L == 0 else [ARCH[i] for i in (0, 2, 4, 6, 8, 10, 12)]), r, n) for s in (s1, s2)], P.rod([(-122, 588, 2890), (-60, 606, 2890), (60, 606, 2890), (122, 588, 2890)], r, n), P.rod([(-106, 838, 3050), (0, 847, 3051), (106, 838, 3050)], r, n))
    part('cockpit__frames', 'Camo', P.rod([(0, 853, s2), (0, 856, 4200)], r * 0.8, n), last=1)


def engine(L, part):
    # exhausts: six stubs a side under a ledge
    for k in (-1, 1):
        x = lambda s: k * float(body(s, 3))                                  # noqa: E731
        if L < 2:
            for i in range(6):
                s = 850 + i * 176
                part('engine__exhausts', 'Rust', g.loft([P(x(s) + k * dx + k * w * a_((-1, 1, 1, -1)), -150 + d + t * a_((-1, -1, 1, 1)), s + ds) for ds, dx, w, d, t in ((0, -30, 30, 12, 26), (50, 14, 24, 6, 30), (118, 40, 17, -4, 33), (150, 44, 15, -8, 33))]))
                part('engine__exhaustholes', 'Black', P.box(*sorted((x(s) + k * 33, x(s) + k * 55)), -188, -128, s + 149, s + 153), last=0)
        else:
            part('engine__exhausts', 'Rust', g.loft([P(x(s) + k * 30 * a_((-1, 1, 1, -1)), -155 + 34 * a_((-1, -1, 1, 1)), s) for s in (850, 1860)]), last=2)
        rows = [(790, 4), (840, 48), (1350, 50), (1880, 48), (1950, 4)]
        part('engine__ledge', 'Camo', g.shell(*[a_([P(x(s) + k * a_((-24, e)), h - 0.12 * a_((-24, e)), s) for s, e in rows]) for h in (-100, -108)]), last=2)
    # the oil cooler's bath under the engine
    bath = lambda s, w, low, r=0.0: P(w * a_((1, 1, 0.93, 0.78, 0, -0.78, -0.93, -1, -1)), a_((-380, low + 60, low + 18, low, low - 6, low, low + 18, low + 60, -380)), s)      # noqa: E731
    rows = [(1236, 244, -536), (1262, 250, -552), (1420, 252, -574), (1640, 250, -578), (1840, 236, -560), (1985, 214, -508), (2060, 190, -470)]
    part('engine__bath', 'Camo', g.loft([bath(*q) for q in (rows if L == 0 else rows[::2] if L == 1 else [rows[i] for i in (0, 3, 6)])]))
    part('engine__mouth', 'Black', g.loft([bath(s, 226, -524) for s in (1230, 1234)]), last=1)
    part('engine__bars', 'Steel', *[P.box(q - 5, q + 5, -528, -430, 1224, 1236) for q in (-150, -75, 0, 75, 150)], last=0)
    # the sand filter on the left, before the supercharger's mouth
    x, h = -478.0, 100.0
    part('engine__filter', 'Camo', turned([(0, -1336), (40, -1339), (70, -1352), (88, -1378), (92, -1410), (92, -1470), (97, -1474), (97, -1492), (92, -1496), (92, -1690), (97, -1694), (97, -1712), (92, -1716), (90, -1800), (0, -1800)][:: 1 if L == 0 else 2], P(x, h, 0), (0, 0, 1), 18), last=2)
    part('engine__slots', 'Black', *[turned([(0, 89), (7, 89), (7, 95.5), (0, 95.5)], P(x, h, s), (np.sin(t), np.cos(t), 0), 6, exactly=5) for s in (1525, 1560, 1595, 1630, 1665) for t in np.radians(np.arange(0, 360, 36))], last=0)
    a = np.linspace(0, 2 * np.pi, (16, 10, 6, 5)[L], endpoint=False)
    part('engine__duct', 'Camo', g.loft([P(x0 + w * np.cos(a), h0 + t * np.sin(a), s) for s, x0, h0, w, t in ((1780, x, h, 91, 91), (1880, x + 8, h, 92, 92), (2040, x + 44, h - 2, 84, 90), (2200, x + 96, h - 6, 62, 78), (2340, x + 128, h - 10, 24, 50))][:: 1 if L == 0 else 2]), last=2)
    # the spinner with the cannon's muzzle
    m = (40, 24, 12, 8)[L]
    q = SPINNER if L == 0 else SPINNER[::2] + SPINNER[-1:] if L == 1 else [SPINNER[i] for i in (0, 2, 4, 7)]
    if L == 0:
        s = np.linspace(0, 500, 17) ** 1.25
        s = np.unique(np.r_[0, 8, s / s[-1] * 500])
        q = [(v, float(np.interp(v, *a_(SPINNER).T) if v < 30 else smooth(v, *a_(SPINNER).T))) for v in s]
    part('vrtule__spinner', 'Camo', turned([(0, 0)] + [(w, -v) for v, w in q] + [(0, -500)], P(0, 0, 0), (0, 0, 1), 8, exactly=m))
    part('vrtule__muzzle', 'Black', turned([(16, 0), (24, 0), (24, 24), (16, 24), (16, 0)], P(0, 0, 10), (0, 0, 1), 14), turned([(0, 0), (17, 0), (17, 6), (0, 6)], P(0, 0, 10), (0, 0, 1), 10), last=0)
    for t in (0, 120, 240):
        w = np.radians(t + 180)
        part('listy__blades', 'Blade', g.blade(P, AIRSCREW[0], t + 180, BLADES if L == 0 else BLADES[::2] if L == 1 else [BLADES[i] for i in (0, 3, 8)], (12, 8, 5, 4)[L]))
        part('listy__roots', 'Hub', turned([(0, 296), (84, 296), (84, 336), (66, 346), (62, 372), (0, 372)], P(0, 0, AIRSCREW[0]), (np.sin(w), np.cos(w), 0), 14), last=1)


def wings(L, part):
    n = (17, 10, 6, 3)[L]
    r = WING.rows[:, 0]
    spans = [np.unique(np.r_[r, 920, 1700]), r[[0, 1, 3, 4, 6, 8, 10, 12, 14, 15, 17, 19]], r[[0, 1, 4, 8, 12, 15, 17, 19]], r[[0, 4, 12, 16]]][L]
    for side, name in ((-1, 'left'), (1, 'right')):
        w = name + '_wing__'
        part(w + 'skin', 'Camo', g.flat_wing(WING, P, side, n, spans))
        # the radiator under the wing: a flat box, open before and behind
        def frame(s, u, v0=588.0, v1=1246.0, up=60.0):
            """A section of it: `u` mm under the wing's skin."""
            v = a_((v0, v1))
            k = WING.height(v, np.clip(s, 2200, 3600), -1)
            return P(side * a_((v0, v0, v0 + 18, v1 - 18, v1, v1)), a_((k[0] + up, k[0] - u + 16, k[0] - u, k[1] - u, k[1] - u + 16, k[1] + up)), s)
        rows = [(3140, 100), (3160, 106), (3380, 108), (3560, 92), (3640, 70)]
        part(w + 'radiator', 'Camo', g.loft([frame(*q) for q in (rows if L == 0 else rows[::2])]), last=2)
        part(w + 'mouth', 'Black', g.loft([frame(s, 88, 608, 1226) for s in (3134, 3138)]), last=1)
        part(w + 'outlet', 'Black', g.loft([frame(s, 56, 608, 1226) for s in (3642, 3646)]), last=1)
        # the wheel in its well
        x, s, q = WHEEL
        half = lambda t: q * np.sqrt(np.clip(1 - (1 - 2 * t) ** 2, 0.004, 1))                                                                                        # noqa: E731
        ends = lambda t: ((x + q * (2 * t - 1), s - half(t)), (x + q * (2 * t - 1), s + half(t)))                                                                      # noqa: E731
        part(w + 'well', 'Black', g.plate(WING, P, side, lambda t: ends(0.5 - 0.5 * np.cos(np.pi * t)), 3, (12, 4) if L == 0 else (6, 2)), last=2)
        e = 1e-3
        low = [P(side * v, WING.height(v, z, -1), z) for v, z in ((x, s), (x + 200, s), (x, s + 200))]
        out = np.cross(low[1] - low[0], low[2] - low[0])
        out = out / np.linalg.norm(out) * (-1 if out[1] > 0 else 1)
        part(w + 'tyre', 'Rubber', turned([(0, -20), (296, -20), (298, 0), (284, 10), (244, 16), (196, 14), (188, 8), (0, 8)] if L < 2 else [(0, -20), (296, -20), (290, 14), (0, 14)], low[0] + out * e, tuple(out), 28 if L == 0 else 16), last=2)
        part(w + 'disc', 'Hub', turned([(0, 0), (188, 0), (186, 11), (120, 17), (60, 13), (50, 22), (0, 24)], low[0], tuple(out), 24), last=1)
        part(w + 'legdoor', 'Camo', g.plate(WING, P, side, lambda t: ((560 + 640 * t, 2212 + 92 * t), (560 + 640 * t, 2212 + 92 * t + 196 - 36 * t)), 8, (6, 2) if L == 0 else (2, 1)), last=1)
        at = float(WING.height(4800, 2440, 1) + WING.height(4800, 2440, -1)) / 2
        part(w + 'light', 'Red' if side < 0 else 'Green', g.drop(P, [(side * 4800, at, 2342, 2, 2, 0), (side * 4800, at, 2354, 18, 16, 0), (side * 4800, at, 2410, 20, 18, 0)], 8), last=0)
        b = float(WING.height(3890, 3240, -1))           # the aileron's balance
        part(w + 'balance', 'Camo', P.rod([(side * 3890, b + 10, 3240), (side * 3890, b - 70, 3190), (side * 3890, b - 92, 3090)], 9, 5), turned([(0, -32), (18, -24), (24, 0), (18, 24), (0, 32)], P(side * 3890, b - 92, 3080), (0, 0, 1), 8), last=1)
    part('left_wing__pitot', 'Steel', P.rod([(-4656, 96, 2300), (-4656, 88, 1990)], 14, 6), P.rod([(-4656, 88, 1994), (-4656, 87, 1836)], 7, 5), last=1)


def tail(L, part):
    n = (12, 7, 4, 2)[L]
    r, q = TAIL.rows[:, 0], FIN.rows[:, 0]
    pick = [slice(None), a_((0, 1, 2, 4, 6, 7, 8, 9)), a_((0, 2, 5, 7, 9)), a_((0, 5, 8))][L]
    for side in (-1, 1):
        part('elevator__skin', 'Camo', g.flat_wing(TAIL, P, side, n, r[pick]))
    part('rudder__skin', 'Camo', g.upright(FIN, P, n, q[[slice(None), a_((0, 1, 3, 4, 6, 7, 9, 11, 13, 15, 16, 18)), a_((0, 2, 4, 6, 7, 11, 14, 16, 18)), a_((1, 4, 7, 12, 16))][L]]))


def text(level):
    """The whole aeroplane at a level as Sculta's text."""
    L = c._STATE['L'] = level
    c._STATE['corner'] = (4, 2, 1, 0)[L]
    out = ['# Written by tools/bf109_source.py, level %d' % L, 'units("mm")', 'smooth(40)']
    count = {}

    def part(name, mat, *e, last=3, first=0):
        if not first <= L <= last:
            return
        for x in [x for x in e if x]:
            i = count[name] = count.get(name, -1) + 1
            out.append('%s_%d = (%s)%s | mat("%s",color=%s,roughness=0.7)' % (name, i, x, '' if name.split('__')[1] in OWN else ' | unwrap()', mat, MATS[mat]))
    for how in (fuselage, cockpit, hood, engine, wings, tail):
        how(L, part)
    return '\n'.join(out) + '\n'


if __name__ == '__main__':
    with open(os.path.join(sys.argv[2], 'Bf109_%s.sculta' % sys.argv[1]), 'w', newline='\n', encoding='utf-8') as fp:
        fp.write(text(int(sys.argv[1])))
