"""nambu14.py : Nambu Type 14 (the game's "Taisho 14"), early pattern with the round trigger guard. Made new 2026-12-27.
Drawn in the pixels of nambu_0.jpg (right side) scaled to 1280 wide; left side from nambu_1.jpg, details from Commons "Nambu pistol-IMG 6536". 0.25 mm a pixel = 0.97 x life, the length of the game's own: a larger grip is too deep for the game's hand.
Millimetres, x right, y up, z forward, the gun's middle at x = 0; FRAMES puts it at the game's x = -8.3. The trigger's pin lies where the clips have it; clips.py does the rest."""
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
from outline import bar, body, disc, hole, joined, pts, smooth, soft, strap

WEIGHTED = True
UVANGLE = 66
UVMARGIN = 0.0016
UVPACK = "ADD"
WORLD_LODS = 4
FLAT = ()
FLATCOL = (12, 12, 13)
TEXEL = {"rsight": 1.7, "knob": 1.3, "fsight": 1.3, "mag": .55, "round": .7, "foot": .9}
GAIN = (1.18, 1.20)

K, X0, Y0 = .25, 705, 196
Z = lambda px: 33.6 + (px - X0) * K
Y = lambda py: 52.7 + (Y0 - py) * K
G = lambda q: (Z(q[0]), Y(q[1]))
O.setup(G, Z, Y)
AX = Y(196)
OFFX = -8.3                                                             # the game's gun lies beside its own zero


def _place(p, n):
    return np.array(p, float) + np.array([OFFX * 1e-3, 0, 0]), np.array(n, float)


FRAMES = {"fpv": (_place, {"fpv_weapon": None, "gunlock": ["knob", "bolt"], "cock": ["trigger"], "magazine": ["mag", "foot", "round"]}),
          "world": (lambda p, n: (np.array(p, float), np.array(n, float)), {"w_taisho": None})}

WR, WF, GWL, GWR = 12.4, 9.0, 12.4, 13.0                                # half as wide: receiver, frame, left and right grip
GB = float(os.environ.get("N14_GB", 2.2))                                # rounding of the grips
TRIGGER = (705, 284)
REC = [(297, 243), (298, 152), (301, 143), (357, 143), (363, 148), (366, 163), (374, 179), (389, 189), (410, 191), (560, 192), (726, 194), (734, 198), (738, 207), (738, 257), (300, 249)]
FRAME = [(307, 246), (307, 266), (311, 280), (318, 291), (328, 298), (340, 302), (356, 304), (372, 307), (387, 312), (399, 320), (407, 330), (413, 343), (414, 354), (410, 369), (398, 397), (370, 460), (340, 527), (313, 590), (304, 608), (330, 640),
         (400, 690), (436, 688), (452, 662), (456, 628), (463, 599), (481, 555), (505, 492), (526, 441), (540, 410), (550, 396), (562, 389), (578, 386), (594, 384), (605, 362), (611, 338), (624, 316), (644, 302), (667, 296), (692, 295), (714, 301), (728, 313),
         (735, 301), (731, 290), (732, 276), (737, 264), (737, 246)]
GRIP = [(468, 253), (642, 253), (632, 270), (616, 305), (602, 345), (593, 364), (585, 374), (574, 381), (560, 386), (547, 394), (534, 411), (519, 441), (499, 488), (475, 545), (455, 593), (445, 626), (437, 657), (430, 660), (419, 656), (404, 631),
        (389, 609), (356, 599), (335, 601), (319, 604), (311, 598), (314, 588), (341, 527), (371, 461), (399, 398), (421, 349), (441, 304), (456, 274)]
CAP = [(311, 600), (355, 598), (389, 607), (417, 652), (431, 661), (453, 660), (447, 678), (437, 690), (424, 698), (411, 698), (381, 683), (383, 662), (378, 643), (364, 629), (346, 624), (328, 629), (317, 640), (311, 653), (292, 643), (296, 627), (303, 607)]
GUARD = [(592, 381), (604, 387), (614, 397), (624, 410), (640, 421), (660, 428), (680, 429), (700, 424), (718, 411), (731, 392), (739, 368), (740, 343), (736, 320), (730, 300)]
TRIG = [(628, 312), (640, 300), (690, 286), (704, 288), (700, 301), (683, 317), (668, 334), (659, 349), (657, 366), (661, 385), (672, 401), (687, 412), (695, 418), (691, 424), (680, 422), (665, 415), (650, 400), (640, 380), (633, 360), (632, 342), (627, 329)]
FOOT = [(290, 646), (313, 655), (381, 686), (402, 697), (420, 700), (401, 710), (372, 716), (345, 715), (320, 707), (301, 691), (292, 670)]
TILT = math.atan2(102, 250)                                             # the grip leans back by this
WELL = (346, 662)                                                       # middle of the magazine's round foot


