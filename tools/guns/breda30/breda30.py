"""breda30.py : Breda Mod. 30, the Italian light machine gun (new item 438, set #FPVBreda30), made from museum photos and a wartime manual, at real size (1,230 mm).
A(X, Y) = a pixel of the right side view of the Australian War Memorial's gun (C238971, 640 px wide, 2.205 mm a pixel, the gun leaning by 2.55 degrees); the details are from close-ups of the magazine, cover and butt.
Millimetres, x right, y up, z to the muzzle, bore at y = AX, trigger where the game's guns have it. Legs down, the wrapped carrying handle folded to the left, out of the line of sight and of the magazine's way.
The magazine is a box on the right that stays on the gun: `magbox` turns about the pin HINGE until it points forward, `rounds` are its twenty cartridges, `magazine` is the charger they come in. All three are drawn with the magazine shut."""
import math
import os
import sys
from pathlib import Path

import numpy as np

_HERE = Path(__file__).resolve().parent
_ROOT = _HERE.parents[1]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

import outline as O
from cast import Script, across, along, at, circ, round_poly, tube, turn_x, turn_y, turn_z, vertical
from outline import body, pts, soft
from solids import box, capsule, curve, oval, side, strap

WEIGHTED = True
UVANGLE = 66
UVMARGIN = 0.0012
UVPACK = "FRACTION"
WORLD_LODS = 4
TAG = "b30"
ROOT = "w_breda30"
FLAT = ("inner",)
FLATCOL = (12, 12, 13)
TEXEL = {"inner": .001, "rsight": 1.7, "fsight": 1.2, "cover": 1.25, "tube": 1.0, "cap": 1.2, "feed": 1.0, "body": .9, "mag": 1.05, "magin": .4, "latch": 1.0, "round": .75, "charger": .8, "handle": .9, "slide": .8, "frame": .85, "guard": .8, "trigger": .8,
         "front": .75, "jacket": .6, "jin": .3, "ring": .6, "barrel": .4, "fins": .35, "hider": .5, "bipod": .45, "leg": .3, "foot": .3, "wrap": .6, "wood_butt": .5, "wood_grip": .8, "neck": .7, "bplate": .4, "pin": .7, "mpin": .8, "knob": 1.2}
GAIN = (1.05, 1.38)
CREASE = {"wood_butt": 32, "wood_grip": 34, "fins": 150, "wrap": 70, "mag": 40, "charger": 40, "round": 75}

AX, U = 57.0, 2.205
_t = math.radians(2.55); _c, _s = math.cos(_t), math.sin(_t)


def A(q):
    X, Y_ = q[0] - 218.0, q[1] - 74.9
    return 50.0 + U * (X * _c - Y_ * _s), AX - U * (X * _s + Y_ * _c)


def Z(X):
    """Along the bore at that column."""
    return 50.0 + U * (X - 218.0) / _c


O.setup(A, Z, lambda y: A((218, y))[1])
MUZ = Z(597.5)
SL = AX + 51.8                                                            # line of sight
RS, FS = Z(206.5), Z(487.5)                                               # notch, blade
WT, WR, WC = 21.0, 23.4, 24.4                                             # half widths: tube, receiver, cover
FOLD = 96.0                                                               # the carrying handle: degrees to the left
# magazine: inside z M0..M1, middle height MY, mouth at x MX, outer end at MX + ML
M0, M1, MY, MX, ML, MH = 271.0, 351.5, AX + 1.0, 32.0, 137.0, 14.2
HINGE = (34.0, MY, 361.5)
PITCH, ROW, FIRST = 11.5, 5.0, 41.0                                       # cartridges: distance, half the distance of the two rows, x of the first
TRAVEL = 82.0                                                             # way of the cocking handle


def _to_fpv(p, n):
    return np.array(p, float), np.array(n, float)


FRAMES = {"fpv": (_to_fpv, {"fpv_weapon": None, "gunlock": ["handle", "slide"], "cock": ["trigger"], "magbox": ["mag", "magin", "latch", "mpin"], "rounds": ["round"], "magazine": ["charger"]}),
          "world": (_to_fpv, {ROOT: None, "mag2": ["w_charger"]})}


def folded(s):
    """A solid drawn upright round the bore, turned with the carrying handle."""
    return s + at(0, -AX, 0) + " | rot(%.3f,0,0)" % -FOLD + at(0, AX, 0)


def screw(P, z, y, r, w, s, ang=35, name="pin"):
    """Screw head with a slot on side s, its rim at |x| = w."""
    P.part(name, turn_x(sorted([(s * (w - 1.5), r), (s * (w + .7), r), (s * (w + 1.2), r - .5)]), 10, z, y), "box(%.2f,2.0,%.2f) | rot(0,%d,0)" % (2.6 * r, max(.8, r * .24), ang) + at(s * (w + 1.3), y, z))


def pinhead(P, z, y, r, w, s, name="pin"):
    P.part(name, turn_x(sorted([(s * (w - 1.5), r), (s * (w + .6), r), (s * (w + 1.0), r - .4)]), 8, z, y))


# --------------------------------------------------------------------------- receiver

def tube_(P):
    """The round receiver with its rear cap, the ramp under the rear sight and the flat rails of the cocking handle."""
    P.part("tube", turn_z([(Z(201), WT - .6), (Z(201.6), WT), (Z(292), WT)], 44, 0, AX))
    P.part("cap", turn_z([(Z(186.6), 21.4), (Z(187.2), 23.4), (Z(188.4), 24.4), (Z(200.8), 24.4), (Z(201.6), 23.8)], 40, 0, AX), turn_z([(Z(185), 17.0), (Z(187.4), 17.0)], 30, 0, AX))
    P.part("cap", turn_z([(Z(186), 16.8), (Z(187.0), 16.8)], 30, 0, AX))
    # flat front half: the receiver is milled square from the feed back to the middle of the tube
    P.part("body", body([(Z(264), AX + 2), (Z(264), AX + 20.6), (Z(268), AX + 21.8), (Z(292), AX + 21.8), (Z(292), AX + 2)], -15.0, 15.0, 1.0, 2))
    P.part("body", body(round_poly([(Z(240), AX - 20.4), (Z(240), AX - 9), (Z(292), AX - 9), (Z(292), AX - 22.6), (Z(262), AX - 22.6)], [2, 1, 0, 0, 3], 3), -17.4, 17.4, 1.2, 2))
    # rails left and right; on the right the slide of the cocking handle runs between them
    for s in (-1, 1):
        P.part("body", body([(Z(228), AX - 3.4), (Z(292), AX - 3.4), (Z(292), AX + .2), (Z(228), AX + .2)], *side(s, 17, WT + 2.6), .7))
        P.part("body", body([(Z(228), AX - 17.4), (Z(292), AX - 17.4), (Z(292), AX - 13.6), (Z(228), AX - 13.6)], *side(s, 14, WT + 2.6), .7))
    P.part("body", body(round_poly([(Z(222), AX - 17.4), (Z(229), AX - 17.4), (Z(229), AX + .2), (Z(222), AX + .2)], [3, 0, 0, 3], 3), 14, WT + 2.6, .7)); P.part("body", box(Z(226), Z(291), -WT - 1.4, WT + 1.4, AX - 14, AX - 3))
    # block of the safety behind the cap
    P.part("cap", body(pts([(175, 69.6, 1), (186, 68.6), (186, 81.6), (175, 82.4, 1)]), -13.6, 13.6, 1.0, 2)); P.part("cap", body(pts([(176.6, 72.6, 1), (185, 72), (185, 78.6), (176.6, 79.2, 1)]), -15.0, 15.0, .8, 2))
    for s in (-1, 1): pinhead(P, *A((181, 75.6)), 4.4, 15.0, s)


