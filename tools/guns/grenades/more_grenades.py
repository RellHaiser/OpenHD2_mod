"""more_grenades.py : the French F1 and the Soviet RGD-33, GREN2_VARIANT =
  f1fr   : F1 of 1915 with the automatic Billant igniter 1916 B, still the usual one in 1940. #FPV69GB* clips, w_f1frfpv / w_f1fr
  rgd33  : RGD-33 as it is thrown in the open. Clips of its own (#FPVRGD*, the game's stick grenade's with a hand fitted to the thicker handle), w_rgd33fpv / w_rgd33
  rgd33j : the same with the fragmentation jacket, w_rgd33jfpv / w_rgd33j
(item 431 `f1` in new_grenades.py is the SOVIET F-1 with the UZRG fuze.)

F1 traced from "French Hand Grenade" (side view; 55 mm thick = .1436 mm a pixel at 856 pixels), "F-1 France" and "Grenade F1 model 1916, Musee Somme 1916" on Wikimedia Commons, at .96 of the real size like
the other cast grenades, so that the clip's pin (y = 40.2, z = -14.8) meets its igniter. RGD-33 from "RGD-33 hand grenade at Great Patriotic War museum in Smolensk" (191 mm long = .2015 mm a pixel at 422),
the jacket from "Soviet RGD-33 hand grenade with fragmentation jacket", at real size.
Millimetres, game axes: x right, y up, z forward; levers and the RGD's safety slide on -z, towards the player."""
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
from cast import across, along, at, circ, round_poly, slab, tube, turn_x, turn_y, vertical

VARIANT = os.environ.get("GREN2_VARIANT", "f1fr").lower()
assert VARIANT in ("f1fr", "rgd33", "rgd33j"), VARIANT
RGD, JACKET = VARIANT != "f1fr", VARIANT == "rgd33j"
ROOT_NAME = {"f1fr": "w_f1fr", "rgd33": "w_rgd33", "rgd33j": "w_rgd33j"}[VARIANT]
TAG = "gren_" + VARIANT

# Baker settings (read by tools/bake.py)
WEIGHTED = True
UVANGLE = 66
UVMARGIN = 0.0016
UVPACK = "ADD"
WORLD_LODS = 4
FLAT = ()
FLATCOL = (12, 12, 13)
GAIN = {"f1fr": (1.0, 1.0), "rgd33": (1.0, 1.0), "rgd33j": (1.0, 1.0)}[VARIANT]


def _id(p, n):
    return np.array(p, float), np.array(n, float)


FRAMES = {"fpv": (_id, {"fpv_weapon": None, "safe": ["slide"]} if RGD else {"fpv_weapon": None, "packa": ["spoon"], "zavlacka": ["pin"], "kolecko": ["ring"]}), "world": (_id, {ROOT_NAME: None})}


# --------------------------------------------------------------------------- French F1

PIN_Y, PIN_Z = 40.2, -14.8
# height, radius, depth of the eight upright grooves there; the lines without a depth of their own are the bottoms of the level grooves
F1_RINGS = [(-52.5, 8.4, 0), (-51.4, 10.6, 0), (-47.4, 13.2, 0), (-45.6, 14.2, .8), (-44.7, 19.2, 3.4), (-32.2, 23.5, 4.4), (-28.7, 18.7, .4), (-25.4, 25.3, 4.6), (-17.6, 26.5, 4.6), (-14.3, 21.6, .4), (-11.0, 26.6, 4.6),
            (-0.8, 25.5, 4.6), (2.6, 20.6, .4), (6.0, 23.6, 4.4), (13.4, 19.8, 3.4), (16.4, 15.2, 1.8), (22.0, 13.6, 1.5), (27.4, 12.6, 1.0), (30.0, 11.4, 0), (32.8, 11.0, 0)]