def knurled(r, d, n):
    return [((r - (d if j % 2 else 0)) * math.cos(math.pi * j / n), AX + (r - (d if j % 2 else 0)) * math.sin(math.pi * j / n)) for j in range(2 * n)]


def mag_line(py, off):
    """Point of the magazine: photo row and how far before its middle line (px)."""
    return (WELL[0] + (WELL[1] - py) * math.tan(TILT) + off, py)


def script():
    P = Script()
    m = lambda px: px * K
    # ---- receiver: round tube in a flat-sided body, open on top over the bolt
    port = [(530, 120), (664, 120), (664, 153), (657, 161.5), (536, 161.5), (530, 153)]
    P.part("rec", body(soft(REC, .5, 2, 3), -WR, WR, .8, 2), turn_z([(Z(236), 9.6), (Z(700), 9.6)], 40, 0.0, AX))
    P.part("rec", turn_z([(Z(366), m(43.4)), (Z(368), m(44)), (Z(739), m(44)), (Z(741.5), m(42.6))], 72, 0.0, AX), turn_z([(Z(360), 9.6), (Z(700), 9.6)], 40, 0.0, AX),
           across([(-7.2, [G(u) for u in port]), (7.2, [G(u) for u in port])]))
    P.part("barrel", turn_z(sorted((Z(a), m(r)) for a, r in ((700, 40), (741, 40), (744, 37), (749, 32.5), (756, 29.5), (765, 27.6), (790, 27), (1100, 23.9), (1132, 23.7), (1135, 22))), 56, 0.0, AX), turn_z([(Z(1050), 4.2), (Z(1132), 4.2), (Z(1137), 5.4)], 32, 0.0, AX))
    P.part("fsight", body(pts([(1070, 178), (1076, 168), (1079, 162), (1115, 162), (1119, 171), (1124, 178)], .5, 2), -4.2, 4.2, .4))
    P.part("fsight", body(soft([(1080, 165), (1077, 155), (1083, 146), (1092, 141), (1101, 146), (1110, 155), (1114, 165)], .4, 2, 3), -1.5, 1.5, .35))
    top = Y(132.5)
    P.part("rsight", body(soft([(303, 148), (306, 139), (312, 132.5), (330, 135), (357, 140), (368, 149), (372, 160), (340, 172), (303, 172)], .6, 2, 3), -6.4, 6.4, .5), "box(40.0,2.4,3.6)" + at(0.0, top, Z(318)))
    # ---- bolt and cocking knob
    P.part("bolt", turn_z([(Z(300), 9.0), (Z(690), 9.0)], 36, 0.0, AX), across([(-3.2, [G(u) for u in ((640, 150), (682, 150), (682, 168), (655, 168))]), (3.2, [G(u) for u in ((640, 150), (682, 150), (682, 168), (655, 168))])]))
    P.part("knob", turn_z([(Z(243), 1.9), (Z(244), 2.4), (Z(248), 2.4), (Z(249), 8.8), (Z(299), 8.8)], 40, 0.0, AX))
    for a, b, r in ((248.5, 260, 47), (267.5, 279, 48), (287, 296.5, 48)):
        P.part("knob", along([(Z(a), knurled(m(r) - .9, .25, 34)), (Z(a) + .7, knurled(m(r), .42, 34)), (Z(b) - .7, knurled(m(r), .42, 34)), (Z(b), knurled(m(r) - .9, .25, 34))]))
    # ---- frame, guard, steel shoe at the foot of the grip
    lo = [(372, 330), (420, 352), (600, 345), (596, 395), (480, 720), (260, 720), (260, 600), (400, 330)]
    well = [mag_line(230, -34), mag_line(230, 34), mag_line(740, 34), mag_line(740, -34)]
    P.part("frame", body(soft(FRAME, .6, 2, 3), -WF, WF, .9, 2), across([(-6.0, [G(u) for u in well]), (6.0, [G(u) for u in well])]))
    P.part("guard", strap(GUARD, 1.9, 4.8))
    P.part("cap", body(soft(CAP, .5, 2, 3), -11.6, 11.6, .7, 2), across([(-6.05, [G(u) for u in well]), (6.05, [G(u) for u in well])]))
    # ---- grips
    g = soft(GRIP, .6, 2, 2)
    for s in (-1, 1):
        w = GWR if s > 0 else GWL
        P.part("grip", body(g, 6.4, w, GB, 4, .2) if s > 0 else body(g, -w, -6.4, .2, 4, GB), across(sorted([(s * 6.0, circ(*G((372, 603)), 18 * K, 32)), (s * 22, circ(*G((372, 603)), 18 * K, 32))])), across(sorted([(s * 6.0, circ(*G((578, 319)), 18.2 * K, 32)), (s * 22, circ(*G((578, 319)), 18.2 * K, 32))])))
        disc(P, "screw", (372, 603), 17 * K, s * 7.4, s * (w - .3), 1.2, 30, 4 * s)
        O_ = (578, 319)
        P.part("button", across(sorted([(s * 8.0, circ(*G(O_), 17 * K, 36)), (s * (w + .3), circ(*G(O_), 17 * K, 36)), (s * (w + .8), circ(*G(O_), 15 * K, 36))])))
    # ---- small parts
    disc(P, "pin", (633, 234), 9 * K, WR - 1.0, WR + .25, .15, 20); disc(P, "pin", (705, 284), 7.6 * K, WF - 1.0, WF + .7, .5, 20); disc(P, "pin", (705, 284), 7.6 * K, -WF + 1.0, -WF - .7, .5, 20)
    sp = [(688, 212), (727, 212), (729, 236), (708, 240), (690, 240), (650, 236), (636, 237), (624, 234), (612, 225), (613, 210), (625, 203), (640, 206), (655, 218)]
    P.part("safety", body(soft(sp, .6, 2, 3), -WR - 1.7, -WR + .5, .5)); P.part("safety", body(pts([(698, 212), (728, 211), (729, 224), (697, 225)], .8, 3), -WR - 4.6, -WR - 1.0, .6))
    c = G((299, 282)); d = (-.86 * 11.5 * K, -.5 * 11.5 * K)
    P.part("loop", tube([(4.3 * math.cos(a), c[1] + d[1] * math.sin(a), c[0] + d[0] * math.sin(a)) for a in (2 * math.pi * j / 20 for j in range(21))], 1.05, 8))
    # ---- trigger, magazine
    P.part("trigger", body(soft(TRIG, .5, 2, 3), -3.7, 3.7, .7, 2))
    P.part("mag", body(pts([mag_line(268, -30), mag_line(262, 30), mag_line(690, 30), mag_line(690, -30)], .6, 2), -5.5, 5.5, .8, 2))
    big = [(292, 600), (440, 600), (440, 690), (421, 702), (401, 710), (372, 716), (345, 715), (320, 707), (301, 691), (292, 670)]
    P.part("foot", body(soft(big, 1.0, 2, 3), -11.4, 11.4, 2.2, 4), hole([(270, 560), (470, 560), (470, 703), (421, 700.5), (402, 697), (381, 686), (313, 655), (290, 646), (270, 640)]))
    cz, cy = G(WELL)
    ribs = []
    for s in (-1, 1):
        for j in range(-5, 6):
            a = math.radians(-14)
            u, v = j * 2.9 * math.sin(a) * -1, j * 1.62
            ribs.append("box(26.0,1.1,.75) | rot(0,%.1f,0)" % 14.0 + at(s * 13.55, cy + v, cz + u * .5))
    P.part("foot", across([(-13.4, circ(cz, cy, 33.5 * K, 48)), (-12.8, circ(cz, cy, 34.8 * K, 48)), (12.8, circ(cz, cy, 34.8 * K, 48)), (13.4, circ(cz, cy, 33.5 * K, 48))]), *ribs)
    a, b = mag_line(262, -24), mag_line(262, 26)
    zc, yc = G((sum((a[0], b[0])) / 2, 258))
    P.part("round", turn_z([(zc - 15.5, 4.3), (zc - 15.2, 4.7), (zc - 14.0, 4.7), (zc - 13.6, 4.1), (zc - 12.8, 4.6), (zc + 5.0, 4.5), (zc + 6.0, 4.1)], 18, 0.0, yc))
    P.part("round", turn_z([(zc + 5.8, 3.9)] + [(zc + 6 + 9.5 * t, 3.9 * math.sqrt(max(.03, 1 - t ** 2.2))) for t in (.3, .55, .75, .9, 1.0)], 18, 0.0, yc))
    return joined(P.text(), "rec")