def receiver(P):
    """The square part with the feed: body, block of the feed with its opening on the right, ledges, the lever's housing below."""
    z0, z1 = Z(288.6), Z(378)
    mouth = box(M0 + .6, M1 - .6, 7.0, 60, MY - 12.6, MY + 12.6)
    P.part("body", body(round_poly([(z0, AX - 23.6), (z1, AX - 25), (z1, AX + 26), (z0, AX + 26)], 0), -WR, WR, 3.0, 3), mouth)
    P.part("inner", box(M0 + .2, M1 - .2, 5.0, 7.6, MY - 13, MY + 13))
    # bolt seen through the feed's opening, and the follower's guide
    P.part("pin", turn_z([(M0 + .4, 7.4), (M1 - .4, 7.4)], 20, 7.0, AX - 1))
    # block of the feed: a frame round the mouth, thicker at the rear, with the hinge's two ears in front
    P.part("feed", body(round_poly([(M0 - 14, MY - 16.2), (M1 + 4, MY - 16.2), (M1 + 4, MY + 16.4), (M0 - 14, MY + 16.4)], [1.5, 1, 1, 1.5], 3), WR - 2, MX - .6, .8, 2), mouth)
    P.part("feed", body(round_poly([(M0 - 19, MY - 13.6), (M0 - 6, MY - 13.6), (M0 - 6, MY + 13), (M0 - 19, MY + 13)], [2, 0, 0, 2], 3), WR - 2, MX - 4.6, .8, 2))
    for y0, y1 in ((MY + 10.6, MY + 16.4), (MY - 16.2, MY - 10.4)):
        P.part("feed", vertical([(y0, q := round_poly([(WR - 2, M1 + 2), (WR - 2, HINGE[2] + 9), (HINGE[0] + 2, HINGE[2] + 7.6), (HINGE[0] + 8, HINGE[2] + 1), (HINGE[0] + 6, HINGE[2] - 7), (MX - 2, M1 + 2)], [0, 3, 5, 5, 4, 0], 4)), (y1, q)]))
    P.part("pin", turn_y([(MY - 18.4, 3.6), (MY - 17.8, 4.6), (MY - 10.6, 4.6), (MY - 10.4, 3.4), (MY + 10.4, 3.4), (MY + 10.6, 5.6), (MY + 19, 5.6), (MY + 19.6, 5.0)], 20, HINGE[0], HINGE[2]), turn_y([(MY + 17.4, 3.4), (MY + 21, 3.4)], 14, HINGE[0], HINGE[2]))
    P.part("pin", turn_y([(MY - 10.2 + i * 1.275, 5.9 if i % 2 else 4.5) for i in range(17)], 10, HINGE[0], HINGE[2]))      # the hinge's spring
    # ledge with the round cut-outs above the feed, ledge with an oval press mark, rail below
    cuts = [turn_x([(WR + .4, 3.0), (WR + 9, 3.0)], 12, M0 - 2 + 14.6 * i, AX + 18.6) for i in range(6)]
    P.part("feed", body(round_poly([(M0 - 14, AX + 17.8), (M1 + 6, AX + 17.8), (M1 + 6, AX + 24.8), (M0 - 14, AX + 24.8)], [0, 0, 3, 2], 3), WR - 2, WR + 4.6, .8, 2), *cuts)
    P.part("feed", turn_x([(WR, 5.4), (WR + 5.6, 5.4), (WR + 6.2, 4.8)], 24, M0 + 62, AX + 21), turn_x([(WR + 5.0, 3.0), (WR + 8, 3.0)], 16, M0 + 62, AX + 21))
    P.part("feed", body(capsule(M0 - 44, M0 - 17, AX + 16.4, 10, 7), WR - 2, WR + 4.4, 1.4, 3)); P.part("feed", body(capsule(M0 - 45, M0 - 16, AX + 5, 7, 7), WR - 2, WR + 2.6, .8, 2))
    for s in (-1, 1):
        P.part("body", body([(z0 + 2, AX - 23), (z1 - 2, AX - 23), (z1 - 2, AX - 18.4), (z0 + 2, AX - 18.4)], *side(s, WR - 3, WR + 1.6), .7))
    # left side: long rib, two screws, plate over the ejection opening
    P.part("feed", body(round_poly([(z0 + 8, AX + 8), (z1 - 10, AX + 8), (z1 - 10, AX + 13.6), (z0 + 8, AX + 13.6)], 2.4, 4), -WR - 2.4, -WR + 2, .8, 2)); P.part("feed", body(round_poly([(z0 + 30, AX - 15), (z0 + 128, AX - 15), (z0 + 128, AX + 2), (z0 + 30, AX + 2)], 5, 5), -WR - 1.8, -WR + 2, .8, 2))
    for z, y in ((z0 + 38, AX - 6.5), (z0 + 120, AX - 6.5), (z1 - 8, AX - 6), (z0 + 12, AX - 6)): screw(P, z, y, 3.4, WR + 1.8 if z0 + 30 < z < z0 + 130 else WR, -1, 20)
    screw(P, z0 + 11, AX - 16.5 + 6, 3.4, WR, 1, 60); screw(P, z1 - 9, AX - 4, 4.0, WR, 1, 15)
    # housing of the lever that holds the barrel's nut, below; its front end ribbed
    P.part("frame", body(pts([(311, 81.4), (361, 79.4), (361, 84.6, 1), (311, 87, 1)]), -9.4, 9.4, 1.4, 3))
    for i in range(7): P.part("frame", box(Z(313) + 3 * i, Z(313) + 3 * i + 1.5, -8.6, 8.6, *(lambda y: (y - .8, y + 1))(AX - 24 - 2.205 * 5.4 + .02 * 3 * i)))


def cover(P):
    """Box cover with the oil reservoir: its knurled filler cap on the right, the pin of the catch at the rear left, the hinge's screw at the front left."""
    z0, z1, y0, y1 = Z(289.4), Z(378.6), AX + 24.6, AX + 45.4
    P.part("cover", along([(z, [(x * k, y0 if y == y0 else y - (1.2 if k < 1 else 0)) for x, y in O.both([(0, y0), (WC, y0), (WC, y1 - 6.4), (WC - .9, y1 - 3), (WC - 3.2, y1 - .8), (WC - 6.4, y1), (0, y1)][1:-1])]) for z, k in ((z0, .955), (z0 + 1.2, 1), (z1 - 1.2, 1), (z1, .955))]))
    P.part("cover", along([(z, [(x, y) for x, y in ((WC + 1.4, y0 - 1.0), (WC + 1.4, y0 + 2.4), (WC - 1, y0 + 3.0), (-WC + 1, y0 + 3.0), (-WC - 1.4, y0 + 2.4), (-WC - 1.4, y0 - 1.0))]) for z in (z0 + 1.6, z1 - 12)]))
    # raised left front third, as on the real cover
    P.part("cover", body(round_poly([(Z(334), y1 - 4), (z1 - .6, y1 - 4), (z1 - .6, y1 + 1.6), (Z(334) + 3, y1 + 1.6)], [0, 0, .8, 1.4], 3), -WC + .8, -9.6, 1.0, 2))
    kn = lambda r, n=19, d=.6: [(KX + (r - (d if j % 2 else 0)) * math.sin(math.pi * j / n), Z(321) + (r - (d if j % 2 else 0)) * math.cos(math.pi * j / n)) for j in range(2 * n)]
    P.part("cover", turn_y([(y1 - 2, 9.4), (y1 + .6, 8.6), (y1 + 3.4, 8.2), (y1 + 4.6, 8.2)], 30, KX, Z(321)))
    P.part("knob", vertical([(y1 + 4.4, kn(10.0)), (y1 + 4.9, kn(10.6)), (y1 + 9.2, kn(10.6)), (y1 + 9.8, kn(10.0))]), *[turn_y([(y1 + 9.0, 1.1), (y1 + 11, 1.1)], 8, KX + 6.4 * math.cos(a), Z(321) + 6.4 * math.sin(a)) for a in (.6, .6 + 2 * math.pi / 3, .6 + 4 * math.pi / 3)])
    # rear: catch plate with its knurled pin at the left, screw at the right
    P.part("cover", body(round_poly([(z0 - 4.6, y0 - 7), (z0 + .8, y0 - 7), (z0 + .8, y1 - 2), (z0 - 4.6, y1 - 6)], [2, 0, 0, 3], 3), -WC + 3, WC - 3, .9, 2))
    P.part("knob", turn_y([(y1 - 10, 3.0), (y1 + 1, 3.0), (y1 + 1.6, 4.0), (y1 + 7.6, 4.0), (y1 + 8.6, 3.2)], 18, -WC + 5.6, z0 - 2.6)); P.part("knob", turn_y([(y0 - 9, 4.4), (y0 + 9.6, 4.4), (y0 + 10.2, 3.8)], 20, WC - 5.6, z0 - 3.0))
    # front: hinge along the upper edge, its screw standing out at the left
    P.part("cover", turn_x([(-WC - 1.6, 5.0), (-WC - 1, 5.6), (WC + .6, 5.6), (WC + 1.2, 5.0)], 24, z1 + .4, y1 - 5.6)); P.part("cover", body(round_poly([(z1 - 5, y0 - 1), (z1 + 5.6, y0 - 1), (z1 + 5.6, y1 - 6), (z1 - 5, y1 - 6)], [0, 1, 0, 0], 3), -WC - .8, WC + .4, .8, 2))
    P.part("knob", turn_x([(-WC - 14, 4.0), (-WC - 13.4, 4.8), (-WC - 7.4, 4.8), (-WC - 6.8, 3.0), (-WC - 1, 3.0)], 20, z1 + .4, y1 - 5.6)); screw(P, z1 + .4, y1 - 5.6, 3.6, WC + 1.0, 1, 70)


