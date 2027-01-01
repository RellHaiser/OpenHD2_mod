"""revolver.py : Enfield No.2 Mk I, .38, with the spurred hammer, like the game's own. Made new 2026-12-27.
Drawn in the pixels of Commons "Enfield No. 2 Mk 1 1938.jpg" (right side) on the 1279 x 859 screen; details and widths from "Revolver, Enfield No. 2 - Museon Den Haag ... 01 / 02" and
"Enfield no2 MkI * 1932". 0.305 mm a pixel = 1.25 x life: the game's revolver and the hand round it are that large, and latch, cylinder and butt then stand where the clips have them.
Millimetres, x right, y up, z forward. The hinge lies 7 mm from the game's: clips.py moves it in our copy of the clips."""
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
import outline as O
import shapes as SH
from cast import Script, across, along, at, circ, tube, turn_x, turn_z
from outline import body, bar, disc, hole, joined, pts, smooth, soft, strap

WEIGHTED = True
UVANGLE = 66
UVMARGIN = 0.0016
UVPACK = "ADD"
WORLD_LODS = 4
ALONE = [("cyl", "star")]                                                # it turns: the frame's shadow would turn with it
FLAT = ()
FLATCOL = (12, 12, 13)
TEXEL = {"latch": 1.5, "hammer": 1.3, "fsight": .9, "round": .8, "loader": .5, "cyl": 1.0}
GAIN = (1.0, 1.0)

K = .305
CX, CY = 565, 223                                                       # the cylinder's middle in the photo ...
CZ, CH = 50.16, 51.09                                                   # ... and where the clips have it
Z = lambda px: CZ + (px - CX) * K
Y = lambda py: CH + (CY - py) * K
G = lambda q: (Z(q[0]), Y(q[1] + max(0.0, q[0] - 700) * .0147))         # the photo shows the barrel rising a little
O.setup(G, Z, Y)
AX = Y(186)                                                             # the bore
PITCH = AX - CH                                                         # chambers round the cylinder's axis
R = 70 * K                                                              # the cylinder
HINGE, LATCH, HAMMER, TRIGGER = (674, 298), (465, 197), (407, 249), (530, 340)
SHIFT = 150.0                                                           # the rounds are baked beside the gun, not in the dark of the chambers
LOAD = (113.3, 49.7, -474.5)                                            # the speed loader's place in the clips' first picture


def _place(p, n):
    p = np.array(p, float)
    p[:, 0] -= np.where((p[:, 0] > .10) & (p[:, 2] > -.2), SHIFT * 1e-3, 0.0)
    return p, np.array(n, float)


FRAMES = {"fpv": (_place, {"fpv_weapon": None, "gunpoint": ["bar", "fsight", "blade", "cam", "bscrew", "tongue"], "barrel": ["cyl", "star"], "safety": ["latch", "thumb", "lscrew"], "hammer": ["hammer", "spur"],
                           "cock": ["trigger"], "ammo": ["round"], "speedloader": ["loader"]}),
          "world": (_place, {"w_enfield": None})}

W, WF = 10.2, 9.0                                                       # half as wide: barrel with its lug, frame

TAIL = [(Z(400), WF), (Z(330), 7.6), (Z(262), 6.6)]                      # the frame gets slimmer towards the back, where the thumb's root crosses it (the hand goes before the photo)

LUG = [(484, 131), (535, 131), (553, 138), (570, 140), (658, 140), (670, 146), (684, 157), (700, 164), (722, 168.5), (760, 170), (812, 172), (812, 197), (792, 199.5), (778, 206), (765, 219), (753, 236), (742, 254), (730, 280), (720, 309), (712, 314),
       (700, 312), (700, 262), (706, 252), (709, 238), (708, 222), (700, 220), (652, 215), (648, 205), (639, 200), (632, 188), (632, 173), (640, 162), (652, 156), (652, 153), (497, 153), (491, 147), (484, 147)]
CAM = [(632, 246), (697, 230), (698, 250), (691, 256), (676, 258), (662, 263), (652, 272), (645, 288), (632, 289)]
FRAME = [(268, 254), (274, 248), (330, 248), (362, 248), (386, 242), (406, 232), (420, 222), (428, 216), (486, 216), (490, 292), (497, 304), (632, 304), (632, 290), (643, 289), (650, 272), (661, 265), (674, 262), (691, 266), (704, 279),
         (710, 298), (707, 315), (698, 329), (684, 337), (668, 341), (655, 347), (645, 355), (641, 364), (631, 364), (613, 349), (594, 341), (570, 337), (545, 336), (520, 340), (495, 349), (472, 361), (456, 377), (449, 392), (447, 401), (438, 401), (433, 393),
         (424, 384), (408, 375), (390, 372), (374, 383), (354, 405), (336, 431), (316, 466), (302, 500), (294, 540), (294, 600), (294, 638), (100, 638), (95, 628), (104, 604), (118, 570), (133, 530), (148, 495), (163, 465), (183, 430), (203, 395),
         (225, 365), (240, 345), (255, 325), (264, 309), (268, 292), (267, 270)]