# lever below the cap: height, z, half its width
F1_LEVER = [(47.6, -17.4, 8.6), (44.0, -20.0, 8.3), (38.0, -22.8, 7.6), (30.0, -25.8, 6.9), (20.0, -28.6, 6.1), (8.0, -30.6, 5.4), (-4.0, -31.1, 4.6), (-12.0, -31.0, 3.9), (-16.4, -30.7, 3.1), (-17.4, -30.5, 2.0)]
# its cap over the igniter's head: height, radius in front, how far it reaches back, half its width there
F1_CAP = [(47.2, 13.9, 18.8, 8.7), (50.6, 13.9, 18.0, 8.7), (54.0, 13.2, 16.4, 8.2), (56.6, 11.6, 13.6, 7.2), (58.6, 8.8, 9.8, 5.6), (59.7, 5.0, 5.6, 3.4)]


def f1_ring(y, r, dv, fine=True, w=3.7):
    s = w / 26.0
    o = []
    for k in range(8):
        a = math.pi / 8 + k * math.pi / 4
        mid = r * (math.cos(math.pi / 8 - s) if dv > .5 else 1.0)                          # a block's face is flat, neck and plug are round
        for t, q in ((0.0, r - dv), (s, r), (math.pi / 8, mid), (math.pi / 4 - s, r)) if fine else ((0.0, r - dv), (s * 1.2, r), (math.pi / 4 - s * 1.2, r)):
            o.append((q * math.sin(a + t), q * math.cos(a + t)))
    return y, o


def cap_ring(y, r, back, hw, n=20, m=5):
    """Round in front, drawn out to the lever behind."""
    a = [math.radians(100) - math.radians(200) * k / n for k in range(n + 1)]
    front = [(r * math.sin(t), r * math.cos(t)) for t in a]                                # from +x round the front (+z) to -x
    x0, z0 = front[-1]
    side = [(x0 + (-hw - x0) * t * t * (3 - 2 * t), z0 + (-back + 1.2 - z0) * t) for t in (k / m for k in range(1, m + 1))]
    end = [(-hw * .55, -back), (0.0, -back - .3), (hw * .55, -back)]
    return y, front + side + end + [(-x, z) for x, z in side[::-1]]


def lever(k=4, m=2, thick=1.5):
    """The strip as one loft upwards, curved across."""
    q = CA.smooth(F1_LEVER, k)
    R = []
    for i, (y, z, hw) in enumerate(q):
        a, b = q[max(i - 1, 0)], q[min(i + 1, len(q) - 1)]
        t = thick * math.hypot(1.0, (b[1] - a[1]) / (b[0] - a[0])) / 2
        u = [j / m for j in range(-m, m + 1)]
        R.append((y, [(hw * v, z - t + 1.1 * v * v) for v in u] + [(hw * v, z + t + 1.1 * v * v) for v in u[::-1]]))
    return vertical(R)


def pin_and_ring(part, k=1):
    """Where the clips' left index finger takes the ring (as on our other grenades)."""
    P_, S_ = PIN_Z, 10 if k else 6
    if k:
        part("pin", tube([(12.6, 41.6, P_), (6.0, 41.2, P_), (-14.5, 41.2, P_), (-17.8, 42.6, P_), (-20.4, 41.8, P_), (-21.2, 40.2, P_), (-20.4, 38.6, P_), (-17.8, 37.8, P_), (-14.5, 39.2, P_), (6.0, 39.2, P_), (12.6, 38.8, P_)], .9, S_))
    # the French ring is wire wound twice round
    t, n = math.radians(14.0), 56 if k else 15
    turns = 700.0 if k else 350.0
    part("ring", tube([(-19.2 + 13.6 * math.cos(a) * math.sin(t) + (3.5 * (i / n - .5) if k else 0), 39.2 + 13.6 * math.sin(a), -15.6 + 13.6 * math.cos(a) * math.cos(t)) for i in range(n + 1) for a in (math.radians(turns) * i / n,)], .8 if k else 1.4, 8 if k else 5))