def front(P):
    """Round nut housing in front of the feed, trough of the body extension with its openings, ring with the front sight, barrel, legs."""
    P.part("front", turn_z([(Z(376), 26.6), (Z(377.6), 28.6), (Z(391), 28.6), (Z(394), 26.0), (Z(396.6), 22.6)], 48, 0, AX)); P.part("front", body(pts([(362, 60), (377, 59), (377, 79.4), (362, 80)]), -WR - 1.4, WR + 1.4, 1.6, 3))
    P.part("front", body(round_poly([(Z(379), AX + 4), (Z(390), AX + 4), (Z(390), AX + 27), (Z(379), AX + 27)], 3, 3), 18, 30.2, 1.0, 2))
    P.part("knob", body(capsule(Z(379), Z(390), AX - 16, 9, 7), 20, 32.5, 1.4, 3)); P.part("knob", turn_x([(-34, 4.6), (-33.4, 5.2), (-24, 5.2)], 20, Z(385), AX - 14))
    # trough: rounded below, open above; ventilated
    zs = (Z(393), Z(395), Z(476), Z(480)); sec = lambda w, yt, r=9.0, n=6: [(w, yt)] + [(-w, yt)] + [(-w + r - r * math.cos(t), AX - 21.4 + r - r * math.sin(t)) for t in np.linspace(0, math.pi / 2, n)] + [(w - r + r * math.sin(t), AX - 21.4 + r - r * math.cos(t)) for t in np.linspace(0, math.pi / 2, n)]
    trough = across([(-17.6, q := round_poly([(Z(396.6), AX - 18), (Z(474), AX - 18), (Z(474), AX + 60), (Z(396.6), AX + 60)], [6, 6, 0, 0], 5)), (17.6, q)])
    slots = [box(Z(442), Z(474), -40, 40, AX - 13.6, AX - 6.0)] + [across([(-40, q := [(Z(X), AX - 16.6), (Z(X + 5), AX - 16.6), (Z(X + 2.5), AX - 10.6)]), (40, q)]) for X in (415.6, 421.6, 427.6)] + [turn_x([(-40, 2.2), (40, 2.2)], 10, Z(399 + 3.2 * i), AX - 13.6) for i in range(4)]
    arc = across([(-40, q := [(Z(395), AX + 10.4), (Z(462), AX + 10.4), (Z(468), AX + 11.6), (Z(473), AX + 15), (Z(476), AX + 20), (Z(476), AX + 60), (Z(395), AX + 60)]), (40, q)])
    P.part("jacket", along([(z, sec(20.4, AX + 21)) for z in (zs[0], zs[3])]), trough, arc, *slots)
    for s in (-1, 1): pinhead(P, Z(405), AX + 3, 2.4, 20.2, s); pinhead(P, Z(440), AX - .5, 2.0, 20.2, s)
    P.part("pin", tube([(-20.6, AX + 6 + 6.4 * math.sin(t), Z(436) + 6.4 * math.cos(t)) for t in np.linspace(-1.3, math.pi + 1.3, 12)], 1.7, 8)); P.part("body", body(round_poly([(Z(402), AX - 25), (Z(436), AX - 25), (Z(436), AX - 20), (Z(402), AX - 20)], [2, 2, 0, 0], 3), -7, 7, 1, 2))
    # ring
    P.part("ring", turn_z([(Z(477), 21.0), (Z(478), 22.4), (Z(489), 22.4), (Z(491), 21.0)], 36, 0, AX), turn_z([(Z(470), 14.6), (Z(500), 14.6)], 32, 0, AX))
    # barrel, fins, cone with four lugs in the ring, flash hider
    P.part("barrel", turn_z([(Z(394), 15.0), (Z(396), 15.0), (Z(397), 12.6), (Z(446), 12.4), (Z(448), 11.6), (Z(482), 11.0)], 30, 0, AX)); f = []
    for i in range(14):
        X = 398.0 + 3.55 * i
        if 403.0 < X < 418: continue
        f = [(Z(X) - 2.0, 12.0), (Z(X) - .8, 16.4), (Z(X) + .8, 16.4), (Z(X) + 2.0, 12.0)]; P.part("fins", turn_z(f, 16, 0, AX))
    P.part("barrel", turn_z([(Z(404), 15.6), (Z(404.6), 16.4), (Z(418), 16.4), (Z(418.6), 15.6)], 30, 0, AX))
    P.part("barrel", turn_z([(Z(480), 12.0), (Z(484), 14.4), (Z(494), 14.4), (Z(503), 10.6), (Z(504), 10.0), (Z(553), 9.2)], 32, 0, AX))
    P.part("hider", turn_z([(Z(551.6), 9.0), (Z(552), 11.4), (Z(553.6), 11.8), (Z(554.4), 10.8), (Z(555.6), 10.8), (Z(556.4), 11.8), (Z(558), 11.4), (Z(559), 9.8), (Z(596.4), 17.2), (Z(597.4), 17.0)], 34, 0, AX), turn_z([(Z(562), 4.2), (Z(565), 7.2), (Z(599), 16.2)], 28, 0, AX), turn_z([(Z(540), 3.4), (Z(566), 3.4)], 16, 0, AX))
    # carrying handle: clamp on the barrel, stem, grip wound with cord
    P.part("ring", folded(body(round_poly([(Z(404), AX + 14), (Z(418), AX + 14), (Z(418), AX + 21), (Z(404), AX + 21)], [0, 0, 1.5, 1.5], 3), -7, 7, .8, 2))); P.part("ring", folded(turn_y([(AX + 20, 6.0), (AX + 22, 5.0), (AX + 30, 4.4), (AX + 40, 5.4)], 18, 0, Z(412))))
    g = [(-29, 5.4), (-28.4, 6.6)]; k = 10
    for i in range(k): z = -27.4 + 54.8 * i / k; g += [(z + .3, 7.2 + .7 * math.sin(math.pi * i / k)), (z + 2.6, 8.4 + .8 * math.sin(math.pi * i / k)), (z + 5.0, 7.2 + .7 * math.sin(math.pi * i / k))]
    P.part("wrap", folded(turn_z(g + [(28.4, 6.4), (29, 5.2)], 10, 0, 0) + " | rot(0,-6,0)" + at(0, AX + 41, Z(412.6))))
    P.part("ring", folded(turn_z([(-33.4, 3.4), (-32.6, 4.4), (-29, 4.8), (29, 4.8), (32.6, 4.4), (33.4, 3.4)], 16, 0, 0) + " | rot(0,-6,0)" + at(0, AX + 41, Z(412.6))))


LEAN, SPREAD, LEG = .50, .56, 285.0                                       # the feet end 238 mm below the bore, as those of the game's guns


def legs():
    """Head (x, y, z) and direction of the right leg, end of the leg."""
    o = np.array([0.0, AX - 27.0, Z(486)]); d = np.array([SPREAD, -1.0, LEAN]); d /= np.linalg.norm(d); return o, d


def bipod(P):
    o, d = legs(); z, y = o[2], o[1]
    P.part("bipod", body(pts([(478.6, 71), (491.6, 71), (492.4, 77, 3), (489, 81.4, 4), (481.6, 81.4, 4), (478, 77, 3)]), -11.0, 11.0, 1.2, 2)); P.part("bipod", turn_z([(z - 12, 8.4), (z - 11, 9.4), (z + 11, 9.4), (z + 12, 8.4)], 26, 0, y + 1))
    for s in (-1, 1):
        D = d * [s, 1, 1]; q = o + [s * 7.0, 0, 0]; T = lambda a, b, r, name, n: P.part(name, tube([tuple(q + D * a), tuple(q + D * b)], r, n))
        pinhead(P, z - 2, y + 9, 3.4, 11, s)
        T(-2, 12, 7.6, "bipod", 16); T(8, 40, 10.6, "bipod", 16); T(40, 43, 11.4, "bipod", 16); T(43, 62, 10.8, "bipod", 16); T(61, 64.6, 14.0, "bipod", 20); T(60, LEG - 3, 7.6, "leg", 16); T(66, 72, 8.6, "bipod", 18)
        f = q + D * LEG; r = lambda L_: [(f[2] + a, f[1] + b) for a, b in L_]
        P.part("foot", body(r([(-26, -1.2), (-10, -3.4), (10, -3.4), (24, -1.2), (34, 1.6), (35, 4.0), (24, 1.8), (10, .2), (-10, .2), (-26, 2.0), (-34, 4.6), (-35, 2.4)]), f[0] - 12, f[0] + 12, .7, 2)); P.part("foot", tube([tuple(f - D * 14), tuple(f)], 8.4, 18))


# --------------------------------------------------------------------------- grip, butt, sights

GF = curve([(100, Z(206.4)), (104, Z(207.4)), (109, Z(207.6)), (114, Z(208.4)), (119, Z(207.8)), (126, Z(205.6)), (134, Z(203.4)), (139, Z(203.6)), (142, Z(202.6)), (143.2, Z(200))])
GR = curve([(100, Z(189.2)), (104, Z(191)), (109, Z(192.6)), (114, Z(192.2)), (119, Z(190.8)), (126, Z(188.8)), (134, Z(186.2)), (138, Z(185.6)), (141, Z(187)), (143.2, Z(191))])
WG = 14.2


def gsec(y, n=26, w0=WG):
    """Section (x, z) of the grip at the pixel row y."""
    f, r = GF(y), GR(y); c, h = (f + r) / 2, (f - r) / 2; w = w0 * (1 if y < 139 else math.sqrt(max(.5, 1 - ((y - 139) / 6) ** 2)))
    s = lambda v: math.copysign(abs(v) ** (2 / 2.8), v)
    return A((196, y))[1], [(w * s(math.cos(t)), c + h * s(math.sin(t))) for t in (2 * math.pi * (j + .5) / n for j in range(n))]