GRIP = [(271, 305), (262, 317), (250, 333), (236, 346), (221, 366), (199, 396), (179, 431), (159, 466), (144, 496), (129, 531), (114, 571), (101, 606), (90, 636), (78, 672), (290, 672), (288, 632), (287, 600), (285, 560), (286, 530), (290, 501),
        (298, 475), (310, 450), (325, 426), (340, 406), (353, 387), (363, 369), (367, 350), (363, 331), (352, 312), (335, 298), (315, 291), (296, 291), (282, 296)]
GUARD = [(446, 398), (445, 420), (453, 443), (470, 461), (496, 473), (527, 478), (560, 475), (588, 466), (611, 449), (626, 428), (634, 404), (635, 382), (633, 360)]
TRIG = [(484, 361), (506, 330), (540, 326), (556, 338), (560, 346), (546, 359), (533, 372), (525, 388), (522, 405), (524, 425), (532, 443), (545, 457), (549, 463), (544, 466), (531, 458), (518, 441), (509, 421), (505, 401), (507, 386), (512, 377), (500, 371)]
HAMR = [(396, 170), (410, 164), (421, 157), (430, 147), (436, 141), (439, 149), (439, 163), (450, 167), (455, 176), (454, 200), (446, 225), (436, 250), (424, 264), (404, 266), (395, 255), (397, 238), (404, 222), (402, 208), (397, 199), (386, 191), (380, 176)]
SPUR = [(343, 159), (349, 154), (360, 153), (372, 157), (384, 164), (398, 168), (412, 164), (408, 200), (397, 198), (388, 192), (374, 182), (358, 170), (345, 163)]
LATCHP = [(455, 127), (461, 117), (470, 113.5), (479, 118), (483, 128), (483, 185), (481, 199), (471, 206), (465, 213), (460, 220), (454, 219), (452, 213), (455, 190)]
THUMB = [(476, 186), (478, 202), (466, 210), (450, 224), (434, 240), (418, 253), (400, 262), (390, 262), (387, 256), (396, 251), (411, 243), (424, 230), (438, 213), (452, 196), (462, 185)]
SIGHTB = [(1010, 150), (1010, 143), (1034, 141), (1048, 135), (1058, 127), (1064, 120.5), (1143, 120.5), (1148, 126), (1149, 150)]
BLADE = [(1063, 123), (1062, 105), (1067, 101), (1110, 102), (1130, 105), (1140, 111), (1145, 120), (1145, 123)]
RIB = [(0.0, -10.2), (4.7, -10.2), (W, -4.7), (W, 4.7), (5.2, 9.5), (4.1, 10.5), (3.8, 11.4), (3.8, 12.4), (3.3, 12.8), (0.0, 12.8)]


def ring(P, name, k, n, r, r0):
    """Swivel ring under the butt, turned a quarter to the side."""
    y, z = Y(692), Z(199)
    P.part(name, tube([(r * math.cos(a) * .95, y + r * 1.12 * math.sin(a), z + r * math.cos(a) * .34) for a in (2 * math.pi * j / k for j in range(k + 1))], r0, n))


def rounds(P, x, y, z0, n, m):
    """Six .380 rounds, bases at z0."""
    for j in range(6):
        a = math.radians(90 + 60 * j)
        u, v = x + PITCH * math.cos(a), y + PITCH * math.sin(a)
        c = [(0, 5.1), (.3, 5.5), (1.3, 5.5), (1.6, 4.7), (2.2, 4.7), (2.7, 5.1), (24.5, 5.05)] if m else [(0, 5.4), (1.4, 5.4), (1.5, 5.05), (24.5, 5.05)]
        P.part("round", turn_z([(z0 + a_, b_) for a_, b_ in c], n, u, v))
        P.part("round", turn_z([(z0 + 24.3, 4.75)] + [(z0 + 24.3 + 13.2 * t, 4.75 * math.sqrt(max(.03, 1 - t ** 2.2))) for t in ((.25, .5, .7, .85, .95, 1.0) if m else (.5, .85, 1.0))], n, u, v))