def f1_fpv(P):
    P.part("body", vertical([f1_ring(*q) for q in F1_RINGS]), slab(across, [(-7.0, -54.0), (7.0, -54.0), (7.0, -50.9), (-7.0, -50.9)], -1.3, 1.3, 0))
    # igniter: leather washer, lead head with its rim, the lug that carries the lever's pin and the one with the hinge
    P.part("seal", turn_y([(32.4, 10.4), (32.9, 11.0), (34.6, 11.2), (35.4, 10.6)], 36))
    P.part("fuze", turn_y([(35.2, 9.8), (36.0, 11.2), (36.8, 12.0), (38.2, 12.1), (38.8, 11.8), (45.6, 11.8), (46.2, 12.2), (47.4, 12.2), (48.0, 11.6)], 44))
    hole = across([(-16.0, circ(PIN_Z, PIN_Y, 2.0, 16)), (16.0, circ(PIN_Z, PIN_Y, 2.0, 16))])
    P.part("fuze", slab(across, round_poly([(-8.0, 36.4), (-8.0, 46.0), (-17.6, 46.0), (-18.2, 38.0), (-14.6, 36.2)], [0, 0, 1.5, 2.5, 2.0], 3), -6.6, 6.6, .5), hole)
    P.part("fuze", slab(across, round_poly([(9.5, 38.8), (16.6, 39.0), (17.8, 41.6), (16.4, 44.4), (9.5, 45.2)], [0, 2, 2, 2, 0], 3), -4.6, 4.6, .5))
    P.part("rod", turn_x([(-8.6, 1.4), (-8.2, 1.9), (8.2, 1.9), (8.6, 1.4)], 14, 15.0, 41.8))
    # the lever: cap, hollow below, two hooks round the hinge's rod, an ear on each side of the pin, the strip down the body
    inner = vertical([cap_ring(y, r - 1.4, b - 1.4, h - 1.4) for y, r, b, h in ((40.0, 13.9, 18.8, 8.7), (50.6, 13.9, 18.0, 8.7), (53.0, 12.6, 15.6, 7.8))])
    P.part("spoon", vertical([cap_ring(*q) for q in F1_CAP]), inner)
    for s in (-1, 1):
        P.part("spoon", slab(across, round_poly([(9.8, 47.8), (9.8, 45.6), (12.2, 41.4), (13.4, 38.2), (16.4, 38.0), (17.0, 40.2), (14.0, 47.8)], [0, 1, 1, 1, 1.2, 1.2, 0], 2), *sorted((s * 5.2, s * 6.6)), .3))
        P.part("spoon", slab(across, round_poly([(-6.8, 48.0), (-7.4, 43.4), (-10.6, 36.4), (-17.0, 35.4), (-22.4, 38.4), (-20.6, 43.0), (-18.0, 48.0)], [0, 1.5, 2, 2, 1, 1, 0], 3), *sorted((s * 7.3, s * 8.7)), .3), hole)
    P.part("spoon", lever())
    pin_and_ring(P.part)


def f1_world(P, k):
    if k == 0:
        P.part("body", vertical([f1_ring(*q, fine=False) for q in F1_RINGS if q[0] not in (-51.4, -47.4, 22.0, 30.0)]))
    else:
        ys = ([0, 3, 5, 8, 11, 14, 16, 19], [0, 4, 8, 11, 14, 19], [0, 5, 11, 19])[k - 1]
        P.part("body", vertical([(F1_RINGS[i][0], circ(0, 0, F1_RINGS[i][1] - .4 * F1_RINGS[i][2], (14, 10, 7)[k - 1])) for i in ys]))
    n = (18, 12, 8, 5)[k]
    P.part("fuze", turn_y([(32.4, 10.8), (36.4, 12.0), (47.6, 12.0)] if k < 2 else [(32.4, 11.0), (48.0, 12.0)], n))
    P.part("spoon", vertical([cap_ring(*F1_CAP[i], n=(8, 5, 3, 3)[k], m=1) for i in ((0, 2, 3, 4, 5), (0, 3, 5), (0, 4), (0, 4))[k]]))
    if k < 3:
        q = F1_LEVER[(0, 1, 1)[k]::(2, 3, 4)[k]] + F1_LEVER[-2:-1]
        P.part("spoon", vertical([(y, [(-h, z - 1.0), (h, z - 1.0), (h, z + .8), (-h, z + .8)]) for y, z, h in dict.fromkeys(q)]))
    if k == 0:
        for s in (-1, 1):
            P.part("spoon", slab(across, [(-7.0, 48.0), (-10.6, 36.4), (-17.0, 35.4), (-22.4, 38.4), (-18.0, 48.0)], *sorted((s * 7.3, s * 8.7)), 0))
        P.part("fuze", slab(across, [(9.5, 38.8), (17.4, 40.0), (16.4, 45.0), (9.5, 46.4)], -5.6, 5.6, 0))
    if k < 2:
        pin_and_ring(P.part, 0)


