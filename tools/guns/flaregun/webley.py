"""webley.py : Webley & Scott signal pistol No.1 Mk III, brass with walnut grips and the bell mouth. Made new 2026-12-27.
Drawn in the pixels of webley_0.jpg (right side) scaled to 1280 wide; left side from webley_2.jpg. 0.27 mm a pixel = about 1.04 x life; trigger and barrel lie
where the game's do, the hinge 7 mm from it (webley_clips.py moves it). Millimetres, x right, y up, z forward, middle at x = 0. The game's first-person model points backwards at x = +10: FRAMES turns ours the same way."""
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
from cast import Script, across, along, at, circ, tube, turn_z
from outline import body, disc, hole, joined, pts, smooth, soft, strap

WEIGHTED = True
UVANGLE = 66
UVMARGIN = 0.0016
UVPACK = "ADD"
WORLD_LODS = 4
FLAT = ()
FLATCOL = (12, 12, 13)
TEXEL = {"latch": 1.4, "hammer": 1.4, "spur": 1.4, "breech": 1.2, "round": .8, "barrel": .85}
GAIN = (0.85, 0.79)

K, X0, Y0 = .27, 460, 193                                               # trigger, barrel's axis
Z = lambda px: 9.6 + (px - X0) * K
Y = lambda py: 79.0 + (Y0 - py) * K
G = lambda q: (Z(q[0]), Y(q[1]))
O.setup(G, Z, Y)
AX = Y(193)
HINGE, LATCH, HAMMER, TRIGGER = (676, 295), (465, 214), (412, 319), (498, 315)
CART = (0.0, AX, Z(500) + 29.0)                                         # middle of the cartridge
SHIFT = 150.0                                                           # it is baked beside the gun


def _turn(p, n):
    p, n = np.array(p, float), np.array(n, float)
    p[:, 0] -= np.where(p[:, 0] > .10, SHIFT * 1e-3, 0.0)
    return p * [-1, 1, -1] + [.010, 0, 0], n * [-1, 1, -1]


FRAMES = {"fpv": (_turn, {"fpv_weapon": None, "gunbarrel": ["barrel", "lug", "extr"], "cock": ["trigger"], "gunlock": ["latch", "thumb", "lscrew"], "hammer": ["hammer", "spur"], "magazine": ["round"]}),
          "world": (lambda p, n: (np.array(p, float) - [.010, 0, 0], np.array(n, float)), {"w_flare": None})}

WF, GWL, GWR = 10.6, 12.4, 13.4                                         # half as wide: frame, left and right grip
m = lambda px: px * K
GB = float(os.environ.get("WEB_GB", 5.6))                                # rounding of the grips
BAR = [(498, 70.5), (499.5, 71.5), (600, 70), (727, 67.6), (728.5, 66.5), (729, 62.6), (828, 62.2), (828.6, 66.4), (830, 67.6), (838, 67.4), (842, 66), (1036, 65.4), (1044, 67), (1052, 71.5), (1059, 78.5), (1065, 86.5), (1070, 92), (1074, 94), (1078, 93.6), (1080, 91.5)]
BORE = [(495, 49.6), (504.5, 49.6), (505, 45.6), (700, 45.4), (740, 44.6), (828, 44.6), (836, 56), (1034, 56.5), (1044, 59), (1054, 66), (1062, 75), (1069, 84), (1075, 89), (1081, 91)]
FRAME = [(292, 268), (302, 261), (331, 248), (371, 234), (401, 221), (426, 199), (446, 172), (456, 156), (463, 146), (478, 146), (494, 160), (496, 264), (668, 264), (687, 269), (700, 281), (706, 299), (705, 317), (697, 333), (683, 345), (664, 349),
         (600, 348), (540, 350), (490, 354), (440, 362), (402, 371), (372, 380), (344, 386), (340, 378), (352, 360), (363, 333), (365, 312), (360, 293), (349, 279), (333, 271), (313, 267)]
STRAP = [(291, 266), (264, 281), (236, 302), (209, 331), (185, 364), (165, 400), (151, 436), (142, 471), (137, 505), (138, 545), (145, 580), (160, 606), (181, 626), (206, 638), (236, 643), (259, 639), (279, 629), (291, 613), (299, 590), (299, 560), (292, 535),
         (289, 505), (291, 475), (300, 448), (314, 426), (331, 409), (350, 400), (370, 392), (400, 340), (360, 270)]