def cylinder(P, n, nf, holes=True):
    a, b = Z(500), Z(631)
    fl = []
    for j in range(6):
        t = math.radians(60 * j)
        r, d = 8.5, 2.7
        q = [(Z(533) + (Z(562) - Z(533)) * u, 5.7 + (r - 5.7) * math.sin(u * math.pi / 2)) for u in ((0, .12, .3, .55, .8, 1.0) if n > 40 else (0, 1.0))] + [(b + 2.0, r)]
        c = R - d + r
        fl.append(turn_z(q, nf, c * math.cos(t), CH + c * math.sin(t)))
    cuts = list(fl)
    if holes:
        for j in range(6):
            t = math.radians(90 + 60 * j)
            cuts.append(turn_z([(a - 2, 5.35), (b + 2, 5.35)], 24, PITCH * math.cos(t), CH + PITCH * math.sin(t)))
            t += math.radians(3)
            cuts.append("box(5.2,5.4,3.2) | rot(%.2f,0,0)" % math.degrees(t) + at((R + .7) * math.cos(t), CH + (R + .7) * math.sin(t), Z(523)))
        cuts.append(turn_z([(b - 1.4, 4.6), (b + 2, 4.6)], 24, 0.0, CH))
    P.part("cyl", turn_z([(a, R - .7), (a + .7, R), (b - 1.5, R), (b, R - 1.5)] if n > 20 else [(a, R), (b, R - .6)], n, 0.0, CH), *cuts)