# --------------------------------------------------------------------------- carried model, four levels

def far(k):
    """The two far levels: few corners, picked by hand."""
    P = Script()
    b = lambda q, w: across([(-w, [G(u) for u in q]), (w, [G(u) for u in q])])
    P.part("rec", b([(298, 250), (298, 146), (311, 133), (368, 152), (738, 153), (738, 260)] if k == 2 else [(298, 250), (298, 146), (738, 153), (738, 260)], WR - .6))
    P.part("barrel", turn_z([(Z(735), 7.6), (Z(1134), 6.3)], 7 if k == 2 else 5, 0.0, AX))
    P.part("knob", turn_z([(Z(246), 12.0), (Z(299), 12.0)], 8 if k == 2 else 5, 0.0, AX))
    P.part("frame", b([(308, 248), (312, 282), (340, 302), (398, 318), (414, 352), (300, 618), (292, 668), (330, 712), (400, 710), (446, 680), (460, 605), (545, 398), (596, 386), (620, 318), (735, 300), (738, 248)] if k == 2 else [(308, 248), (330, 300), (414, 345), (292, 640), (340, 715), (446, 680), (545, 398), (610, 370), (735, 300), (738, 248)], WF))
    P.part("grip", b([(466, 253), (642, 253), (592, 366), (545, 396), (436, 660), (311, 598), (420, 350)] if k == 2 else [(466, 253), (642, 253), (560, 390), (436, 660), (311, 598)], GWL))
    if k == 2:
        P.part("fsight", b([(1072, 178), (1090, 141), (1122, 178)], 1.9))
        for q in ([(596, 380), (606, 384), (630, 420), (620, 420)], [(620, 420), (636, 408), (706, 416), (710, 428)], [(710, 428), (704, 416), (732, 360), (744, 360)], [(744, 360), (735, 360), (727, 305), (735, 300)]):
            P.part("guard", b(q, 4.7))
    return P.text()