GRIP = [(292, 270), (314, 268), (335, 273), (350, 282), (361, 297), (365, 316), (362, 335), (355, 352), (348, 367), (341, 381), (332, 393), (319, 405), (303, 421), (290, 445), (282, 472), (278, 500), (279, 525), (284, 550), (289, 575), (290, 598), (284, 615),
        (268, 629), (245, 638), (220, 638), (192, 629), (168, 609), (151, 582), (142, 549), (139, 514), (142, 480), (151, 440), (166, 400), (187, 362), (213, 328), (241, 299), (268, 281)]
PLATE = [(340, 399), (350, 384), (380, 374), (420, 364), (480, 353), (540, 348), (600, 346), (651, 347), (656, 357), (652, 363), (600, 364), (560, 362), (500, 367), (450, 372), (425, 378), (405, 390), (380, 398)]
GUARD = [(388, 372), (394, 390), (399, 408), (402, 430), (408, 450), (420, 466), (440, 477), (466, 482), (500, 481), (535, 473), (565, 459), (585, 440), (594, 417), (592, 395), (583, 377), (572, 364), (562, 352)]
TRIG = [(458, 356), (480, 322), (498, 305), (512, 315), (510, 366), (492, 373), (475, 385), (464, 402), (460, 420), (461, 437), (467, 452), (478, 463), (490, 470), (485, 476), (471, 472), (456, 460), (447, 442), (444, 422), (447, 402), (456, 383), (462, 371)]
HAMR = [(404, 164), (414, 152), (424, 134), (434, 117), (442, 110), (448, 112), (449.5, 126), (450, 164), (446, 190), (436, 232), (428, 280), (424, 326), (412, 334), (400, 326), (393, 296), (380, 270), (352, 256), (336, 247), (346, 236), (366, 223), (390, 212),
        (398, 201), (396, 186)]
SPUR = [(318, 165), (321, 155), (331, 145), (346, 140), (359, 143), (371, 152), (386, 160), (402, 161), (414, 156), (410, 204), (397, 200), (384, 188), (364, 177), (340, 169), (323, 168)]


def arch(r0, r1, a0, a1, n):
    """Ring sector round the barrel's axis, degrees from the right side."""
    A = [math.radians(a0 + (a1 - a0) * j / n) for j in range(n + 1)]
    return [(r1 * math.cos(a), AX + r1 * math.sin(a)) for a in A] + [(r0 * math.cos(a), AX + r0 * math.sin(a)) for a in A[::-1]]


def latch(P, n, fine):
    r0, r1 = m(72.4), m(83.5)
    q, i = arch(r0, r1, -14, 194, n), arch(r0 + .5, r1 - .7, -13, 193, n)
    P.part("latch", along([(Z(471), i), (Z(471) + .7, q), (Z(500) - .5, q), (Z(500), i)] if fine else [(Z(471), q), (Z(500), q)]))
    for s in (-1, 1):
        P.part("latch", across(sorted([(s * (r0 - 1.2), circ(*G(LATCH), m(17), 32 if fine else 10)), (s * (r1 - .9), circ(*G(LATCH), m(17), 32 if fine else 10))] + ([(s * (r1 - .3), circ(*G(LATCH), m(15), 32))] if fine else []))))