def script():
    P = Script()
    # ---- barrel, strap over the cylinder, lug: one piece
    kn = across([(-40, circ(*G(HINGE), 37.5 * K, 64)), (40, circ(*G(HINGE), 37.5 * K, 64))])
    P.part("bar", body(soft(LUG, .5, 2, 3), -W, W, .7, 2), kn, turn_z([(Z(800), 5.0), (Z(628), 5.0)][::-1], 32, 0.0, AX))
    P.part("bar", along([(Z(655), O.both([(x * .985, y + AX) for x, y in RIB])), (Z(1154), O.both([(x, y + AX) for x, y in RIB])), (Z(1156.5), O.both([(x * .93, AX + y * .93) for x, y in RIB]))]),
           turn_z([(Z(1100), 4.9), (Z(1153.5), 4.9), (Z(1158), 6.0)], 36, 0.0, AX))
    P.part("fsight", body(soft(SIGHTB, .5, 2, 3), -3.5, 3.5, .4))
    P.part("blade", body(soft(BLADE, .5, 2, 3), -1.6, 1.6, .35))
    P.part("tongue", body(circ(*G(HINGE), 34 * K, 30), -5.3, 5.3, .5))
    P.part("tongue", body(pts([(636, 212), (712, 218), (724, 300), (700, 318), (690, 262), (650, 268), (636, 286)], .8, 2), -6.6, 6.6, .4), across([(-40, circ(*G(HINGE), 36 * K, 32)), (-5.3, circ(*G(HINGE), 36 * K, 32))]), across([(5.3, circ(*G(HINGE), 36 * K, 32)), (40, circ(*G(HINGE), 36 * K, 32))]))
    P.part("tongue", turn_z([(Z(629), 3.6), (Z(640), 3.6), (Z(655), 2.8)], 24, 0.0, CH))
    P.part("cam", body(soft(CAM, .5, 2, 3), -W + .5, W - .5, .5))
    for s in (-1, 1):
        disc(P, "bscrew", (683, 245), 9 * K, s * (W - 1.5), s * (W - .1), .2, 20, 50 * s)
        disc(P, "bscrew", (743, 228 - 0.6), 4.2 * K, s * (W - .8), s * (W + .25), .2, 16)
    disc(P, "bscrew", (1106, 128), 6 * K, 2.6, 3.95, .15, 20, 20); disc(P, "bscrew", (1106, 128), 6 * K, -2.6, -3.95, .15, 20)
    # ---- cylinder, star, rounds
    cylinder(P, 72, 32)
    P.part("star", turn_z([(Z(494.5), 3.4), (Z(496.5), 3.6), (Z(496.6), 6.2), (Z(501), 6.2)], 24, 0.0, CH))
    rounds(P, SHIFT, CH, Z(495.2), 14, 1)
    # ---- frame
    slot = "box(60.0,8.6,60.0)" + at(0.0, Y(262) + 30.0, Z(424))
    ears = across([(-5.7, circ(*G(HINGE), 41 * K, 48)), (5.7, circ(*G(HINGE), 41 * K, 48))])
    tail = [CA.vertical([(Y(384), t), (Y(240), t)]) for t in ([(s * 14.0, TAIL[0][0]), (s * (WF + .4), TAIL[0][0]), (s * TAIL[1][1], TAIL[1][0]), (s * TAIL[2][1], TAIL[2][0]), (s * TAIL[2][1], TAIL[2][0] - 12), (s * 14.0, TAIL[2][0] - 12)] for s in (-1, 1))]
    P.part("frame", body(soft(FRAME, .7, 2, 3), -WF, WF, .9, 3), *tail, "box(24.0,8.6,40.0)" + at(0.0, Y(262) + 20.0, Z(428)), ears,
           hole([(380, 372), (374, 383), (354, 405), (336, 431), (316, 466), (302, 500), (294, 540), (294, 642), (60, 642), (60, 306), (258, 306), (290, 290), (330, 292), (360, 320), (372, 350)], 6.2, 40), hole([(380, 372), (374, 383), (354, 405), (336, 431), (316, 466), (302, 500), (294, 540), (294, 642), (60, 642), (60, 306), (258, 306), (290, 290), (330, 292), (360, 320), (372, 350)], -40, -6.2))
    P.part("shield", turn_z([(Z(484), R - 1.4), (Z(486), R - .6), (Z(492.5), R - .6), (Z(494), R - 1.2)], 72, 0.0, CH), hole([(470, 60), (510, 60), (510, 154), (470, 154)]), "box(60.0,3.0,3.0)" + at(0.0, AX, Z(490)))
    P.part("shield", body(pts([(458, 170), (464, 158), (487, 156), (487, 240), (458, 240)], .6, 2), -8.6, 8.6, .4), "box(40.0,8.4,60.0)" + at(0.0, Y(150) - 10.0, Z(452) - 14.0))
    for s in (-1, 1):                                                   # its flare towards the frame
        P.part("shield", body(pts([(468, 226), (486, 216), (486, 292), (478, 284), (470, 262)], .8, 2), *sorted((s * (WF - 1.0), s * (WF + 3.2))), .9, 2))
    P.part("guard", strap(GUARD, 2.1, 5.2))
    P.part("spring", tube([(11.0, Y(a[1]), Z(a[0])) for a in ((481, 206), (481.5, 232), (482, 260), (479.5, 268), (476, 262), (473.5, 242), (468, 221))], .85, 10))
    for s in (-1, 1):
        disc(P, "screw", HINGE, 13 * K, s * (WF - 1.6), s * (WF + .25), .3, 22, -60 * s)
        disc(P, "screw", (638, 335), (13 if s > 0 else 8) * K, s * (WF - 1.6), s * (WF + .9), .5, 22, -60 * s)
    disc(P, "screw", (598, 322), 8 * K, -WF + 1.6, -WF - .2, .2, 24, 40); disc(P, "screw", (450, 336), 9 * K, -WF + 1.6, -WF - .2, .2, 24, -30); disc(P, "screw", (290, 282), 4.5 * K, 5.0, 7.15, .1, 16)
    # ---- grip
    g = soft(GRIP, GR, 3, 2)
    for s in (-1, 1):
        gw = GW if s > 0 else GWL
        dish = across(sorted([(s * (gw - 3.2), circ(*G((217, 466)), 15 * K, 32)), (s * 22, circ(*G((217, 466)), 17 * K, 32))]))
        P.part("grip", body(g, 6.0, GW, GB, GM, .3) if s > 0 else body(g, -GWL, -6.0, .3, GM, GB), dish, hole([(50, 640), (320, 640), (320, 700), (50, 700)]))
        disc(P, "gscrew", (217, 466), 11 * K, s * (gw - 6.0), s * (gw - 2.4), .5, 28, 35 * s)
    P.part("loop", CA.turn_y([(Y(664), 2.4), (Y(661), 3.9), (Y(650), 4.3), (Y(643), 3.6), (Y(637), 3.6)], 24, 0.0, Z(199)))
    ring(P, "loop", 22, 8, 25 * K, 1.35)
    # ---- latch with the rear sight, thumb piece on the left
    top = Y(113.5)
    P.part("latch", body(soft(LATCHP, .5, 2, 3), -12.6, 12.6, .8, 2), "box(60.0,18.0,60.0)" + at(0.0, Y(150) - 30.0, Z(468)), "box(40.0,2.6,4.4)" + at(0.0, top, Z(468)))
    P.part("thumb", body(soft(THUMB, .6, 2, 3), -14.6, -12.0, .8, 2))
    for s in (-1, 1):
        disc(P, "lscrew", LATCH, 6.6 * K, s * 11.5, s * (13.0 if s > 0 else 15.0), .3, 22, 20 * s)
    # ---- hammer, trigger
    P.part("hammer", body(soft(HAMR, .5, 2, 3), -3.9, 3.9, .5))
    P.part("spur", body(soft(SPUR, .5, 2, 3), -5.4, 5.4, 1.0, 2), *[across([(-20, circ(*G((x, y)), 1.2 * K, 6)), (20, circ(*G((x, y)), 1.2 * K, 6))]) for x, y in ((351, 153.3), (355.5, 152.4), (360, 152.4), (364.5, 153.6), (369, 155.2), (373.5, 157.4), (378, 160))])
    P.part("trigger", body(soft(TRIG, .6, 2, 3), -3.7, 3.7, .6))
    # ---- speed loader: disc with six seats and a knob
    x, y, z = LOAD
    P.part("loader", turn_z([(z - 3, 15.5), (z - 2, 17.4), (z + 6, 17.4), (z + 7, 16.6)], 36, x, y), *[turn_z([(z + 4.2, 5.8), (z + 9, 5.8)], 14, x + PITCH * math.cos(math.radians(90 + 60 * j)), y + PITCH * math.sin(math.radians(90 + 60 * j))) for j in range(6)])
    P.part("loader", turn_z([(z - 21, 6.0), (z - 20, 7.4), (z - 13, 7.6), (z - 11, 5.0), (z - 2.5, 5.0)], 18, x, y))
    return joined(joined(P.text(), "bar"), "frame")