# --------------------------------------------------------------------------- RGD-33

BOT = -40.0                                                              # the handle's bottom: the hand (y = -36 to 60) lies between it and the flange
Y = lambda px: BOT + (995.0 - px) * .2015                                # rows of the Smolensk photo at 422 pixels' width
R_H, R_HEAD, TOP = 16.3, 25.0, Y(47)                                     # handle, head, its top
SLIDE_Y = Y(499)
J_LO, J_HI, J_R0, J_R1 = 91.4, TOP - .6, 26.7, 28.2                      # the jacket: from, to, radius in its grooves and on its lozenges
J_N, J_M = 24, 9                                                         # lozenges round it, half ones up it


def bead(px, h=.75, w=1.5):
    """A rolled ridge round the handle."""
    y = Y(px)
    return [(y - w, R_H), (y - w * .6, R_H + h * .7), (y, R_H + h), (y + w * .6, R_H + h * .7), (y + w, R_H)]


def handle_profile():
    return ([(BOT, 14.6), (BOT + .5, 16.2), (BOT + 1.2, 16.8), (Y(966), 16.8), (Y(961), 16.3), (Y(956), 15.6), (Y(951), 15.6), (Y(946), R_H)] + bead(725) + bead(660) + bead(582) + bead(474, .5, 1.2)
            + [(Y(424), R_H), (Y(421), R_H - .8)])