def script():
    P = Script()
    P.part("barrel", turn_z([(Z(a), m(r)) for a, r in BAR], 64, 0.0, AX), turn_z([(Z(a), m(r)) for a, r in BORE], 40, 0.0, AX))
    P.part("lug", body(pts([(560, 240), (729, 240), (729, 297), (724, 300), (700, 300), (690, 312), (664, 316), (650, 300), (600, 290), (570, 276)], .8, 3), -6.0, 6.0, .5))
    P.part("extr", body(pts([(503, 258), (560, 258), (560, 272), (503, 272)], .6, 2), -4.4, 4.4, .4))
    # ---- frame: side plates with a slot for the barrel's foot, round breech behind the barrel
    slot = across([(-6.4, [G(u) for u in ((548, 230), (740, 230), (740, 338), (655, 338), (560, 296))]), (6.4, [G(u) for u in ((548, 230), (740, 230), (740, 338), (655, 338), (560, 296))])])
    hs = across([(-4.2, [G(u) for u in ((300, 90), (470, 90), (470, 150), (452, 200), (440, 338), (388, 338), (374, 280), (330, 262))]), (4.2, [G(u) for u in ((300, 90), (470, 90), (470, 150), (452, 200), (440, 338), (388, 338), (374, 280), (330, 262))])])
    P.part("frame", body(soft(FRAME, .6, 2, 3), -WF, WF, .9, 3), slot, hs, hole([(449, 350), (516, 350), (516, 400), (449, 400)], -4.0, 4.0))
    P.part("breech", turn_z([(Z(462), m(52)), (Z(471), m(64)), (Z(480), m(69.5)), (Z(495), m(70.4)), (Z(496.6), m(69.4))], 72, 0.0, AX), hs, turn_z([(Z(493), 2.0), (Z(499), 2.0)], 16, 0.0, AX), hole([(440, 262), (520, 262), (520, 330), (440, 330)]))
    P.part("strap", body(soft(STRAP, .8, 2, 2), -5.6, 5.6, .8, 2))
    P.part("plate", body(soft(PLATE, .5, 2, 3), -7.0, 7.0, .35), hole([(449, 340), (516, 340), (516, 400), (449, 400)], -4.0, 4.0))
    P.part("guard", strap(GUARD, 2.7, 4.6))
    # ---- grips
    g = soft(GRIP, 3.0, 3, 2, 60)
    for s in (-1, 1):
        w = GWR if s > 0 else GWL
        P.part("grip", body(g, 5.7, w, GB, 5, .2) if s > 0 else body(g, -w, -5.7, .2, 5, GB), across(sorted([(s * (w - 2.0), circ(*G((201, 437)), m(14.4), 32)), (s * 22, circ(*G((201, 437)), m(14.4), 32))])))
        P.part("washer", across(sorted([(s * (w - 4), circ(*G((201, 437)), m(14), 32)), (s * (w - .3), circ(*G((201, 437)), m(14), 32)), (s * (w + .1), circ(*G((201, 437)), m(12.6), 32))])), across(sorted([(s * (w - 2.0), circ(*G((201, 437)), m(6.5), 20)), (s * 24, circ(*G((201, 437)), m(6.5), 20))])))
        disc(P, "screw", (201, 437), m(6.2), s * (w - 5), s * (w - .9), .2, 18, 30 * s)
    P.part("loop", CA.turn_y([(Y(652), 1.6), (Y(650), 2.5), (Y(643), 2.7), (Y(638), 2.7)], 20, 0.0, Z(238)))
    P.part("loop", tube([(5.6 * math.cos(a), Y(667) + 5.6 * math.sin(a), Z(238)) for a in (2 * math.pi * j / 24 for j in range(25))], 1.15, 8))
    # ---- pins, screws, spring on the right, thumb lever on the left
    for q, r in (((676, 295), 9), ((498, 315), 7.2), ((412, 319), 5.8)):
        for s in (-1, 1):
            disc(P, "pin", q, m(r), s * (WF - 1.2), s * (WF + .2), .15, 18, 25 * s if r > 8 and s < 0 else None)
    disc(P, "screw", (460, 252), m(13), WF - 1.2, WF + 2.6, .5, 28, -62)
    P.part("spring", body(soft([(392, 285), (402, 279), (440, 244), (452, 236), (468, 234), (470, 240), (456, 249), (444, 259), (408, 298), (399, 302), (391, 297)], .4, 2, 3), WF - .4, WF + 2.0, .4), hole([(408, 285), (446, 251), (449, 255), (412, 291)], WF + .4, 40)); disc(P, "screw", (398, 291), m(4), WF + 1.0, WF + 2.4, .2, 14)
    latch(P, 44, True)
    for s in (-1, 1):
        disc(P, "lscrew", LATCH, m(6.4), s * (m(83.5) - 1.6), s * (m(83.5) + .15), .2, 18, 40 * s)
    th = [(478, 208), (480, 222), (470, 230), (452, 240), (430, 256), (412, 270), (404, 282), (392, 286), (384, 279), (388, 268), (402, 258), (424, 240), (444, 224), (454, 210), (464, 202)]
    P.part("thumb", body(soft(th, .6, 2, 3), -m(83.5) - 2.2, -m(83.5) + .6, .7, 2))
    # ---- hammer, trigger
    P.part("hammer", body(soft(HAMR, .5, 2, 3), -3.8, 3.8, .5)); P.part("spur", body(soft(SPUR, .5, 2, 3), -5.2, 5.2, .9, 2), *[across([(-20, circ(*G(u), m(1.3), 6)), (20, circ(*G(u), m(1.3), 6))]) for u in ((330, 145.5), (336, 142.5), (342.5, 140.6), (349, 140.4), (355.5, 141.8), (361.5, 145))])
    P.part("trigger", body(soft(TRIG, .5, 2, 3), -3.6, 3.6, .7, 2))
    # ---- cartridge: brass base, paper case, closed with a wad
    z = CART[2] - 29.0
    P.part("round", turn_z([(z - .1, 12.4), (z + .3, 13.1), (z + 1.5, 13.1), (z + 1.8, 12.1), (z + 12.0, 12.1), (z + 12.3, 11.9), (z + 56.0, 11.85), (z + 58.0, 11.1), (z + 58.4, 10.0)], 48, SHIFT, AX), turn_z([(z - 2, 3.0), (z + .35, 3.0)], 24, SHIFT, AX))
    P.part("round", turn_z([(z + .1, 2.8), (z + 2.0, 2.8)], 20, SHIFT, AX))
    return joined(P.text(), "frame")