GM = 4
GWL = 13.6                                                              # left grip thinner: the game's thumb and fingertips lie there
GW, GB, GR = 15.8, *(float(v) for v in os.environ.get("NO2_GRIP", "6.4 4.0").split())      # grip: half as wide, rounding to the side, rounding of its corners


# --------------------------------------------------------------------------- carried model, four levels

def far(k):
    """The two far levels: few corners, picked by hand."""
    P = Script()
    b = lambda q, w, w0=None: across([(-w if w0 is None else w0, [G(u) for u in q]), (w, [G(u) for u in q])])
    P.part("bar", b([(484, 131), (660, 140), (800, 168), (800, 199), (752, 238), (718, 312), (700, 262), (708, 222), (640, 200), (640, 160), (652, 153), (484, 153)] if k == 2 else [(484, 131), (660, 140), (790, 160), (718, 312), (640, 200), (640, 153), (484, 153)], W - .1))
    rib = [(0.0, -10.2), (W, -5.5), (W, 4.7), (3.8, 12.8), (-3.8, 12.8), (-W, 4.7), (-W, -5.5)] if k == 2 else [(-W, -8.0), (W, -8.0), (4.0, 12.6), (-4.0, 12.6)]
    P.part("bar", along([(Z(655), [(x * .985, y + AX) for x, y in rib]), (Z(1155), [(x, y + AX) for x, y in rib])]))
    P.part("fsight", b([(1035, 146), (1064, 104), (1143, 110), (1149, 146)], 2.4))
    P.part("cyl", turn_z([(Z(486), R), (Z(631), R - .6)], 8 if k == 2 else 5, 0.0, CH))
    P.part("frame", b([(268, 252), (362, 248), (428, 216), (486, 216), (497, 304), (632, 304), (674, 262), (710, 298), (637, 364), (560, 337), (443, 402), (390, 372), (336, 431), (294, 540), (294, 640), (91, 640), (199, 396), (258, 308)] if k == 2 else [(268, 252), (428, 216), (497, 304), (632, 304), (700, 280), (637, 364), (443, 385), (380, 380), (294, 640), (91, 640), (258, 308)], WF))
    P.part("latch", b([(456, 214), (456, 116), (482, 116), (482, 214)], 12.4))
    P.part("grip", b([(270, 303), (199, 396), (144, 496), (93, 638.5), (287, 638.5), (286, 530), (325, 426), (366, 360), (335, 298)] if k == 2 else [(270, 303), (180, 430), (93, 638.5), (287, 638.5), (300, 480), (366, 360), (330, 298)], GW - 1.5))
    if k == 2:
        P.part("hammer", b([(400, 230), (386, 190), (350, 160), (398, 168), (436, 141), (452, 180), (440, 230)], 3.9))
        for q in ([(442, 392), (450, 392), (462, 452), (456, 458)], [(456, 458), (462, 452), (538, 472), (538, 480)], [(538, 480), (538, 472), (612, 444), (618, 450)], [(618, 450), (612, 444), (630, 360), (637, 360)]):
            P.part("guard", b(q, 5.0))
    return P.text()