def script_world(k):
    if k > 1:
        return far(k)
    P = Script()
    m = lambda px: px * K
    tol = (.6, 1.8, 4.0, 7.0)[k]
    S = lambda q, t=1.0: SH.simp([G(u) for u in q], tol * t)
    n = (18, 12, 8, 5)[k]
    P.part("rec", body(S(REC), -WR, WR, .7 if k == 0 else 0.0))
    P.part("rec", turn_z([(Z(340), m(44)), (Z(740), m(44))], n, 0.0, AX))
    P.part("barrel", turn_z(sorted((Z(a), m(r)) for a, r in (((735, 40), (741, 40), (752, 30), (765, 27.6), (1134, 23.6)) if k < 2 else ((735, 30), (1134, 23.6)))), n, 0.0, AX), *([turn_z([(Z(1100), 4.2), (Z(1137), 4.6)], 10, 0.0, AX)] if k == 0 else []))
    if k < 3:
        P.part("fsight", body(S([(1072, 178), (1078, 158), (1092, 141), (1112, 158), (1122, 178)], .6), -1.9, 1.9)); P.part("rsight", body(S([(303, 150), (312, 132.5), (357, 140), (368, 152)], .6), -6.0, 6.0))
    if k == 0:
        P.part("knob", turn_z([(Z(244), 8.6), (Z(299), 8.6)], 14, 0.0, AX))
        for a, b, r in ((249, 260, 47), (267.5, 279, 48), (287, 296.5, 48)):
            P.part("knob", turn_z([(Z(a), m(r)), (Z(b), m(r))], 18, 0.0, AX))
    else:
        P.part("knob", turn_z([(Z(246), m(45)), (Z(297), m(45))], n, 0.0, AX))
    P.part("frame", body(S(FRAME), -WF, WF, 0.0))
    for s in (-1, 1):
        w = GWR if s > 0 else GWL
        g = S(GRIP)
        P.part("grip", (across(sorted([(s * 6.4, g), (s * (w - 2.2), g), (s * w, SH.inset(g, 2.0))])) if k == 0 else body(g, *sorted((s * 6.4, s * (w - .6))))) if k < 3 else body(S(GRIP), *sorted((s * 6.4, s * (w - 1)))))
    if k < 2:
        P.part("cap", body(S(CAP), -11.6, 11.6)); cz, cy = G(WELL)
        P.part("foot", across([(-13.2, circ(cz, cy, 34.5 * K, (16, 10)[k])), (13.2, circ(cz, cy, 34.5 * K, (16, 10)[k]))]))
        P.part("trigger", body(S(TRIG, 1.2), -3.7, 3.7))
    P.part("foot", body(S(FOOT), -11.4, 11.4))
    if k < 3:
        p = np.array(SH.simp([G(u) for u in GUARD], (.4, 1.4, 3.2)[k]), float); t = np.gradient(p, axis=0); q = np.stack([-t[:, 1], t[:, 0]], -1) / np.linalg.norm(t, axis=1)[:, None] * 1.1
        P.part("guard", across([(-4.7, [tuple(v) for v in p + q] + [tuple(v) for v in (p - q)[::-1]]), (4.7, [tuple(v) for v in p + q] + [tuple(v) for v in (p - q)[::-1]])]))
    return joined(P.text(), "rec")