GUARD = [(230.4, 92), (231.2, 98), (231.4, 104), (229.6, 109), (225.4, 112.4), (219, 115), (212.6, 116.8), (208.6, 116.4), (205.6, 114)]
TRIG = [(211.2, 97), (212.4, 101), (212.6, 105), (214.6, 109), (218, 111.2), (220.6, 111.8), (220.4, 110.6), (217.4, 108.6), (215.6, 104.6), (215.8, 101), (217.4, 97)]


def frame(P):
    """Housing of the trigger, its guard, the wooden grip."""
    P.part("frame", body(pts([(187.4, 84), (231, 83), (231, 97), (226, 97.4), (221, 96.8), (212, 97.4), (207, 101), (206, 104), (190, 104), (187.6, 98)]), -10.4, 10.4, 1.2, 2)); P.part("frame", body(pts([(187.6, 84.6), (230.4, 83.6), (230.4, 86.4), (187.6, 87.4)]), -13.0, 13.0, .8, 2))
    P.part("frame", body(pts([(188.6, 78), (203, 78), (204, 87, 3), (188.6, 88, 3)]), -17.0, 17.0, 3.0, 3))
    P.part("guard", strap([tuple(v) for v in O.smooth(GUARD, 4)], 3.0, 6.6)); P.part("trigger", body(soft(TRIG, .5, 2, 2), -3.6, 3.6, .6, 2))
    ys = (143.2, 142.9, 142.2, 140.8, 139, 136, 132, 126, 120, 116, 112, 108, 105, 102.4, 100.6, 100)
    P.part("wood_grip", vertical([gsec(y) for y in ys])); P.part("frame", body([(GR(y) - .9, A((196, y))[1]) for y in (100, 104, 109, 114, 119, 126, 134, 138, 140.6)] + [(GR(y) + 5, A((196, y))[1]) for y in (140.6, 126, 114, 100)], -5.6, 5.6, .8, 2)); P.part("frame", body([(GF(y) + .9, A((196, y))[1]) for y in (112, 119, 126, 134, 139)] + [(GF(y) - 5, A((196, y))[1]) for y in (139, 126, 112)], -5.0, 5.0, .8, 2))
    for s in (-1, 1): screw(P, *A((199.6, 109)), 3.8, WG - .3, s, 30); screw(P, *A((195.4, 134)), 3.8, WG - .3, s, 70); pinhead(P, *A((195.6, 91)), 4.6, 10.4, s); pinhead(P, *A((226.4, 90)), 3.2, 10.4, s)


BT = curve([A(q) for q in ((44, 83.6), (60, 82.2), (90, 79.8), (118, 78), (128, 77.8), (133, 79), (137, 81.4), (141, 84.2), (146, 86), (152, 86), (166, 84.8), (188, 82.8))])
BB = curve([A(q) for q in ((40, 140), (64, 133.8), (80, 129.4), (100, 122.8), (120, 116.4), (140, 110.2), (152, 106.6), (164, 104), (175, 102.4), (188, 101))])
BW = curve([(Z(40), 21.0), (Z(90), 20.4), (Z(120), 18.6), (Z(140), 16.0), (Z(152), 15.0), (Z(188), 15.0)])
END = [(47.4, 83), (50.6, 92), (55, 104), (59.6, 117), (63.4, 129), (65.4, 134.6)]                          # rear face of the wood


def butt(P):
    f = lambda z, g=0.0, n=28: (z, oval(float(BT(z)) + g, float(BB(z)) - g, float(BW(z)) + g, n, 2.6, .04))
    joint = across([(-60, q := [A(u) for u in [(20, 60)] + [(47.4, 60)] + END + [(66, 160), (20, 160)]]), (60, q)])
    slot = across([(-60, q := soft([(101.6, 92), (104.4, 90.6), (107.4, 91.4), (110, 104), (109.6, 108.6), (106.6, 110), (103, 108.4), (101, 96)], 1, 3, 4)), (60, q)])
    hollow = across([(12.0, q := soft([(100.8, 91), (104.4, 89.6), (108.4, 91), (110.8, 104), (110.2, 109.4), (106.6, 111), (102.2, 109), (100.2, 96)], 1, 3, 4)), (40, q)])
    left = across([(-40, q := soft([(100.8, 91), (104.4, 89.6), (131, 92.6), (131, 103), (110.2, 109.4), (106.6, 111), (102.2, 109), (100.2, 96)], 1, 3, 4)), (-16.6, q)])
    P.part("wood_butt", along([f(Z(X)) for X in (36, 50, 64, 78, 92, 106, 118, 125, 130, 134, 138, 142, 147, 152.4)]), joint, slot, hollow, left)
    # steel shoe of the neck, the two wings with their screws
    P.part("neck", along([f(Z(X), g) for X, g in ((152, .2), (152.4, .9), (166, .9), (178, .9), (187.8, .9))]))
    wing = soft([(143.4, 95.4), (145, 91.4), (149, 89.6), (170, 87.6), (189, 86), (189, 100, 1), (176, 98.4), (150, 100.4), (145.6, 99)], 1, 2, 2)
    for s in (-1, 1): P.part("neck", body(wing, *side(s, 11, 17.8), .8, 2)); screw(P, *A((153, 95)), 4.4, 17.6, s, 40); screw(P, *A((173, 92.4)), 4.4, 17.6, s, 110)
    # butt plate and the folded shoulder rest with its hinge on top
    r = lambda d: [(x - d, y) for x, y in END]
    P.part("bplate", body(pts([(q[0] + .6, q[1]) for q in END] + r(1.2)[::-1], 0), -20.6, 20.6, .8, 2)); P.part("bplate", body(pts([(x, y) for x, y in r(1.6)] + [(61.0, 134.0), (57, 122), (51.4, 107), (46, 94), (42.6, 86), (43, 82.4)][0:6], 0), -17.6, 17.6, .9, 2))
    P.part("bplate", turn_x([(-14, 3.8), (-13.4, 4.4), (13.4, 4.4), (14, 3.8)], 20, *A((45.6, 82.8)))); P.part("bplate", body(pts([(45, 81), (60, 80.4), (72, 80.3), (72, 82), (45, 84)]), -8, 8, .7, 2)); P.part("pin", turn_y([(A((66, 81))[1] - 1, 3.0), (A((66, 80.2))[1] + .7, 3.0), (A((66, 80.2))[1] + 1.1, 2.4)], 14, 0, Z(66)))


def sights(P):
    # rear: ramp with a long opening, slide with its two knurled heads, notch between two ears
    y = AX + 19; w = 9.6
    P.part("rsight", body(pts([(201.6, 66), (239, 64.4), (239, 53.8, 1.2), (213, 55, 1), (211, 60, 1), (201.6, 60.6, 1)]), -w, w, .8, 2), vertical([(AX + 22, q := round_poly([(-4.6, Z(216)), (4.6, Z(216)), (4.6, Z(236.4)), (-4.6, Z(236.4))], 4.4, 5)), (AX + 70, q)]), across([(-40, q := [A(u) for u in ((222, 57), (236.4, 56.2), (236.4, 59.6), (222, 60.4))]), (40, q)]))
    P.part("rsight", body(round_poly([(Z(201.8), AX + 21), (Z(214), AX + 21), (Z(214), AX + 31), (Z(201.8), AX + 31)], [0, 0, 2, 2], 3), -w - 2.4, w + 2.4, .8, 2))
    P.part("rsight", body(pts([(213, 52.8, 1), (221.4, 52.4, 1), (221.4, 61, 1), (213, 61.4, 1)]), -w - 1.8, w + 1.8, .8, 2), vertical([(AX + 20, q := round_poly([(-4, Z(200)), (4, Z(200)), (4, Z(240)), (-4, Z(240))], .5, 2)), (AX + 70, q)]))
    kn = lambda r: [((r - (.4 if j % 2 else 0)) * math.cos(math.pi * j / 18) + Z(217.4), (r - (.4 if j % 2 else 0)) * math.sin(math.pi * j / 18) + AX + 36) for j in range(36)]
    for s in (-1, 1): P.part("knob", across(sorted([(s * (w + 1.4), kn(5.6)), (s * (w + 6.0), kn(5.6)), (s * (w + 6.6), kn(5.0))])))
    z = RS; notch = along([(z - 30, q := [(0, SL - 4.4), (4.6, SL + 6), (-4.6, SL + 6)]), (z + 30, q)])
    P.part("rsight", body([(z - 4.0, AX + 28), (z + 5.0, AX + 28), (z + 4.0, SL - 3), (z + 1.0, SL + 1.6), (z - 2.6, SL + 2.4), (z - 4.0, SL - 1)], -w - 1.2, w + 1.2, .7, 2), notch)
    # front: foot on the ring, post with the blade between low shoulders
    P.part("fsight", body(pts([(473, 60), (476.4, 56), (482.6, 50.6, 3), (485.0, 46), (491.0, 46), (492.6, 50.6, 3), (497.4, 56), (499, 60)]), -5.4, 5.4, 1.4, 2)); P.part("ring", body(pts([(476.4, 64), (477.4, 57.4, 2), (482, 53, 3), (493, 53, 3), (496.4, 57.4, 2), (496.4, 64)]), -11, 11, 3.0, 3))
    z = FS; P.part("fsight", body([(z - 5.6, AX + 34), (z + 7, AX + 34), (z + 6, SL - 6), (z - 4.6, SL - 6)], -4.4, 4.4, .8, 2)); P.part("fsight", body([(z - 4.4, SL - 8), (z + 5, SL - 8), (z + 3.4, SL), (z - 2.4, SL)], -1.0, 1.0, .15))