def script_world(k):
    if k > 1:
        return far(k)
    P = Script()
    tol = (.75, 2.0, 5.0, 8.0)[k]
    S = lambda q, t=1.0: SH.simp([G(u) for u in q], tol * t)
    n = (16, 9, 6, 5)[k]
    b = .6 if k == 0 else 0.0
    P.part("bar", body(S(LUG), -W + .1, W - .1, b))
    rib = [(0.0, -10.2), (4.7, -10.2), (W, -4.7), (W, 4.7), (4.4, 10.0), (3.8, 12.8), (0.0, 12.8)] if k < 2 else [(0.0, -10.2), (W, -5.5), (W, 4.7), (3.8, 12.8), (0.0, 12.8)] if k < 3 else [(0.0, -9.0), (W - 1, 0.0), (0.0, 12.0)]
    P.part("bar", along([(Z(655), O.both([(x * .985, y + AX) for x, y in rib])), (Z(1155), O.both([(x, y + AX) for x, y in rib]))]), *([turn_z([(Z(1115), 4.9), (Z(1158), 5.2)], 12, 0.0, AX)] if k == 0 else []))
    if k < 3:
        P.part("fsight", body(S([(1020, 150)] + SIGHTB[2:-3] + [(1147, 120.5), (1149, 150)]), -3.5, 3.5))
        P.part("blade", body(S(BLADE), -1.6, 1.6))
    cylinder(P, 18, 6, False) if k == 0 else P.part("cyl", turn_z([(Z(500), R), (Z(631), R - .6)], (0, 11, 8, 6)[k], 0.0, CH))
    P.part("frame", body(S(FRAME), -WF, WF, 0.0))
    if k < 3:
        P.part("shield", turn_z([(Z(478), R - 3), (Z(495), R - .6)], n, 0.0, CH), *([hole([(460, 60), (510, 60), (510, 154), (460, 154)])] if k < 2 else []))
    if k == 0:
        P.part("cam", body(S(CAM), -W + .6, W - .6, 0.0))
        P.part("thumb", body(S(THUMB), -14.4, -11.0, 0.0))
    if k < 2:
        # without its stud: it hangs from the grip itself
        P.part("loop", tube([(7.2 * math.cos(a), Y(690) + 6.5 + 8.4 * math.sin(a), Z(199) + 2.4 * math.cos(a)) for a in (2 * math.pi * j / 8 for j in range(9))], 1.35, 3))
    if k < 3:
        g = SH.simp([G(u) for u in GUARD], (.5, 1.5, 3.4)[k])
        p = np.array(g, float); t = np.gradient(p, axis=0); m = np.stack([-t[:, 1], t[:, 0]], -1) / np.linalg.norm(t, axis=1)[:, None] * 1.2
        P.part("frame", across([(-5.0, [tuple(v) for v in p + m] + [tuple(v) for v in (p - m)[::-1]]), (5.0, [tuple(v) for v in p + m] + [tuple(v) for v in (p - m)[::-1]])]))
        if k < 2:
            P.part("trigger", body(S(TRIG, 1.3), -3.7, 3.7))
        P.part("hammer", body(S(HAMR, 1.3), -3.9, 3.9))
        if k < 2:
            P.part("spur", body(S(SPUR, 1.3), -5.2, 5.2))
    P.part("latch", body(S(LATCHP, 1.0) if k < 2 else [G(q) for q in ((456, 214), (456, 116), (482, 116), (482, 200))], -12.4, 12.4))
    for s in (-1, 1):
        g = S([(91, 640), (288, 640)] + [q for q in GRIP[-16:]] + [q for q in GRIP[:12] if q[1] < 630])
        P.part("grip", (across([(6.0, g), (GW - 4.6, g), (GW, SH.inset(g, 4.2))]) if s > 0 else across([(-GW, SH.inset(g, 4.2)), (-GW + 4.6, g), (-6.0, g)])) if k < 2 else body(g, *sorted((s * 6.0, s * (GW - 1.5)))))
    return joined(joined(P.text(), "bar"), "frame")


# --------------------------------------------------------------------------- paint