def rgd_fpv(P):
    prof = handle_profile()
    P.part("handle", turn_y(sorted(prof), 60), turn_y([(BOT - 2, 13.4), (BOT + 1.4, 13.4)], 40),
           slab(along, round_poly([(-2.6, Y(462)), (2.6, Y(462)), (2.6, Y(416)), (-2.6, Y(416))], [1.2, 1.2, 0, 0], 3), -20.0, -14.6, 0))                                  # the slot of the catch
    P.part("seam", vertical([(Y(940), [(-R_H - .5, -5.4), (-R_H + 1.4, -5.6), (-R_H + 1.4, -3.4), (-R_H - .1, -3.4)]), (Y(432), [(-R_H - .5, -5.4), (-R_H + 1.4, -5.6), (-R_H + 1.4, -3.4), (-R_H - .1, -3.4)])]))
    for a in (-34, 12, 58, 104, 150, 196, 242, 288):                                         # rivets' dimples near the bottom
        P.part("handle", turn_y([(-.6, 1.9), (.25, 1.5), (.55, .7)], 12) + " | rot(0,90,0) | move(%.3f,0,%.3f) | rot(0,0,%.1f)" % (16.6, Y(973), a))
    P.part("catch", slab(along, round_poly([(-1.7, Y(458)), (1.7, Y(458)), (1.7, Y(418)), (-1.7, Y(418))], [.8, .8, 0, 0], 3), -17.6, -15.4, .3))
    # the safety slide: a strip round the front, its thumb piece with the ridge
    arc = lambda r0, r1, a0, a1, n: [(r1 * math.sin(t), -r1 * math.cos(t)) for t in np.linspace(a0, a1, n)] + [(r0 * math.sin(t), -r0 * math.cos(t)) for t in np.linspace(a1, a0, n)]
    P.part("band", vertical([(SLIDE_Y - 4.1, arc(16.0, 16.9, -1.05, 1.12, 22)), (SLIDE_Y + 4.1, arc(16.0, 16.9, -1.05, 1.12, 22))]))
    P.part("slide", along([(-18.5, circ(-1.6, SLIDE_Y, 4.5, 28)), (-18.1, circ(-1.6, SLIDE_Y, 4.9, 28)), (-16.0, circ(-1.6, SLIDE_Y, 4.9, 28))]))
    P.part("slide", slab(along, round_poly([(-2.4, SLIDE_Y - 4.0), (-.8, SLIDE_Y - 4.0), (-.8, SLIDE_Y + 4.0), (-2.4, SLIDE_Y + 4.0)], .7, 3), -20.4, -18.2, .3))
    # collar and flange, the rubber band, the head with its rolled lid, the fuse's cover and its catch
    P.part("flange", turn_y([(Y(424), 15.2), (Y(423), 17.0), (Y(416), 17.6), (Y(400), 24.0), (Y(396), 26.6), (Y(392), 27.5), (Y(384), 27.7), (Y(377), 27.2), (Y(374), 25.8)], 64))
    P.part("ring_band", turn_y([(Y(374), 25.2), (Y(373), 26.0), (Y(354), 26.0), (Y(352), 25.2)], 64))
    P.part("head", turn_y([(Y(353), 24.4), (Y(352), R_HEAD), (Y(66), R_HEAD), (Y(64), R_HEAD + .55), (Y(58), R_HEAD + .6), (Y(50), R_HEAD + .1), (TOP, R_HEAD - 1.2)], 64), turn_y([(TOP - 1.3, R_HEAD - 2.6), (TOP + 2, R_HEAD - 2.2)], 48))
    c = " | rot(0,0,38)"
    P.part("cover", turn_y([(TOP - 1.6, 9.4), (TOP + .7, 9.4), (TOP + 1.2, 8.6), (TOP + 1.3, 7.0)], 32))
    P.part("cover", slab(vertical, round_poly([(-20.0, -3.4), (18.0, -3.4), (18.0, 3.4), (-20.0, 3.4)], 3.2, 5), TOP - 1.6, TOP - .2, .25) + c)
    P.part("cover", turn_y([(TOP - 1.0, 1.8), (TOP + .6, 1.7), (TOP + .9, 1.0)], 12, *(-15.6 * math.cos(math.radians(38)) * k for k in (1.0, 0.0))))
    if JACKET:                                                                               # the plate with its slot and the sliding tongue, near the top
        lat = lambda a0, a1, y0, y1, r0, r1, n: vertical([(y0, arc(r0, r1, a0, a1, n)), (y1, arc(r0, r1, a0, a1, n))])
        P.part("latch", lat(-.02, .80, TOP - 12.6, TOP - 1.4, 27.0, 29.6, 12), slab(along, [(8.4, TOP - 9.6), (10.6, TOP - 9.6), (10.6, TOP - 4.0), (8.4, TOP - 4.0)], -34.0, -22.0, 0))
        P.part("latch", lat(.78, .98, TOP - 10.6, TOP - 3.4, 27.0, 28.9, 5))
        P.part("latch", slab(across, round_poly([(-28.6, TOP - 2.0), (-28.6, TOP + 1.6), (-20.0, TOP + 2.0), (-20.0, TOP + .8), (-27.0, TOP + .4), (-27.0, TOP - 2.0)], .5, 2), 6.6, 12.4, .2))