# --------------------------------------------------------------------------- cocking handle, magazine, cartridges, charger

KX = 13.6                                                                 # filler cap of the oil reservoir, right of the line of sight
HZ = Z(284.6)                                                             # the cocking handle when forward


def cocking(P):
    P.part("slide", body(round_poly([(HZ - 52, AX - 13.2), (HZ + 12, AX - 13.2), (HZ + 12, AX - 3.8), (HZ - 52, AX - 3.8)], [2, 0, 0, 2], 3), WT + 1.2, WT + 4.6, .6, 2))
    h = [(HZ - 6.6, AX - 2.6), (HZ + 5.6, AX - 2.2), (HZ + 9.0, AX - 6), (HZ + 9.0, AX - 13), (HZ + 6.2, AX - 22), (HZ + 6.4, AX - 31), (HZ + 9.4, AX - 39), (HZ + 13.4, AX - 45.6), (HZ + 12.8, AX - 48.6), (HZ + 9.2, AX - 48.6), (HZ + 3.2, AX - 42.6), (HZ - 1.8, AX - 34), (HZ - 4.6, AX - 22), (HZ - 6.0, AX - 12)]
    s = O.soft; O.setup(lambda q: q, None, None); P.part("handle", body(s(h, 1.2, 3, 3), WT + 3.6, WT + 14.6, 2.2, 3)); O.setup(A, Z, lambda y: A((218, y))[1])


def magazine(P):
    x0, x1 = MX, MX + ML
    inside = along([(M0, q := [(x0 - 9, MY - 12.4), (x1 - 2.4, MY - 12.4), (x1 - 2.4, MY + 12.4), (x0 - 9, MY + 12.4)]), (M1, q)])
    win = vertical([(MY + 9, q := [(x0 + 20, M0 + 21), (x0 + 21, M0 + 14.6), (x1 - 30, M0 + 14.6)] + [(x1 - 30 + 8 * math.sin(t), M0 + 24 - 9.4 * math.cos(t)) for t in np.linspace(0, math.pi / 1.4, 6)] + [(x1 - 40, M0 + 37)]), (MY + 30, q)])
    f = lambda w=0.0, e=0.0: round_poly([(x0, M0 - 3.6 - e), (x1 + e, M0 - 3.6 - e), (x1 + e, M1 + 3.4 + e), (x0, M1 + 3.4 + e)], [0, 2.4, 2.4, 0], 4)
    import shapes as SH
    g = f(); i = SH.inset(g, .9)
    P.part("mag", vertical([(MY - MH, i), (MY - MH + .9, g), (MY + MH - .9, g), (MY + MH, i)]), inside, win)
    # raised strips on the upper sheet: along the window and the rear edge, a plate with its slanting edge in front of the window, rivets
    bar_ = lambda a, b, u, v, h=1.1, r=1.0: P.part("mag", vertical([(MY + MH - .6, q := round_poly([(a, u), (b, u), (b, v), (a, v)], r, 3)), (MY + MH + h - .3, q), (MY + MH + h, SH.inset(q, .3))]))
    bar_(x0 + 3, x1 - 3, M0 + 5.0, M0 + 11.6, 1.6); bar_(x0 + 1, x1 - 1, M0 - 2.8, M0 + 2.0, .9)
    q = round_poly([(x0 + 4, M0 + 27), (x0 + 24, M0 + 25.6), (x1 - 20, M0 + 40), (x1 - 8, M0 + 41), (x1 - 8, M1 + 1.2), (x0 + 4, M1 + 1.2)], [1, 3, 3, 1, 1, 1], 3); P.part("mag", vertical([(MY + MH - .6, q), (MY + MH + .6, q), (MY + MH + .9, SH.inset(q, .3))]))
    for z, xs in ((M0 - .4, (.12, .36, .62, .88)), (M1 - 2.6, (.1, .55, .72, .9))):
        for k in xs: P.part("mag", turn_y([(MY + MH, 1.5), (MY + MH + 1.5, 1.5), (MY + MH + 1.9, .9)], 10, x0 + ML * k, z))
    P.part("mag", vertical([(MY - MH + 1.6, q := round_poly([(x0 + 4, M0 - 11.4), (x1 - 1, M0 - 11.4), (x1 - 1, M0 - 2), (x0 + 4, M0 - 2)], [2, 2, 0, 0], 3)), (MY + 4.6, q), (MY + 5.4, SH.inset(q, .8))]))
    # below: two ribs; mouth's rim; ears round the hinge's pin
    for z in (M0 + 18, M0 + 58): P.part("mag", vertical([(MY - MH - 1.1, SH.inset(q := round_poly([(x0 + 10, z), (x1 - 8, z), (x1 - 8, z + 9), (x0 + 10, z + 9)], 2.6, 4), .5)), (MY - MH - .6, q), (MY - MH + .5, q)]))
    e = round_poly([(x0 + 1, M1 + 1), (x0 + 24, M1 + 1), (HINGE[0] + 9, HINGE[2] + 5), (HINGE[0], HINGE[2] + 8.6), (HINGE[0] - 7, HINGE[2] + 4), (HINGE[0] - 6, HINGE[2] - 5)], [0, 3, 5, 6, 4, 2], 4)
    P.part("latch", vertical([(MY - 10.0, e), (MY + 10.0, e)]), vertical([(MY - 9.4, q := [(HINGE[0] - 12, HINGE[2] - 7.0), (HINGE[0] + 12, HINGE[2] - 7.0), (HINGE[0] + 12, HINGE[2] + 14), (HINGE[0] - 12, HINGE[2] + 14)]), (MY + 9.4, q)]))
    # follower with its zigzag spring behind the cartridges
    P.part("magin", along([(M0 + 1, q := [(x1 - 13.4, MY - 11.6), (x1 - 11.8, MY - 11.6), (x1 - 11.8, MY + 11.6), (x1 - 13.4, MY + 11.6)]), (M1 - 1, q)]))
    # catch at the outer end that holds the magazine forward, thumb lever of the rear catch below, bracket in front
    P.part("latch", vertical([(MY - 4.6, q := round_poly([(x1 - 1, M0 + 40), (x1 + 6.4, M0 + 42), (x1 + 7, M1 + 2), (x1 + 11.6, M1 + 13), (x1 + 8, M1 + 14.6), (x1 + 2, M1 + 4), (x1 - 1, M1 + 1)], [0, 3, 2, 1.5, 1.5, 2, 0], 3)), (MY + 5.0, q)])); P.part("mpin", turn_y([(MY - 6.6, 4.4), (MY + 6.8, 4.4), (MY + 7.4, 3.8)], 18, x1 + 4.0, M0 + 52)); P.part("latch", turn_y([(MY - 5.6, 6.4), (MY + 5.8, 6.4)], 20, x1 + 4.0, M0 + 52))
    c = x0 + 46.0
    P.part("latch", body(round_poly([(M0 - 13, MY - MH - 5), (M0 + 16, MY - MH - 5), (M0 + 16, MY - MH + .8), (M0 - 3, MY - MH + .8), (M0 - 3, MY - 1), (M0 - 13, MY - 1)], [3, 2.5, 0, 0, 0, 1.5], 3), c - 12, c + 12, .8, 2), box(M0 - 20, M0 + 12, c - 8.6, c + 8.6, MY - MH - 12, MY + 10))
    P.part("latch", body(round_poly([(M0 - 14, MY - 4), (M0 - 19, MY - 8), (M0 - 20, MY - 13), (M0 - 15, MY - MH - 5), (M0 - 6, MY - MH - 6), (M0 + 8, MY - MH - 3), (M0 + 8, MY - MH + 1), (M0 - 4, MY - MH + 1), (M0 - 4, MY - 4)], [2, 2, 2, 3, 3, 1, 0, 0, 0], 3), c - 7.4, c + 7.4, 1.2, 2)); P.part("mpin", turn_x([(c - 13, 2.2), (c + 13, 2.2)], 12, M0 - 8, MY - 7)); P.part("latch", turn_x([(c - 12.6, 3.0), (c + 12.6, 3.0)], 14, M0 - 8, MY - 7))
    P.part("latch", body(round_poly([(M1 + 2, MY - 9), (M1 + 9.6, MY - 9), (M1 + 9.6, MY + 2), (M1 + 2, MY + 6)], [0, 1.5, 2, 0], 3), x0 + 50, x0 + 104, .8, 2))