# --------------------------------------------------------------------------- paint

ROWS = (287.5, 300, 311.5, 324, 336, 348, 359.5, 372, 383.5, 396, 408, 419, 431, 442, 454, 466, 478, 490, 502, 514, 526, 537, 549, 561, 573)       # the grooves in the wood


def paint(p, n, ids, names, AO, edge, noise):
    import sculta as SC
    import surf as SF
    import surface_maps as SM
    noise = SF.par(noise)
    show = SM.Shown(globals().get("SHOWN"))                                                            # for the normal and the specular map (tools/hand_maps.py)
    is_ = lambda *q: np.isin(ids, [names.index(s) for s in q if s in names])
    # (the bake gives the places as drawn, not as FRAMES moves them)
    px, py = X0 + (p[:, 2] * 1e3 - 33.6) / K, Y0 - (p[:, 1] * 1e3 - 52.7) / K
    P_ = SC.load(str(_HERE / "work" / "n14.glb"))
    mk = lambda f: [type("P", (), {"v": np.array(v, float), "f": t})() for q, v, t in P_ if f(q)]
    wood, d = is_("grip"), np.full(len(p), 1.0)
    d[~wood] = SF.edges(str(_HERE), mk(lambda q: q != "grip"), p[~wood], deg=24, reach=0.0014)
    d[wood] = SF.edges(str(_HERE), mk(lambda q: q == "grip"), p[wood], deg=30, reach=0.0014)
    ss, mix = SF.ss, lambda a, b, k: a * (1 - k[:, None]) + b * k[:, None]
    left, right = n[:, 0] < -.6, n[:, 0] > .6
    AO = np.where(is_("mag", "round", "trigger", "bolt"), np.maximum(AO, .60), AO)                    # seen when they move
    AO = np.where(is_("knob"), np.maximum(AO, .42), AO)
    alu = is_("foot")
    c = np.zeros(p.shape) + np.array([43.0, 47.0, 55.0])
    c[is_("knob", "rsight", "fsight", "safety", "loop", "screw")] = (46, 48, 53)
    c[is_("bolt")] = (92, 93, 95)
    c[is_("trigger", "button")] = (84, 83, 80)
    c[is_("pin")] = (104, 104, 104)
    c[is_("mag")] = (50, 53, 59)
    c[alu] = (128, 130, 131)
    blank, metal = c.copy(), ~is_("grip", "round")
    c = SF.metal(c, p, n, AO, d, noise, metal, sheen=1.3, nicks=.85, wear=1.0, keep=show.kept)
    blank[is_("bolt")] = 130                                                                            # bare steel
    show.steel(metal, blank, .38, AO)
    c[alu] = c[alu] * (.80 + .34 * noise(p[alu], 90, 5))[:, None]
    dirt = ss(.80, .35, AO) * alu
    c = mix(c, np.array([52.0, 48.0, 42.0]) * np.ones((len(p), 1)), .7 * dirt)
    k = is_("round")
    if k.any():
        zc = Z((mag_line(262, -24)[0] + mag_line(262, 26)[0]) / 2) * 1e-3
        b = np.where((p[k, 2] > zc + .0058)[:, None], np.array([140.0, 88.0, 60.0]), np.array([152.0, 119.0, 62.0]))
        show.brass(k, b, p, AO, noise)
        c[k] = b * (.8 + .3 * noise(p[k], 130, 3))[:, None] * (.45 + .55 * AO[k])[:, None] + (SF._studio_spec(n[k], np.full(int(k.sum()), .3)) * 58 * AO[k])[:, None]
    # ---- walnut with 25 grooves across
    k = wood
    if k.any():
        q, X, Yp, side = p[k], px[k], py[k], np.abs(n[k, 0])
        W_ = SF.walnut(q, n[k], AO[k], d[k], noise, (0, .93, .37), (0, -.02), 31, .9) * np.array([.70, .61, .60])
        lo = np.interp(Yp, [285, 324, 348, 372, 396, 442, 490, 537, 573], [457, 443, 434, 419, 408, 388, 369, 347, 332]); hi = np.interp(Yp, [285, 324, 348, 372, 383, 396, 442, 490, 537, 573], [620, 604, 597, 583, 556, 533, 505, 485, 462, 446])
        R_ = np.array(ROWS)
        dy = Yp - R_[np.abs(Yp[:, None] - R_[None]).argmin(1)]
        f = ss(0, 9, X - lo) * ss(0, 9, hi - X) * ss(.5, .8, side)
        f *= ss(18.5, 21, np.hypot(X - 578, Yp - 319))
        w = 3.1 * np.clip(f * 1.3, 0, 1)                                                              # they run out to a point
        g = np.where(np.abs(dy) < w, .34 + .30 * np.clip(dy / 3.1, 0, 1), 1.0)
        W_ = W_ * g[:, None]
        steel = is_("frame", "cap", "screw", "button")
        W_ = SF.used_wood(W_, q, n[k], AO[k], d[k], noise, 44, steel=p[steel][::7], hands=.7 * ss(330, 400, Yp) * ss(590, 520, Yp), used=.55, keep=show.kept)
        show.wood(k, AO, .26 * (w > .3) * np.clip(1 - (dy / np.maximum(w, .3)) ** 2, 0, 1))
        lip = f * (dy > 2.8) * (dy < 4.6) * (.25 + .5 * noise(q, 150, 9))
        c[k] = np.clip(mix(W_, np.array([158.0, 112.0, 76.0]) * np.ones((len(q), 1)) * (.5 + .5 * AO[k])[:, None], .55 * lip), 0, 235)

    # ---- marks
    def mark(s, a, b, t, u, where, col, k_, mirror=False, font=None):
        U, V = (px - a) / (b - a), (py - t) / (u - t)
        U = 1 - U if mirror else U
        i = where & (U > 0) & (U < 1) & (V > 0) & (V < 1)
        if i.any():
            q = SF.stamp(s, U[i], V[i], (b - a) / (u - t), font) * k_ * np.clip(.5 + .8 * noise(p[i], 300, 60), 0, 1)
            c[i] = mix(c[i], np.array(col, float) * np.ones((int(i.sum()), 1)) * (.45 + .55 * AO[i])[:, None], q)
            show.deeper(i, .12 * q)
    rr, rl, fr, w_ = is_("rec") & right, is_("rec") & left, is_("frame") & right, (150, 152, 156)
    mark("16146", 337, 411, 211, 231, rr, w_, .75); mark("5.10", 351, 403, 270, 287, fr, w_, .7)
    for u, v in ((322, 217), (318, 224.5), (326, 224.5)):
        i = rr & (np.abs(np.hypot(px - u, py - v) - 4.6) < .75)
        c[i] = mix(c[i], np.array(w_, float) * np.ones((int(i.sum()), 1)), np.full(int(i.sum()), .6))
    jp = "C:/Windows/Fonts/msgothic.ttc" if os.path.exists("C:/Windows/Fonts/msgothic.ttc") else "C:/Windows/Fonts/YuGothB.ttc"
    if os.path.exists(jp):
        mark("\u5341\u56db\u5e74\u5f0f", 326, 406, 211, 231, rl, w_, .7, True, jp); mark("\u706b", 690, 705, 196, 209, rl, w_, .7, True, jp); mark("\u5b89", 570, 586, 198, 213, rl, w_, .7, True, jp)
    i = rl & (np.abs(np.hypot(px - 631, py - 224) - 58) < .9) & (np.abs(px - 631) > 44)
    c[i] = mix(c[i], np.array(w_, float) * np.ones((int(i.sum()), 1)), .55 * noise(p[i], 260, 8))
    return np.clip(c, 0, 255)


def build(level):
    import sculta as SC
    return [Part(n, v, f) for n, v, f in SC.load(str(_HERE / "work" / ("n14%s.glb" % ("" if level < 0 else "_lod%d" % level))))]