# --------------------------------------------------------------------------- carried model, four levels

def far(k):
    """The two far levels: few corners, picked by hand."""
    P = Script()
    b = lambda q, w: across([(-w, [G(u) for u in q]), (w, [G(u) for u in q])])
    P.part("barrel", turn_z([(Z(a), m(r)) for a, r in ([(466, 66), (498, 71), (1036, 65.4), (1074, 94), (1080, 88)] if k == 2 else [(466, 69), (1040, 65), (1078, 90)])], 9 if k == 2 else 6, 0.0, AX))
    P.part("frame", b([(292, 268), (371, 234), (440, 190), (500, 250), (668, 262), (706, 300), (697, 333), (650, 350), (490, 354), (344, 386), (364, 312), (340, 275)] if k == 2 else [(292, 268), (440, 195), (690, 262), (706, 310), (650, 350), (344, 386)], WF))
    P.part("grip", b([(292, 268), (340, 276), (364, 312), (340, 384), (290, 445), (280, 510), (298, 590), (240, 641), (165, 608), (138, 520), (165, 400), (220, 318)] if k == 2 else [(292, 268), (364, 312), (285, 460), (298, 590), (225, 640), (145, 575), (165, 400)], 13.0))
    if k == 2:
        P.part("latch", along([(Z(471), arch(m(71), m(83.5), -14, 194, 5)), (Z(496), arch(m(71), m(83.5), -14, 194, 5))]))
        P.part("hammer", b([(410, 230), (396, 196), (320, 164), (346, 141), (402, 160), (442, 110), (450, 165), (436, 230)], 3.9))
        for q in ([(393, 380), (404, 380), (414, 452), (404, 458)], [(404, 458), (414, 452), (466, 476), (466, 487)], [(466, 487), (466, 476), (585, 434), (594, 446)], [(594, 446), (585, 434), (574, 360), (590, 360)]):
            P.part("guard", b(q, 4.6))
    return P.text()