def cartridge(i, n=8):
    """One of the twenty: 6.5 mm Carcano, 76.5 mm long, round nosed, its head at the rear wall."""
    col, row = divmod(i, 2); z = M0 + 1.6; x = FIRST + PITCH * col + (PITCH / 2 if row else 0); y = MY + (ROW if row else -ROW)
    return turn_z([(z, 5.7), (z + 1.4, 5.7), (z + 2.2, 4.8), (z + 3.2, 5.6), (z + 41, 5.4), (z + 44.6, 3.9), (z + 52.5, 3.8), (z + 53, 3.4), (z + 71, 3.0), (z + 76.5, .8)], n, x, y)


def rounds(P):
    for i in range(20): P.part("round", cartridge(i, 8 if i % 2 else 6))


def charger(P, name="charger", fine=True):
    """Two channels round the heads and noses of the cartridges, a cross bar and a wire loop at the mouth's side: the hand's end."""
    a, b = FIRST - 7.0, FIRST + PITCH * 10 + 3.4; t = 1.0; h = 11.4
    for z0, z1, lip in ((M0 + .3, M0 + 1.3, 9.0), (M1 - .6, M1 - 1.6, -12.0)):
        zz = sorted((z0, z1)); P.part(name, along([(zz[0], q := round_poly([(a - 14, MY - h), (b, MY - h), (b, MY + h), (a - 14, MY + h)], [1, 4, 4, 1], 3)), (zz[1], q)]))
        for s in (-1, 1): l_ = sorted((z0, z0 + lip)); P.part(name, vertical([(min(MY + s * h, MY + s * (h - t)), q := round_poly([(a - 14, l_[0]), (b - 3, l_[0]), (b - 3, l_[1]), (a - 14, l_[1])], [0, 1, 1, 0], 2)), (max(MY + s * h, MY + s * (h - t)), q)]))
    P.part(name, along([(M0 + .8, q := round_poly([(a - 14, MY - h + .6), (a - 12.6, MY - h + .6), (a - 12.6, MY + h - .6), (a - 14, MY + h - .6)], .3, 2)), (M1 - 1.0, q)]))
    c, d, r = a - 14, a - 44, 9.0; za, zb = M0 + 5, M1 - 5
    loop = [(c + 3, MY, za), (c - 6, MY, za), (d + r, MY, za)] + [(d + r - r * math.sin(v), MY, za + r - r * math.cos(v)) for v in np.linspace(.3, math.pi / 2, 5)] + [(d + r - r * math.cos(v), MY, zb - r + r * math.sin(v)) for v in np.linspace(0, math.pi / 2 - .3, 5)] + [(d + r, MY, zb), (c - 6, MY, zb), (c + 3, MY, zb)]
    P.part(name, tube(loop, 2.7, 12 if fine else 4))


def script_world(k):
    """0: to 5 m and the equipment screen, 1: 12 m, 2: 25 m, 3: beyond."""
    P = Script(); m = (20, 12, 7, 5)[k]; b_ = .9 if k == 0 else 0; q = lambda L_: [A(u) for u in L_]
    P.part("tube", turn_z([(Z(201), WT), (Z(292), WT)], m, 0, AX)); P.part("cap", turn_z([(Z(187), 24.4), (Z(201.6), 24.4)], m, 0, AX))
    if k < 3: P.part("cap", body(q([(175, 69.6), (187, 68.6), (187, 81.6), (175, 82.4)]), -14.6, 14.6, b_))
    if k < 2:
        P.part("body", body([(Z(264), AX), (Z(264), AX + 21.8), (Z(292), AX + 21.8), (Z(292), AX)], -15, 15, 0)); P.part("body", body([(Z(224), AX - 17.4), (Z(292), AX - 17.4), (Z(292), AX), (Z(224), AX)], -WT - 2.4, WT + 2.4, 0)); P.part("body", body([(Z(240), AX - 20.6), (Z(292), AX - 22.6), (Z(292), AX - 12), (Z(240), AX - 12)], -17, 17, 0))
    z0, z1 = Z(288.6), Z(378)
    P.part("body", body([(z0, AX - 24), (z1, AX - 25), (z1, AX + 26), (z0, AX + 26)], -WR, WR, 2.0 if k == 0 else 0))
    if k < 3: P.part("feed", box(M0 - 16, M1 + 5, WR - 2, MX - .4, MY - 15.6, MY + 16)); P.part("frame", body(q([(311, 81), (361, 79), (361, 84.6), (311, 87)]), -9.4, 9.4, 0))
    if k < 2: P.part("feed", box(M0 - 14, M1 + 6, WR - 2, WR + 4.6, AX + 18, AX + 24.8)); P.part("feed", box(z0 + 30, z0 + 128, -WR - 1.8, -WR + 2, AX - 15, AX + 2)); P.part("pin", turn_y([(MY - 18, 5.4), (MY + 19, 5.4)], (10, 6)[k], HINGE[0], HINGE[2]))
    c0, c1, y0, y1 = Z(288.4), Z(380.6), AX + 24, AX + 45.4
    P.part("cover", along([(z, O.both([(WC, y0), (WC, y1 - 5), (WC - 5, y1)] if k < 2 else [(WC, y0), (WC, y1)])) for z in (c0, c1)]))
    if k < 2: P.part("knob", turn_y([(y1 - 1, 8.4), (y1 + 4, 8.4), (y1 + 4.4, 10.6), (y1 + 9.6, 10.6)], (16, 8)[k], KX, Z(321))); P.part("knob", turn_y([(y1 - 12, 3.8), (y1 + 8.4, 3.8)], 6, -WC + 5.6, c0 - 1)); P.part("knob", turn_x([(-WC - 13, 4.8), (-WC, 4.8)], (8, 5)[k], c1 - 4, y1 - 5.6))
    P.part("front", turn_z([(Z(376), 28.4), (Z(391), 28.4), (Z(396.6), 22.6)] if k < 3 else [(Z(376), 26), (Z(396), 24)], m, 0, AX))
    sec = [(-20.4, AX + 10.4), (-20.4, AX - 13), (-13, AX - 21.4), (13, AX - 21.4), (20.4, AX - 13), (20.4, AX + 10.4)]
    if k < 2:
        P.part("jacket", along([(Z(392), sec), (Z(480), sec)]), box(Z(396.6), Z(476), -17.6, 17.6, AX - 18, AX + 40), *([box(Z(442), Z(474), -40, 40, AX - 13.6, AX - 6)] if k == 0 else []))
        P.part("barrel", turn_z([(Z(394), 12.4), (Z(482), 11)], m, 0, AX)); X = [398, 401.5] + [420 + 4.4 * i for i in range(6)]
        for x_ in X if k == 0 else (): P.part("fins", turn_z([(Z(x_) - 2.4, 12), (Z(x_), 16.4), (Z(x_) + 2.4, 12)], 12, 0, AX))
        if k == 1: P.part("fins", turn_z([(Z(397), 15.4), (Z(446), 15.4)], m, 0, AX))
        P.part("ring", folded(body([(Z(404), AX + 10), (Z(418), AX + 10), (Z(415), AX + 38), (Z(410), AX + 38)], -5, 5, 0))); P.part("barrel", turn_z([(Z(404), 16.4), (Z(418.6), 16.4)], m, 0, AX))
    else: P.part("jacket", along([(Z(392), sec), (Z(480), sec)]))
    if k < 3: P.part("wrap", folded(turn_z([(-31, 5), (-28, 7.6), (0, 9), (28, 7.6), (31, 5)] if k < 2 else [(-30, 7.6), (30, 7.6)], (12, 7, 4)[k], 0, 0) + " | rot(0,-6,0)" + at(0, AX + 41, Z(412.6))))
    P.part("ring", turn_z([(Z(477), 22.4), (Z(491), 22.0)], m, 0, AX))
    P.part("barrel", turn_z([(Z(480), 14), (Z(494), 14.4), (Z(503), 10.2), (Z(553), 9.2)] if k < 3 else [(Z(480), 11), (Z(556), 9)], m, 0, AX))
    P.part("hider", turn_z([(Z(551), 11.6), (Z(558), 11.6), (Z(559), 9.8), (Z(597.4), 17.2)] if k < 3 else [(Z(552), 9.4), (Z(597.4), 17)], m, 0, AX), *([turn_z([(Z(563), 5), (Z(599), 16.2)], m, 0, AX)] if k == 0 else []))
    # legs
    o, d = legs()
    if k < 3: P.part("bipod", body(q([(478, 70), (492, 70), (490, 81.6), (480, 81.6)]), -11, 11, 0))
    for s in (-1, 1):
        D = d * [s, 1, 1]; h = o + [s * 7.0, 0, 0]; f = h + D * LEG; r = (14, 8, 4, 3)[k]
        if k < 2: P.part("bipod", tube([tuple(h), tuple(h + D * 62)], 10.8, r)); P.part("bipod", tube([tuple(h + D * 61), tuple(h + D * 65)], 14, r))
        P.part("leg", tube([tuple(h), tuple(f)], 7.6, r))
        if k < 3: P.part("foot", body([(f[2] + a, f[1] + b) for a, b in ([(-26, -1.2), (0, -3.4), (26, -1.2), (35, 3), (24, 1.8), (-24, 1.8), (-35, 4)] if k == 0 else [(-34, -2), (34, -2), (34, 3), (-34, 3)])], f[0] - 12, f[0] + 12, 0))
    # trigger, grip, butt
    P.part("frame", body(q([(187.4, 80), (231, 80), (231, 97), (212, 97.4), (206, 102), (188, 102)]), -11.4, 11.4, b_))
    if k < 2:
        g = np.array([A(u) for u in (GUARD if k == 0 else GUARD[::2])]); t = np.gradient(g, axis=0); u_ = np.stack([-t[:, 1], t[:, 0]], -1) / np.linalg.norm(t, axis=1)[:, None] * 1.5
        P.part("guard", body([tuple(v) for v in np.vstack([g + u_, (g - u_)[::-1]])], -6.4, 6.4, 0)); P.part("trigger", body(q(TRIG[::2] if k == 0 else [(211, 97), (213, 107), (220, 112), (217, 97)]), -3.6, 3.6, 0))
    P.part("wood_grip", vertical([gsec(y, (20, 12, 6, 4)[k], WG + .4) for y in ((143, 141.6, 138, 128, 118, 110, 104, 100), (143, 139, 118, 109, 100), (143, 120, 100), (143, 100))[k]]))
    S = ((36, 64, 92, 118, 128, 134, 141, 150, 168, 189), (36, 118, 129, 141, 168, 189), (40, 125, 143, 189), (56, 130, 189))[k]; joint = across([(-60, v := [A(u) for u in ((20, 60), (45.6, 60), (45.6, 83), (62, 134), (66, 160), (20, 160))]), (60, v)])
    P.part("wood_butt", along([(Z(X), oval(float(BT(Z(X))), float(BB(Z(X))), float(BW(Z(X))), (22, 12, 7, 4)[k], 2.5, .04)) for X in S]), *([joint] if k < 3 else []), *([across([(-60, v := q([(102, 91), (108, 91), (110, 108), (104, 109)])), (60, v)])] if k < 2 else []))
    if k < 2: [P.part("neck", body(q([(144, 95), (149, 89.6), (188, 86), (188, 100), (150, 100.4)]), *side(s, 11, 17.6), 0)) for s in (-1, 1)]
    if k < 3: P.part("bplate", body(q([(47, 82), (65, 134.4), (61, 134), (51.4, 107), (42.6, 86)]), -15, 15, 1.4 if k == 0 else 0))
    # sights
    if k < 3: P.part("rsight", body(q([(201.6, 66), (239, 64.4), (239, 53.8), (213, 54), (211, 60), (201.6, 60.6)]), -9.6, 9.6, b_))
    if k == 0: P.part("rsight", box(Z(213), Z(221.4), -11.4, 11.4, AX + 26, AX + 47))
    if k < 3: P.part("rsight", box(RS - 3.6, RS + 4, -10.4, 10.4, AX + 26, SL + 2), *([along([(RS - 30, v := [(0, SL - 4.4), (4.6, SL + 6), (-4.6, SL + 6)]), (RS + 30, v)])] if k < 2 else []))
    P.part("fsight", body(q([(476, 58), (484, 48), (485, 40.6), (490, 40.4), (491.6, 48), (498, 58)] if k < 2 else [(478, 58), (485, 40), (490, 40), (497, 58)]), -4.8, 4.8, b_))
    # cocking handle, magazine, charger (shut in the magazine)
    if k < 3: P.part("handle", body([(HZ - 6, AX - 3), (HZ + 9, AX - 3), (HZ + 6.2, AX - 26), (HZ + 13, AX - 48), (HZ + 9, AX - 48.6), (HZ - 3, AX - 34)], WT, WT + 14, 1.6 if k == 0 else 0))
    x0, x1 = MX, MX + ML
    P.part("mag", vertical([(MY - MH, v := [(x0, M0 - 3.6), (x1, M0 - 3.6), (x1, M1 + 3.4), (x0, M1 + 3.4)]), (MY + MH + .6, v)]) if k else body([(M0 - 3.6, MY - MH), (M1 + 3.4, MY - MH), (M1 + 3.4, MY + MH), (M0 - 3.6, MY + MH)], x0, x1, 1.0, 2), *([vertical([(MY + 9, v := [(x0 + 20, M0 + 14.6), (x1 - 24, M0 + 14.6), (x1 - 22, M0 + 34), (x1 - 40, M0 + 37), (x0 + 20, M0 + 21)]), (MY + 30, v)])] if k == 0 else []))
    if k == 0: P.part("round", box(M0 + 12, M0 + 40, x0 + 18, x1 - 18, MY + 8.4, MY + 9.4)); P.part("latch", box(M0 + 40, M1 + 8, x1 - 1, x1 + 7, MY - 5, MY + 5)); P.part("latch", box(M0 + 8, M0 + 28, x0 + 12, x0 + 28, MY - MH - 14, MY - MH + 1)); P.part("mag", box(M0 + 5, M0 + 11.6, x0 + 3, x1 - 3, MY + MH - .5, MY + MH + 1.6))
    a, b = FIRST - 7, FIRST + PITCH * 10
    if k == 0:                                                             # the charger stays inside the shut magazine: only its handle is shorter there
        P.part("w_charger", box(M0 + 2, M1 - 2, a - 4, b, MY - 6.4, MY + 6.4)); P.part("w_charger", tube([(a + 1, MY, M0 + 8), (a - 34, MY, M0 + 8), (a - 34, MY, M1 - 8), (a + 1, MY, M1 - 8)], 2.6, 5))
    else: P.part("w_charger", box(M0 + 2, M1 - 2, a - 4, b, MY - 6.4, MY + 6.4))
    return P.text()