def rgd_world(P, k):
    n = (24, 16, 10, 7)[k]
    P.part("handle", turn_y([(BOT, 15.6), (BOT + 1.0, 16.8), (Y(966), 16.8), (Y(952), 15.7), (Y(944), R_H)] + (bead(725)[::2] + bead(660)[::2] + bead(582)[::2] if k == 0 else []) + [(Y(422), R_H)] if k < 2 else [(BOT, 16.6), (Y(422), R_H)], n))
    P.part("flange", turn_y([(Y(424), 17.0), (Y(414), 18.0), (Y(398), 25.4), (Y(392), 27.5), (Y(377), 27.3), (Y(373), 25.8)] if k < 2 else [(Y(420), 17.0), (Y(394), 27.4), (Y(375), 27.2)], n))
    r = R_HEAD if not JACKET else J_R1 - .4
    y0 = Y(374) if r == R_HEAD else J_LO
    P.part("head", turn_y([(y0, r + (.6 if r == R_HEAD else 0)), (Y(353), r + .6), (Y(351), r), (Y(66), r), (Y(60), r + .5), (TOP, r - .8)] if k < 2 and r == R_HEAD else [(y0, r), (TOP, r)], n))
    if r != R_HEAD:
        P.part("ring_band", turn_y([(Y(375), 25.8), (J_LO + 1, 25.8)], n))
    if k < 2:
        P.part("cover", turn_y([(TOP - 1.0, 9.4), (TOP + 1.2, 8.6)], (12, 8)[k]))
        P.part("slide", along([(-18.5, circ(-1.6, SLIDE_Y, 4.8, (12, 6)[k])), (-15.0, circ(-1.6, SLIDE_Y, 4.8, (12, 6)[k]))]))
    if k == 0:
        P.part("slide", slab(along, [(-2.4, SLIDE_Y - 4.0), (-.8, SLIDE_Y - 4.0), (-.8, SLIDE_Y + 4.0), (-2.4, SLIDE_Y + 4.0)], -20.4, -17.0, 0))
        if JACKET:
            q = [(29.6 * math.sin(t), -29.6 * math.cos(t)) for t in (0, .25, .5, .8)] + [(26.4 * math.sin(t), -26.4 * math.cos(t)) for t in (.8, .5, .25, 0)]
            P.part("latch", vertical([(TOP - 12.6, q), (TOP - 1.4, q)]))


def jacket(n, m, flat=.80):
    """The fragmentation jacket: raised lozenges, `flat` of each one is its top (0: a pyramid). Our own mesh: metres, faces outwards."""
    da, h = 2 * math.pi / n, (J_HI - J_LO) / m
    V, F, I = [], [], {}

    def pt(r, a, y):
        k = (round(r, 3), round((a / da * 100) % (n * 100), 1) % (n * 100), round(y, 3))
        if k not in I:
            I[k] = len(V)
            V.append((r * math.sin(a), y, r * math.cos(a)))
        return I[k]

    def face(q, out):
        a, b, c = (np.array(V[i]) for i in q[:3])
        nrm = np.cross(b - a, c - a)
        q = q if nrm @ out > 0 else q[::-1]
        F.extend([q[0], q[i], q[i + 1]] for i in range(1, len(q) - 1))

    for j in range(m + 1):
        for k in range(n):
            a = (k + ((j + 1) % 2) / 2) * da
            c = [(a - da / 2, j), (a, j - 1), (a + da / 2, j), (a, j + 1)]                   # its corners: left, below, right, above
            c = [q for q in c if 0 <= q[1] <= m]
            mid = (a, j if 0 < j < m else (j + (.33 if j == 0 else -.33)))
            low = [pt(J_R0, t, J_LO + u * h) for t, u in c]
            out = np.array([math.sin(a), 0, math.cos(a)])
            if flat:
                top = [pt(J_R1, mid[0] + (t - mid[0]) * flat, J_LO + (mid[1] + (u - mid[1]) * flat) * h) for t, u in c]
                face(top, out)
                for i in range(len(c)):
                    i2 = (i + 1) % len(c)
                    face([low[i], low[i2], top[i2], top[i]], out)
            else:
                t = pt(J_R1, mid[0], J_LO + mid[1] * h)
                for i in range(len(c)):
                    face([low[i], low[(i + 1) % len(c)], t], out)
    for j, up in ((0, -1), (m, 1)):                                                          # the rims, down to the head
        for k in range(n):
            a = [(k + (j % 2) / 2 + e) * da for e in (0, 1)]
            y = J_LO + j * h
            face([pt(J_R0, a[0], y), pt(J_R0, a[1], y), pt(24.8, a[1], y), pt(24.8, a[0], y)], np.array([0, up, 0]))
    return np.array(V) / 1000.0, np.array(F)