def script_world(k):
    if k > 1:
        return far(k)
    P = Script()
    tol = (.7, 2.0, 4.5, 8.0)[k]
    S = lambda q, t=1.0: SH.simp([G(u) for u in q], tol * t)
    n = (24, 14, 9, 6)[k]
    bar = [(498, 71), (728, 67.4), (729, 62.4), (829, 62.4), (830, 67.4), (1036, 65.4), (1052, 72), (1064, 86), (1074, 94), (1080, 91.5)] if k < 2 else [(498, 71), (1036, 65.4), (1074, 94), (1080, 91)]
    P.part("barrel", turn_z([(Z(a), m(r)) for a, r in bar], n, 0.0, AX), *([turn_z([(Z(1010), m(54)), (Z(1040), m(58)), (Z(1062), m(76)), (Z(1081), m(90))], n, 0.0, AX)] if k < 2 else []))
    P.part("frame", body(S(FRAME), -WF, WF, .7 if k == 0 else 0.0))
    P.part("breech", turn_z([(Z(464), m(56)), (Z(496), m(70))], n, 0.0, AX), hole([(440, 262), (520, 262), (520, 330), (440, 330)]))
    P.part("strap", body(S(STRAP), -5.6, 5.6))
    for s in (-1, 1):
        w, g = (GWR if s > 0 else GWL), S(GRIP)
        P.part("grip", across(sorted([(s * 5.7, g), (s * (w - 4.4), g), (s * w, SH.inset(g, 4.4))])) if k < 2 else body(g, *sorted((s * 5.7, s * (w - 1.5)))))
    if k < 3:
        latch(P, (14, 8, 5)[k], False)
        P.part("plate", body(S(PLATE), -7.4, 7.4))
        p = np.array(SH.simp([G(u) for u in GUARD], (.5, 1.6, 3.6)[k]), float); t = np.gradient(p, axis=0); q = np.stack([-t[:, 1], t[:, 0]], -1) / np.linalg.norm(t, axis=1)[:, None] * 1.5
        P.part("guard", across([(-4.6, [tuple(v) for v in p + q] + [tuple(v) for v in (p - q)[::-1]]), (4.6, [tuple(v) for v in p + q] + [tuple(v) for v in (p - q)[::-1]])]))
        P.part("hammer", body(S(HAMR, 1.2), -3.8, 3.8)); P.part("spur", body(S(SPUR, 1.2), -5.0, 5.0))
    if k < 2:
        P.part("trigger", body(S(TRIG, 1.2), -3.6, 3.6)); P.part("lug", body(pts([(600, 250), (729, 250), (729, 299), (690, 310)]), -6.0, 6.0))
    if k == 0:
        P.part("loop", tube([(5.6 * math.cos(a), Y(664) + 6.4 * math.sin(a), Z(238)) for a in (2 * math.pi * j / 8 for j in range(9))], 1.2, 3))
    return P.text()


# --------------------------------------------------------------------------- paint

def brass(p, n, AO, d, noise, tint, keep=None):
    """Handled brass: brown and olive where nobody rubs, bright on edges and in scratches."""
    import surf as SF
    ss = SF.ss
    a, b, f = noise(p, 34, 3), noise(p, 120, 4), noise(p, 620, 5)
    c = tint * (.80 + .16 * a + .10 * b + .07 * f)[:, None]
    slow = .55 * noise(p, 16, 7) + .30 * noise(p, 41, 8) + .15 * b
    old = np.clip(ss(.34, .78, slow) * .42 + ss(.90, .45, AO) * .80, 0, .9)
    c = c * (1 - old[:, None]) + np.array([72.0, 59.0, 33.0]) * (.75 + .5 * b)[:, None] * old[:, None]
    spot = ss(.80, .90, noise(p, 900, 9)) * ss(.45, .65, a) * .35
    c = c * (1 - spot[:, None]) + np.array([64.0, 56.0, 36.0]) * spot[:, None]
    mm = d * 1e3
    e = ss(.85, .08, mm + .35 * (f - .5)) * ss(.22, .55, .6 * b + .4 * noise(p, 260, 11))
    c = c * (1 - .85 * e[:, None]) + np.array([232.0, 205.0, 142.0]) * .85 * e[:, None]
    on = np.ones(len(p), bool)
    sc = np.clip(SF.scratches(p, n, on, 520, 13, .003, .022, .00012), 0, 1)
    c = c * (1 - .5 * sc[:, None]) + np.array([224.0, 196.0, 132.0]) * .5 * sc[:, None]
    dk = np.clip(SF.scratches(p, n, on, 260, 14, .002, .014, .00016), 0, 1)
    c = c * (1 - .45 * dk[:, None])
    if keep is not None:
        keep.update(old=old, edge=e, scratched=np.maximum(sc, dk), uneven=.5 * a + .5 * f)
    spec = SF._studio_spec(n, np.full(len(p), .30)) * np.clip(AO, 0, 1) * (1 - .6 * old)
    return c * ((.30 + .70 * np.clip(AO, 0, 1) ** 1.1) * (.94 + .16 * n[:, 1]))[:, None] + (spec * 96.0)[:, None] * np.array([1.0, .84, .52])