# --------------------------------------------------------------------------- paint

def paint(p, n, ids, names, AO, edge, noise):
    """Black-blued steel, worn grey at the edges and thin on the magazine's sheets; reddish walnut, the grip with slanting grooves; brass cartridges with bright bullets."""
    import sculta as SC
    import surf as SF
    import woods as WD
    noise = SF.par(noise)
    is_ = lambda *q: np.isin(ids, [names.index(s) for s in q if s in names])
    x, y, z = p[:, 0] * 1e3, p[:, 1] * 1e3, p[:, 2] * 1e3
    mix = lambda a, b, k: a * (1 - k[:, None]) + b * k[:, None]
    P_ = SC.load(str(_HERE / "work" / (TAG + ".glb"))); fpv = "rsight" in names and "charger" in names
    mk = lambda f: [type("P", (), {"v": np.array(v, float), "f": t})() for q, v, t in P_ if f(q)]
    wood, rnd, dark, wrap = is_("wood_butt", "wood_grip"), is_("round"), is_("inner"), is_("wrap")
    neck = is_("wood_butt") & (z > Z(152)) if not fpv else np.zeros(len(p), bool)
    wood &= ~neck
    d = np.full(len(p), 1.0); d[~wood] = SF.edges(str(_HERE), mk(lambda q: not q.startswith("wood") and q not in ("inner", "wrap", "round", "fins")), p[~wood], deg=22, reach=0.0014)
    if wood.any(): d[wood] = SF.edges(str(_HERE), mk(lambda q: q.startswith("wood")), p[wood], deg=26, reach=0.0014)
    for q, v in ((is_("mag", "charger", "w_charger"), .6), (is_("slide"), .5), (rnd, .62), (is_("rsight", "knob"), .5), (is_("fins", "barrel"), .42), (is_("jacket"), .45)): AO = np.where(q, np.maximum(AO, v), AO)
    base = np.array((47, 48, 52), float); c = np.zeros(p.shape) + base
    for q, v in {"pin": (80, 80, 78), "mpin": (80, 80, 78), "trigger": (84, 82, 78), "handle": (50, 53, 62), "slide": (56, 59, 66), "mag": (62, 61, 60), "latch": (52, 53, 56), "charger": (98, 96, 90), "w_charger": (98, 96, 90), "barrel": (56, 57, 60),
                 "fins": (54, 55, 58), "hider": (52, 50, 49), "leg": (44, 44, 46), "bipod": (45, 46, 49), "foot": (52, 51, 50), "bplate": (58, 58, 59), "neck": (45, 46, 50), "frame": (46, 46, 49), "knob": (56, 56, 58), "feed": (50, 50, 52), "magin": (60, 60, 58)}.items(): c[is_(q)] = v
    c[neck] = (45, 46, 50)
    q = is_("cover") & (n[:, 1] > .8); c[q] = (54, 54, 56)
    # brown patina in the thin blueing of sheets and long tubes
    k = np.clip((noise(p, 34, 11) - .46) * 3.2, 0, 1) * np.where(is_("mag", "leg", "cover", "foot", "hider"), .55, .25); c = np.where((~(wood | rnd | dark | wrap))[:, None], mix(c, np.array((66.0, 56.0, 47.0)) * np.ones_like(c), k), c)
    rd = is_("barrel", "leg", "bipod", "tube", "cap", "front", "hider"); d = np.where(rd & (np.abs(n[:, 2]) < .25), np.maximum(d, .0011), d)
    if fpv: d = np.where(is_("fins"), np.where(np.hypot(x, y - AX) > 15.7, .0004, .003), d)
    metal = ~(wood | rnd | dark | wrap)
    S = globals().get("SHOWN"); kept = None if S is None else {}                   # for the normal and the specular map (tools/hand_maps.py)

    def deep(on, mm):
        """So far below the surface there, in millimetres."""
        if S is not None: S["height"][on] -= np.asarray(mm) * 1e-3
    blank = c[metal]
    c[metal] = SF.metal(blank.copy(), p[metal], n[metal], AO[metal], d[metal], noise, np.ones(int(metal.sum()), bool), sheen=1.15, nicks=.5, wear=.62, halo=.6, keep=kept)
    if S is not None:
        import surface_maps as SM
        kept["worn"] = kept["worn"] * .62; rough = np.full(len(p), .42)
        for q, v in {"slide": .34, "handle": .36, "trigger": .36, "pin": .36, "mpin": .36, "mag": .46, "leg": .48, "hider": .58, "fins": .50, "jacket": .50, "jin": .60, "foot": .54}.items(): rough[is_(q)] = v
        S["light"][metal], S["gloss"][metal] = SM.shine(blank, rough[metal], np.ones(len(blank), bool), AO[metal], kept)
        deep(metal, kept["scratched"] * .03)
    if fpv:
        # fine cross grooves on the cover's top against glare, crossing lines on the slide, dots on the thumb lever
        q = is_("cover") & (n[:, 1] > .9) & (y > AX + 44.8) & (np.abs(x) < WC - 6) & (z > Z(293)) & (z < Z(374)); w = np.abs((z[q] / 1.7) % 1 - .5) * 2; k = np.clip((noise(p[q], 60, 21) - .22) * 3, 0, 1); c[q] *= (1 - .34 * k * (w > .52))[:, None]; deep(q, .14 * k * SF.ss(.40, .64, w))
        q = is_("slide") & (n[:, 0] > .8) & (z < HZ - 13); a, b = (z[q] + y[q] * 1.6) / 2.3 % 1, (z[q] - y[q] * 1.6) / 2.3 % 1; c[q] += (22 * ((a < .24) | (b < .24)))[:, None]; deep(q, .16 * np.maximum(*(SF.ss(.20, .0, np.abs(t - .12)) for t in (a, b))))
        q = is_("latch") & (y < MY - 7) & (z < M0 - 2); a, b = (x[q] / 1.5) % 1, ((y[q] + z[q] * .4) / 1.5) % 1; c[q] *= (1 - .4 * ((a < .4) & (b < .4)))[:, None]; deep(q, .16 * SF.ss(.30, .10, np.hypot(a - .2, b - .2)))

        def mark(s, U_, V, ratio, where, k_=.7, col=(150, 150, 146)):
            i = where & (U_ > 0) & (U_ < 1) & (V > 0) & (V < 1)
            if i.any(): t = SF.stamp(s, U_[i], V[i], ratio) * k_ * np.clip(.5 + .8 * noise(p[i], 300, 60), 0, 1); c[i] = mix(c[i], np.array(col, float) * np.ones((int(i.sum()), 1)) * (.45 + .55 * AO[i])[:, None], t); deep(i, .12 * t)
        mark("52", (z - HZ + 3) / 7, (AX - 9 - y) / 5.6, 1.25, is_("handle") & (n[:, 0] > .7), .8)
        mark("BREDA", (Z(330) - z) / 34, (AX + 40 - y) / 6.4, 5.3, is_("cover") & (n[:, 0] < -.7), .6)
        q = is_("hider") & ((x * n[:, 0] + (y - AX) * n[:, 1]) < 0) & (z > Z(561)); c[q] *= .5
    else:
        k = is_("fins") & (z > Z(397)) & (z < Z(446)); c[k] *= np.where(np.abs(((z[k] - Z(398)) / 7.8) % 1 - .5) > .3, 1.3, .55)[:, None]
    # cartridges: brass, the bullet jacketed in cupro-nickel
    if rnd.any():
        k = rnd; b = np.where((z[k] > M0 + 1.6 + 52.6)[:, None], np.array([128.0, 124.0, 114.0]), np.array([146.0, 116.0, 62.0])); c[k] = b * (.78 + .34 * noise(p[k], 130, 3))[:, None] * (.40 + .60 * AO[k])[:, None] + (SF._studio_spec(n[k], np.full(int(k.sum()), .3)) * 62 * AO[k])[:, None]
        if S is not None: S["light"][k] = b / b.max(1)[:, None] * (.52 * (.75 + .4 * noise(p[k], 130, 3)) * AO[k] ** .8)[:, None]; S["gloss"][k] = SM.gloss_of(.36 + .16 * (noise(p[k], 210, 4) - .5))
        if not fpv:                                                            # carried: one sheet under the magazine's window stands for the upper row
            t = np.abs((x[k] - FIRST - PITCH / 2 + PITCH / 2) % PITCH - PITCH / 2) / (PITCH / 2); c[k] *= np.where(t < .92, .92 * np.sqrt(np.clip(1 - .85 * t * t, 0, 1)), .22)[:, None]
    # cord round the carrying handle, dark with grease
    if wrap.any():
        k = wrap; g = noise(p[k] * (1, 1, 1), 900, 5) * .5 + noise(p[k], 260, 6) * .5; c[k] = np.array((74.0, 60.0, 44.0)) * (.55 + .75 * g)[:, None] * (.45 + .55 * AO[k])[:, None]
        if S is not None: S["light"][k] = (.09 * AO[k])[:, None]; S["gloss"][k] = SM.gloss_of(.72); deep(k, .22 * (1 - g))
    for w_, tone, grain, sc in ((is_("wood_butt") & ~neck, (.96, .60, .44), 0, 17), (is_("wood_grip"), (.92, .56, .42), 1, 17)):
        if w_.any():
            P, Q, a, e = p[w_], n[w_], AO[w_], d[w_]; P2, Q2 = (P[:, [0, 2, 1]], Q[:, [0, 2, 1]]) if grain else (P, Q)
            B = P2 + np.stack([noise(P2, 24, 60 + i) - .5 for i in range(3)], -1) * (.016, .016, .05)
            s = SF.walnut(B, Q2, a, e, noise, (0, .22, .97), (0, .10), sc, .9) * tone
            told, cut = None if S is None else {}, 0.0
            if grain:                                                          # grooves across the grip's sides, down to the rear, not at its rims
                zz, yy = z[w_], y[w_]; f = np.array([(float(GF(v)), float(GR(v))) for v in np.linspace(100, 143, 44)]); r_ = np.array([A((196, v))[1] for v in np.linspace(100, 143, 44)])[::-1]
                F_, R_ = np.interp(yy, r_, f[::-1, 0]), np.interp(yy, r_, f[::-1, 1]); side_ = (np.abs(Q[:, 0]) > .55) & (zz < F_ - 4.5) & (zz > R_ + 4.5) & (yy > r_[0] + 6) & (yy < r_[-1] - 8)
                g = ((zz * .45 + yy * .9) / 2.1) % 1; s *= np.where(side_ & (g < .36), .5 if fpv else .72, 1.0)[:, None]; cut = .32 * side_ * SF.ss(.24, .04, np.abs(g - .18))
            c[w_] = np.clip(WD.worn(s, "zb26", not fpv, GAIN[not fpv], P, Q, a, e, noise, 40, steel=p[metal][::9], hands=np.zeros(len(P)) + .25, used=.7, keep=told), 0, 235)
            if S is not None:                                                  # oiled: dull where it is dirty or worn through; pores along the grain, dents and scratches
                pore = SF.ss(.62, .80, noise(P2 * (1, 1, .05), 1500, 47))
                S["light"][w_] = (.14 * (.75 + .5 * told["cloud"]) * (1 - .45 * told["dirty"]) * (1 - .5 * told["bare"]) * (1 - .5 * pore) * a ** .8)[:, None]
                S["gloss"][w_] = SM.gloss_of(.50 + .18 * (told["cloud"] - .5) + .14 * told["bare"] + .10 * told["dirty"]); deep(w_, cut + .02 * pore + .05 * told["scratched"] + .10 * told["dented"])
    c[dark] = (12, 12, 13)
    return np.clip(c, 0, 255)


def script():
    P = Script()
    tube_(P); receiver(P); cover(P); front(P); bipod(P); frame(P); butt(P); sights(P); cocking(P); magazine(P); rounds(P); charger(P)
    return P.text()


def build(level):
    import sculta as SC
    return [Part(n, v, f) for n, v, f in SC.load(str(_HERE / "work" / ("%s%s.glb" % (TAG, "" if level < 0 else "_lod%d" % level))))]