def paint(p, n, ids, names, AO, edge, noise):
    import sculta as SC
    import surf as SF
    import surface_maps as SM
    noise = SF.par(noise)
    show = SM.Shown(globals().get("SHOWN"))                                                            # for the normal and the specular map (tools/hand_maps.py)
    is_ = lambda *q: np.isin(ids, [names.index(s) for s in q if s in names])
    px, py = CX + (p[:, 2] * 1e3 - CZ) / K, CY + (CH - p[:, 1] * 1e3) / K
    py = py - np.maximum(0.0, px - 700) * .0147                                                       # back to the photo's pixels
    P_ = SC.load(str(_HERE / "work" / "no2.glb"))
    mk = lambda f: [type("P", (), {"v": _place(v, v)[0], "f": t})() for q, v, t in P_ if f(q)]
    wood = is_("grip")
    d = np.full(len(p), 1.0)
    d[~wood] = SF.edges(str(_HERE), mk(lambda q: q != "grip"), p[~wood], deg=24, reach=0.0014)
    d[wood] = SF.edges(str(_HERE), mk(lambda q: q == "grip"), p[wood], deg=30, reach=0.0014)
    d[is_("bar") & (np.abs(n[:, 0]) > .9) & (np.abs(px - 812) < 7) & (np.abs(py - 184) < 10)] = 1.0      # the lug ends flush in the barrel: no edge there
    ss = SF.ss
    mix = lambda a, b, k: a * (1 - k[:, None]) + b * k[:, None]
    left, right = n[:, 0] < -.6, n[:, 0] > .6
    # seen when the gun is broken open or the hammer moves, and in the dark of the bake
    AO = np.where(is_("hammer", "spur", "trigger", "star", "tongue"), np.maximum(AO, .55), AO)
    AO = np.where(is_("shield", "bar") & (np.abs(n[:, 0]) < .5) & (px < 660), np.maximum(AO, .48), AO)
    AO = np.where(is_("cyl") & (n[:, 2] < -.6), np.maximum(AO, .5), AO)
    c = np.zeros(p.shape) + np.array([58.0, 58.0, 60.0])
    c[is_("cyl", "star")] = (62, 62, 65)
    c[is_("shield", "tongue", "loop", "spring")] = (50, 50, 52)
    c[is_("hammer", "spur", "trigger", "cam", "thumb", "latch")] = (64, 64, 67)
    c[is_("screw", "bscrew", "lscrew", "gscrew")] = (62, 61, 61)
    c[is_("loader")] = (40, 40, 42)
    blank, metal = c.copy(), ~is_("grip", "round")
    c = SF.metal(c, p, n, AO, d, noise, metal, sheen=1.15, nicks=.9, wear=1.0, keep=show.kept)
    show.steel(metal, blank, .46, AO)
    turned = is_("cyl") & (np.abs(px - 513) < 9) & (AO > .4)                                          # the bolt has rubbed a ring round the cylinder
    c = mix(c, c * 1.0 + np.array([26.0, 26.0, 27.0]), np.where(turned & (np.abs(px - 524) < 3.0), .75 * noise(p, 420, 31), 0.0))
    # ---- rounds: brass, dull jacket
    k = is_("round")
    if k.any():
        z0 = Z(495.2) * 1e-3
        u = (p[k, 2] - z0) * 1e3
        b = np.where((u > 24.35)[:, None], np.array([128.0, 104.0, 92.0]), np.array([152.0, 119.0, 62.0]))
        xr = p[k, 0] - np.where(p[k, 0] > .10, SHIFT * 1e-3, 0.0)                                     # the bake gives the places as drawn: beside the gun
        seat = np.hypot(xr, p[k, 1] - CH * 1e-3) * 1e3
        a = np.arctan2(p[k, 1] - CH * 1e-3, xr)
        a = (a - math.pi / 2 + math.pi / 6) % (math.pi / 3) - math.pi / 6
        r = np.hypot(seat * np.cos(a) - PITCH, seat * np.sin(a))                                      # from the round's own middle
        prim = (n[k, 2] < -.8) & (u < .6)
        b = np.where((prim & (r < 2.3))[:, None], np.array([140.0, 92.0, 60.0]), b)
        b = np.where((prim & (np.abs(r - 2.45) < .16))[:, None], b * .35, b)
        show.brass(k, b, p, AO, noise)
        c[k] = b * (.78 + .34 * noise(p[k], 130, 3))[:, None] * (.45 + .55 * AO[k])[:, None] + (SF._studio_spec(n[k], np.full(int(k.sum()), .3)) * 58 * AO[k])[:, None]
    # ---- walnut, cut with slanting grooves, smooth along the top and the foot
    k = wood
    if k.any():
        q, a_, e_ = p[k], AO[k], d[k]
        X, Yp, side = px[k], py[k], np.abs(n[k, 0])
        W_ = SF.walnut(q, n[k], a_, e_, noise, (0, .86, .51), (0, -.02), 27, .9) * np.array([.66, .62, .62])
        t = ((X * .868 - Yp * .497) / 7.9) % 1.0
        lo = np.interp(Yp, [312, 360, 430, 500, 560, 600], [282, 246, 196, 160, 138, 122]); hi = np.interp(Yp, [312, 340, 370, 420, 500, 600], [318, 346, 338, 306, 272, 268])
        f = ss(0, 5, X - lo) * ss(0, 5, hi - X) * ss(312, 318, Yp) * ss(597, 593, Yp) * ss(.55, .8, side) * ss(19, 22, np.hypot(X - 217, Yp - 466))
        worn = ss(.46, .74, .6 * noise(q, 46, 41) + .4 * noise(q, 160, 42)) * .55
        g = np.where(t < .26, .40, np.where(t < .40, .78, np.where(t < .58, 1.34, 1.04)))
        W_ = W_ * (1 + f * (1 - worn) * (g - 1))[:, None]
        cut = .28 * f * (1 - .5 * worn) * ss(.28, .06, np.abs(t - .14))
        for y_ in (599.0, 606.0):
            cut = np.maximum(cut, .20 * ss(1.5, .5, np.abs(Yp - y_)) * ss(.5, .8, side) * ss(116, 126, X) * ss(284, 276, X))
            W_ *= (1 - .52 * ss(1.5, .5, np.abs(Yp - y_)) * ss(.5, .8, side) * ss(116, 126, X) * ss(284, 276, X))[:, None]
        steel = is_("frame", "gscrew") & (px < 400)
        W_ = SF.used_wood(W_, q, n[k], a_, e_, noise, 40, steel=p[steel][::7], hands=.75 * ss(300, 380, Yp) * ss(600, 480, Yp), used=.62, keep=show.kept)
        show.wood(k, AO, cut)
        crest = f * (t > .42) * (t < .62) * (.12 + .5 * worn)
        c[k] = np.clip(mix(W_, np.array([150.0, 108.0, 74.0]) * np.ones((len(q), 1)) * (.5 + .5 * a_)[:, None], crest * .55), 0, 235)

    # ---- marks: frame's right side, small ones by the front sight
    def mark(s, U, V, where, ratio, col, k_, font=None):
        i = where & (U > 0) & (U < 1) & (V > 0) & (V < 1)
        if i.any():
            q = SF.stamp(s, U[i], V[i], ratio, font) * k_ * np.clip(.5 + .8 * noise(p[i], 300, 60), 0, 1)
            c[i] = mix(c[i], np.array(col, float) * np.ones((int(i.sum()), 1)) * (.45 + .55 * AO[i])[:, None], q)
            show.deeper(i, .12 * q)
    fr, ink = is_("frame") & right, (18, 17, 17)
    ang, rad = np.degrees(np.arctan2(px - 421, 372 - py)), np.hypot(px - 421, py - 372)
    for j, s in enumerate("ENFIELD"):
        a0 = -30 + 10 * j
        mark(s, .5 + (ang - a0) / 9.0, .5 - (rad - 58) / 12.0, fr & (np.abs(ang - a0) < 6), .75, ink, .9)
    box = lambda a, b, t, u: ((px - a) / (b - a), (py - t) / (u - t))
    mark("\u265a", *box(402, 440, 322, 356), fr, 1.1, ink, .8, "C:/Windows/Fonts/seguisym.ttf")
    mark("N\u00ba2", *box(380, 400, 328, 340), fr, 1.6, ink, .9)
    mark("MkI", *box(443, 463, 328, 340), fr, 1.6, ink, .9)
    mark("1938", *box(408, 436, 357, 367), fr, 2.6, ink, .9)
    fs = is_("fsight") & right
    mark("P", *box(1084, 1092, 130, 142), fs, .7, (120, 120, 122), .5); mark("\u2191", *box(1112, 1121, 132, 145), fs, .7, (120, 120, 122), .5)
    mark("J 4172", *box(600, 646, 306, 317), fr, 4.0, ink, .75); mark("J 4172", *box(306, 352, 256, 267), is_("frame") & (n[:, 0] > .6), 4.0, ink, .7)
    return np.clip(c, 0, 255)


def build(level):
    import sculta as SC
    return [Part(n, v, f) for n, v, f in SC.load(str(_HERE / "work" / ("no2%s.glb" % ("" if level < 0 else "_lod%d" % level))))]