# --------------------------------------------------------------------------- hooks of the pipeline

def script():
    P = CA.Script()
    (rgd_fpv if RGD else f1_fpv)(P)
    return P.text()


def script_world(k):
    P = CA.Script()
    (rgd_world if RGD else f1_world)(P, k)
    return P.text()


def meshes(level):
    import sculta as SC
    q = SC.load(str(_HERE / "work" / (TAG + ("" if level < 0 else "_lod%d" % level) + ".glb")))
    if JACKET and level < 0:                                                                # carried, the lozenges are only painted
        q.append(("jacket", *jacket(J_N, J_M)))
    return q


def build(level):
    return [Part(n, v, f) for n, v, f in meshes(level)]


def lozenge(p):
    """0 in the jacket's grooves, 1 in the middle of a lozenge, for every point (m)."""
    a = np.arctan2(p[:, 0], p[:, 2]) / (2 * math.pi / J_N)
    u = (p[:, 1] * 1000 - J_LO) / ((J_HI - J_LO) / J_M) / 2
    f = [np.abs((q + .0) - np.round(q + .0)) for q in (a + u, a - u)]
    return np.minimum(*f) * 2


def paint(p, n, ids, names, AO, edge, noise):
    import surf as SF
    import surface_maps
    noise = SF.par(noise)
    show = surface_maps.Shown(globals().get("SHOWN"))                                                            # for the normal and the specular map (tools/hand_maps.py)
    is_ = lambda *q: np.isin(ids, [names.index(s) for s in q if s in names])
    ss = SF.ss
    c = np.zeros(p.shape)
    parts = [type("P", (), {"v": v, "f": f})() for _, v, f in meshes(-1)]
    d = SF.edges(str(_HERE), parts, p, deg=22, reach=0.0014)
    every = np.ones(len(p), dtype=bool)

    def enamel(m, col, bare, amount=.5, seed=3, dirt=(40, 36, 28)):
        """Lacquer over the metal of the parts m: uneven, dirty where no light comes, chipped at the edges and in some places."""
        q, ao, e = p[m], AO[m], d[m]
        k = np.array(col, float) * (.84 + .30 * noise(q, 120, seed))[:, None] * (.92 + .16 * noise(q, 900, seed + 1))[:, None] * (.40 + .60 * ao)[:, None]
        g = np.clip((.62 - ao) / .4, 0, 1)[:, None] * .5
        k = k * (1 - g) + np.array(dirt, float) * g
        a = .55 * noise(q, 260, seed + 2) + .45 * noise(q, 900, seed + 3)
        b = .30 * noise(q, 90, seed + 4) + .30 * noise(q, 420, seed + 5) + .40 * noise(q, 1100, seed + 7)
        chip = np.maximum(ss(.50, .58, a + amount * .12) * (1 - ss(.0006, .0013, e)), ss(.69 - .08 * amount, .72 - .08 * amount, b)) * ss(.35, .6, ao)
        lip = np.clip(ss(.44, .52, a + amount * .12) * (1 - ss(.0008, .0017, e)), 0, 1) * (1 - chip) * .28                   # the lacquer's own pale edge round a chip
        k = k * (1 + lip)[:, None]
        k = k * (1 - chip)[:, None] + np.array(bare, float) * (.55 + .45 * ao)[:, None] * (.8 + .4 * noise(q, 1500, seed + 6))[:, None] * chip[:, None]
        c[m] = np.clip(k, 0, 255)
        show.lacquer(m, AO, chip, g[:, 0], light=.13, rough=.50, worn=0)

    if not RGD:
        c[is_("body")] = (46, 45, 43); c[is_("fuze")] = (124, 123, 120); c[is_("spoon")] = (84, 93, 101); c[is_("pin", "ring")] = (112, 98, 70); c[is_("seal")] = (38, 29, 22); c[is_("rod")] = (120, 120, 118)
        body = is_("body")
        c0 = c; c = SF.metal(c0, p, n, AO, CA.cast_wear(d, AO, body, p, noise, .55), noise, every, sheen=1.12, keep=show.kept); show.steel(every, c0, .46, AO)
        q, ao, e = p[body], AO[body], d[body]
        grit = noise(q, 640, 5); k = c[body] * (.78 + .44 * grit)[:, None]                                  # rough cast iron under worn black paint
        rust = np.clip((.62 * noise(q, 90, 6) + .38 * noise(q, 480, 7) - .50) * 3.2, 0, .55) * (1.15 - .6 * ao)
        k = k * (1 - rust)[:, None] + np.array([78., 50., 32.]) * (.45 + .55 * ao)[:, None] * rust[:, None]
        k = k * (1 - (g := np.clip((.60 - ao) / .38, 0, 1) * .55))[:, None] + np.array([58., 50., 38.]) * g[:, None]       # old dirt in the grooves, as in the photo
        c[body] = np.clip(k, 0, 255)
        show.dull(body, (1 - rust) * (1 - g)); show.deeper(body, .09 * (1 - grit) + .05 * rust)
        lead = is_("fuze")
        c[lead] *= (.80 + .34 * noise(p[lead], 210, 8))[:, None]
        show.dull(lead, .7)
        sp = is_("spoon")
        if sp.any(): enamel(sp, (82, 92, 101), (128, 126, 120), -.55, 21, (44, 40, 34))
        return np.clip(c, 0, 255)

    c[is_("flange", "catch")] = (74, 76, 76); c[is_("band", "slide")] = (104, 104, 100); c[is_("cover")] = (92, 92, 86); c[is_("latch")] = (136, 130, 112); c[is_("ring_band")] = (26, 28, 40)
    c[is_("head", "handle", "seam", "jacket")] = (92, 94, 52)
    c0 = c; c = SF.metal(c0, p, n, AO, d, noise, every, sheen=1.12, keep=show.kept); show.steel(every, c0, .42, AO)
    olive, steel = (116, 106, 58), (70, 65, 62)
    head = is_("head"); hand = is_("handle", "seam"); jac = is_("jacket")
    if jac.any():
        enamel(jac, (118, 108, 58), (92, 86, 72), .1, 41)
    if head.any():
        if "jacket" not in names and JACKET:                                                    # the coarser carried ones: a plain drum with the lozenges painted
            on = head & (np.abs(n[:, 1]) < .5)
            enamel(head, (118, 108, 58), (92, 86, 72), .1, 41)
            c[on] *= (.40 + .66 * ss(.05, .30, lozenge(p[on])))[:, None]
        else:
            enamel(head, olive, steel, .45, 31)
    if hand.any():
        enamel(hand, (112, 104, 54), steel, .45, 51)
        q = p[hand]; a = np.arctan2(q[:, 0], -q[:, 2])                                          # rubbed bare in the palm, one long patch as in the photo
        w = np.exp(-((a - .05) / .16) ** 2 - ((q[:, 1] * 1000 - Y(850)) / 11.5) ** 2) + .55 * (noise(q, 260, 57) - .5)
        w = ss(.50, .62, w) * .85
        c[hand] = c[hand] * (1 - w)[:, None] + np.array(steel, float) * (.55 + .45 * AO[hand])[:, None] * w[:, None]
        show.rubbed(hand, .8 * w, AO, .36)
    fl = is_("flange")
    if fl.any():
        q = p[fl]
        w = ss(.52, .66, .5 * noise(q, 160, 61) + .5 * noise(q, 640, 62))[:, None] * .5
        c[fl] = c[fl] * (1 - w) + np.array([88., 78., 60.]) * (.5 + .5 * AO[fl])[:, None] * w
        show.dull(fl, 1 - w[:, 0])
    # the red mark beside the slide: it shows when the grenade is cocked
    red = is_("band") & (np.hypot(p[:, 0] - .0082, p[:, 1] - SLIDE_Y / 1000) < .0014) & (p[:, 2] < 0)
    c[red] = np.array([150., 34., 26.])
    return np.clip(c, 0, 255)