def paint(p, n, ids, names, AO, edge, noise):
    import sculta as SC
    import surf as SF
    import surface_maps as SM
    noise = SF.par(noise)
    show = SM.Shown(globals().get("SHOWN"))                                                            # for the normal and the specular map (tools/hand_maps.py)
    is_ = lambda *q: np.isin(ids, [names.index(s) for s in q if s in names])
    q_, nn = np.array(p, float), n                                                                    # the bake gives the places as drawn, not as FRAMES turns them
    q_[:, 0] -= np.where(q_[:, 0] > .10, SHIFT * 1e-3, 0.0)
    px, py = X0 + (q_[:, 2] * 1e3 - 9.6) / K, Y0 - (q_[:, 1] * 1e3 - 79.0) / K
    P_ = SC.load(str(_HERE / "work" / "web.glb"))
    def own(v):
        v = np.array(v, float)
        v[:, 0] -= np.where(v[:, 0] > .10, SHIFT * 1e-3, 0.0)
        return v
    mk = lambda f: [type("P", (), {"v": own(v), "f": t})() for q, v, t in P_ if f(q)]
    wood, gold = is_("grip"), is_("barrel", "lug", "frame", "breech", "strap", "plate", "guard")
    steel = ~wood & ~gold & ~is_("round")
    d = np.full(len(p), 1.0)
    for sel, f, deg in ((~wood, lambda q: q != "grip", 24), (wood, lambda q: q == "grip", 30)):
        if sel.any():
            d[sel] = SF.edges(str(_HERE), mk(f), q_[sel], deg=deg, reach=0.0014)
    ss, mix = SF.ss, lambda a, b, k: a * (1 - k[:, None]) + b * k[:, None]
    left, right = nn[:, 0] < -.6, nn[:, 0] > .6
    AO = np.where(is_("hammer", "spur", "trigger", "breech", "extr"), np.maximum(AO, .55), AO)         # seen when it is broken open
    AO = np.where(is_("barrel") & (nn[:, 2] < -.6), np.maximum(AO, .6), AO)
    AO = np.where(is_("frame", "lug") & (px > 540) & (np.abs(nn[:, 0]) < .5), np.maximum(AO, .42), AO)
    c = np.zeros(p.shape) + np.array([62.0, 62.0, 63.0])
    c[is_("latch", "hammer", "spur")] = (74, 73, 72)
    c[is_("spring", "thumb")] = (46, 46, 48)
    c[is_("washer")] = (150, 149, 144)
    blank = c.copy()
    c[steel] = SF.metal(c, q_, nn, AO, d, noise, steel, sheen=1.15, nicks=.9, wear=1.0, keep=show.kept)[steel]
    show.steel(steel, blank, .44, AO)
    if gold.any():
        tint = np.where((is_("barrel") & (px > 729) & (px < 829))[:, None], np.array([170.0, 118.0, 70.0]), np.where((is_("barrel") & (px >= 829))[:, None], np.array([162.0, 136.0, 66.0]), np.array([166.0, 131.0, 74.0])))
        c[gold] = brass(q_[gold], nn[gold], AO[gold], d[gold], noise, tint[gold], show.kept)
        if show.kept is not None:                                                                         # handled brass, dull where it is brown
            h = show.kept
            show.tell(gold, tint[gold] / tint[gold].max(1)[:, None] * ((.44 + .14 * h["edge"]) * (.82 + .30 * h["uneven"]) * (1 - .60 * h["old"]) * AO[gold] ** .8)[:, None],
                      .38 + .20 * (h["uneven"] - .5) + .28 * h["old"] - .06 * h["edge"], .03 * h["scratched"])
        soot = is_("barrel") & (np.hypot(q_[:, 0], q_[:, 1] - AX * 1e-3) * 1e3 < 21) & (nn[:, 2] > -.5) & (np.hypot(nn[:, 0], nn[:, 1]) > .3) & (nn[:, 0] * q_[:, 0] + nn[:, 1] * (q_[:, 1] - AX * 1e-3) < 0)
        c = mix(c, np.array([26.0, 23.0, 19.0]) * np.ones((len(p), 1)), soot * (.55 + .35 * noise(q_, 60, 15)))      # powder in the bore
        show.tell(soot, .05, .8)
    k = is_("round")
    if k.any():
        z = (q_[k, 2] - (CART[2] - 29.0) * 1e-3) * 1e3
        rad = np.hypot(q_[k, 0], q_[k, 1] - AX * 1e-3) * 1e3
        paper = z > 12.15
        b = np.where(paper[:, None], np.array([150.0, 52.0, 34.0]), np.array([150.0, 118.0, 62.0]))
        b = np.where((paper & (z > 47) & (z < 50))[:, None], np.array([196.0, 186.0, 160.0]), b)
        b = np.where((z > 57.2)[:, None], np.array([168.0, 156.0, 128.0]), b)
        b = np.where(((z < .6) & (rad < 2.9))[:, None], np.array([134.0, 86.0, 56.0]), b)
        b = np.where(((z < .6) & (np.abs(rad - 3.1) < .25))[:, None], b * .35, b)
        ang = (np.degrees(np.arctan2(q_[k, 1] - AX * 1e-3, q_[k, 0])) % 120) / 120
        for s, a0, a1, z0, z1 in (("SIGNAL", .10, .90, 33, 42), ("1-INCH RED", .10, .90, 24, 30), ("MK.IX.T", .25, .75, 17, 21)):
            U, V = (ang - a0) / (a1 - a0), (z - z0) / (z1 - z0)
            i = paper & (U > 0) & (U < 1) & (V > 0) & (V < 1)
            if i.any():
                m_ = SF.stamp(s, 1 - U[i], 1 - V[i], (a1 - a0) * 25.0 / (z1 - z0)) * .85
                b[i] = b[i] * (1 - m_[:, None]) + np.array([30.0, 24.0, 22.0]) * m_[:, None]
        rough = np.where(paper, .7, .3)
        show.brass(k, b, q_, AO, noise)
        paper_ = k.copy()
        paper_[k] = paper
        show.tell(paper_, .05 * AO[paper_], .78)
        c[k] = b * (.80 + .30 * noise(q_[k], 130, 3))[:, None] * (.45 + .55 * AO[k])[:, None] + (SF._studio_spec(nn[k], rough) * np.where(paper, 14, 56) * AO[k])[:, None]
    k = wood
    if k.any():
        W_ = SF.walnut(q_[k], nn[k], AO[k], d[k], noise, (0, .90, .43), (0, -.02), 37, 1.0) * np.array([.84, .74, .68])
        st = is_("strap", "frame", "washer")
        c[k] = np.clip(SF.used_wood(W_, q_[k], nn[k], AO[k], d[k], noise, 46, steel=q_[st][::7], hands=.7 * ss(300, 380, py[k]) * ss(610, 520, py[k]), used=.5, keep=show.kept), 0, 235)
        show.wood(k, AO)

    def mark(s, a, b, t, u, where, col, k_, mirror=False):
        U, V = (px - a) / (b - a), (py - t) / (u - t)
        U = 1 - U if mirror else U
        i = where & (U > 0) & (U < 1) & (V > 0) & (V < 1)
        if i.any():
            q = SF.stamp(s, U[i], V[i], (b - a) / (u - t)) * k_ * np.clip(.5 + .8 * noise(q_[i], 300, 60), 0, 1)
            c[i] = mix(c[i], np.array(col, float) * np.ones((int(i.sum()), 1)) * (.45 + .55 * AO[i])[:, None], q)
            show.deeper(i, .12 * q)
    fr, fl, ink = is_("frame") & right, is_("frame") & left, (44, 33, 16)
    mark("129324", 592, 658, 295, 311, fr, ink, .85); mark("W&S", 526, 554, 313, 322, fr, ink, .8); mark("\u2191", 535, 546, 296, 311, fr, ink, .8)
    mark("WEBLEY & SCOTT LTD", 520, 640, 283, 294, fl, ink, .8, True); mark("LONDON & BIRMINGHAM", 526, 634, 297, 306, fl, ink, .8, True); mark("No1 MK III*", 545, 615, 312, 323, fl, ink, .8, True)
    return np.clip(c, 0, 255)


def build(level):
    import sculta as SC
    return [Part(n, v, f) for n, v, f in SC.load(str(_HERE / "work" / ("web%s.glb" % ("" if level < 0 else "_lod%d" % level))))]
