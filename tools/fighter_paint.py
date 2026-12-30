"""What is painted where on the fighters (tools/build_fighters.py): camouflage, panels with their rivets, markings, oil and soot, engine, cockpit, pilot.

Places are in metres in the game's axes (x right, y up, z ahead). Colours are 0 to 255. The game has no light of its own for gloss or dirt, so all of it is in the texture.
Each aeroplane has its own function for its colours and markings; `finished` adds what both have. No swastikas: this is a public repository.
"""
import numpy as np

from jeep_paint import askew, mix, star, writing      # noqa: F401
from opel_paint import softened
from surf import par, ss

BASE = {'Rubber': (40, 39, 38), 'Steel': (62, 63, 65), 'Black': (30, 30, 31), 'Engine': (112, 111, 107), 'Rust': (88, 66, 52), 'Hub': (122, 132, 134), 'Blade': (31, 38, 44), 'Red': (150, 24, 18), 'Green': (30, 110, 60), 'Dial': (22, 22, 24),
        'Leather': (84, 56, 36), 'Skin': (176, 124, 96), 'Webbing': (148, 138, 108), 'Wire': (34, 34, 34)}
BARE = np.array((152.0, 154, 152))


def _net(p, s, seed=0):
    """How far a place is from the edge of its cell (0 on the edge), cells of about `s` metres."""
    q = np.asarray(p, float) / s
    i = np.floor(q)
    f1, f2 = np.full(len(q), 9.0), np.full(len(q), 9.0)
    for o in np.ndindex(3, 3, 3):
        c = i + np.array(o) - 1
        h = np.sin(c @ np.array(((127.1, 269.5, 113.5), (311.7, 183.3, 271.9), (74.7, 246.1, 124.6))) + seed * 7.13) * 43758.5453
        d = ((c + 0.12 + 0.76 * (h - np.floor(h)) - q) ** 2).sum(1)
        f2 = np.minimum(f2, np.maximum(d, f1))
        f1 = np.minimum(f1, d)
    return np.sqrt(f2) - np.sqrt(f1)


net = par(_net)


class Skin:
    """The texels of an aeroplane and what the two paint functions need to know of them."""

    def __init__(self, shape, p, n, ids, names, ao, d, noise, letters):
        self.shape, self.p, self.n, self.ao, self.letters = shape, p, n, ao, letters
        self.noise = noise = askew(noise)
        self.part = np.array([x[0] for x in names])[ids].astype(str)
        self.kind = np.array([x[1] for x in names])[ids].astype(str)
        self.level = np.array([x[2] for x in names])[ids]
        self.frame, self.piece = np.char.partition(self.part, '__')[:, 0], np.char.partition(self.part, '__')[:, 2]
        self.x, self.h, self.s = shape.P.back(p * 1e3)
        self.mm = d * 1e3
        self.big, self.mid, self.fine, self.grit = noise(p, 1.9, 0), noise(p, 8, 1), noise(p, 46, 2), noise(p, 210, 3)
        self.wing = np.isin(self.frame, ('left_wing', 'right_wing'))
        self.tail, self.fin = self.frame == 'elevator', self.frame == 'rudder'
        self.body = np.isin(self.frame, ('fuselage', 'engine'))
        self.lift = self.wing | self.tail
        self.paint = self.kind == 'Camo'
        self.c = np.zeros((len(p), 3))
        self.lines = np.zeros(len(p))                      # 1 in a joint
        self.rivets = np.zeros(len(p))

    # ---- joints: thin dark lines, a row of rivets on each side

    def joint(self, on, off, along, width=3.4, rivets=True, much=1.0):
        """`off`: mm from the line, `along`: mm along it, for the texels `on` (a mask)."""
        wide = width * np.array((1.0, 1.7, 2.4, 3.2))[self.level]
        self.lines = np.where(on, np.maximum(self.lines, much * ss(wide, wide * 0.35, np.abs(off))), self.lines)
        if rivets:
            a = (along + 1e4) % 44 - 22
            e = np.hypot(np.abs(off) - 15, a)
            self.rivets = np.where(on & (self.level == 0), np.maximum(self.rivets, ss(5.2, 2.6, e)), self.rivets)

    def ribs(self, on, spans, chords, wing):
        """The joints of a wing: `spans` in mm, `chords` as shares of the chord."""
        v = np.abs(self.x)
        le, te = wing.at(v)[:2]
        for q in spans:
            self.joint(on, v - q, self.s)
        for u, v0, v1 in chords:
            self.joint(on & (v > v0) & (v < v1), self.s - (le + u * (te - le)), v)

    def flap(self, on, off, along, a0, a1, width=9.0):
        """A control surface: the gap at its hinge (`off` 0) from a0 to a1, and the ones at its ends."""
        self.joint(on & (along > a0) & (along < a1), off, along, width, rivets=False)
        for a in (a0, a1):
            self.joint(on & (off > 0), along - a, off, width * 0.7, rivets=False)

    def disc(self, c, on, u, v, r, how):
        k = np.flatnonzero(on & (np.maximum(np.abs(u), np.abs(v)) < r * 1.5))
        if len(k):
            c[k] = how(c[k], u[k], v[k], r, self.fade[k])

    def words(self, c, on, text, u, v, tall, tone, much=1.0, most=1e9, dot=4.0):
        """`text`, `tall` mm high, centred on u = v = 0 (mm; u to the reader's right)."""
        im = softened(self.letters(text, max(96, int(tall / 1.6))), tall, dot)
        wide = min(tall * im.shape[1] / im.shape[0], most)
        k = np.flatnonzero(on & (np.abs(u) < wide / 2 + 20) & (np.abs(v) < tall / 2 + 20))
        if len(k):
            c[k] = mix(c[k], tone, much * self.fade[k] * writing(im, u[k] + wide / 2, v[k] + tall / 2, wide, tall))


def fasces(c, u, v, r, fade):
    """The Italian wing marking: three bundles of rods with their axes in a ring, black."""
    e = np.hypot(u, v)
    ink = np.abs(e - r * 0.955) < r * 0.045
    for i in (-1, 0, 1):
        a, top = u - i * r * 0.42, r * (0.74 if i == 0 else 0.62)
        ink |= (np.abs(a) < r * 0.075) & (np.abs(v) < top)
        b = v - top * 0.55
        ink |= (a > 0) & (a < r * 0.24) & (np.abs(b) < r * (0.055 + 0.42 * a / r))
        ink |= (np.abs(a) < r * 0.10) & (np.abs(np.abs(v + r * 0.06) - r * 0.24) < r * 0.022)
    return mix(c, (26, 25, 24), 0.86 * fade * ink)


def macchi(k):
    """Sand with an olive net over it, blue-grey below, the band and the 5 of the game's own aeroplane."""
    p, x, h, s, n = k.p, k.x, k.h, k.s, k.n
    noise, shape, c = k.noise, k.shape, k.c
    left = np.where(k.fin | k.body, np.where(np.abs(n[:, 0]) > 0.02, n[:, 0], x) < 0, x < 0)
    # ---- the camouflage
    sand = np.array((134.0, 113, 86)) * (0.90 + 0.20 * k.big)[:, None]
    sand = mix(sand, (150, 131, 103), 0.45 * ss(0.45, 0.72, k.mid))
    warp = np.stack([noise(p, 7.5, 40 + i) for i in range(3)], 1) - 0.5
    warp += (np.stack([noise(p, 21, 44 + i) for i in range(3)], 1) - 0.5) * 0.35
    e = net(p * (1, 1, 1) + warp * 0.16, 0.36, 3)
    band = 0.06 + 0.17 * noise(p, 3.4, 47)
    olive = np.array((61.0, 58, 38)) * (0.86 + 0.28 * k.mid)[:, None]
    c[:] = mix(sand, olive, 0.94 * ss(band + 0.055, band - 0.015, e))
    low = np.interp(s, (0, 1316, 3000, 4400, 6000, 7300, 8175), (-430, -430, -430, -350, -190, 20, 176)) + 60 * (noise(p, 4, 48) - 0.5)
    under = np.where(k.lift, ss(0.10, -0.10, n[:, 1]), np.where(k.fin, 0, ss(low + 14, low - 14, h)))
    blue = np.array((101.0, 126, 129)) * (0.90 + 0.20 * k.big)[:, None]
    blue = mix(blue, (122, 143, 142), 0.4 * ss(0.5, 0.75, k.mid))
    k.under = under
    c[:] = mix(c, blue, under)
    copper = (k.piece == 'cowl') * ss(352, 346, s)
    c[:] = mix(c, np.array((122.0, 78, 46)) * (0.72 + 0.35 * k.mid + 0.25 * k.fine)[:, None], copper)
    c[:] = mix(c, np.array((34.0, 33, 31)) * (0.7 + 0.5 * k.mid)[:, None], (k.level == 3) * (k.piece == 'cowl') * (s < 330) * ss(425, 395, np.hypot(x, h)))      # (the far one has no opening)
    # ---- joints
    skin = np.isin(k.piece, ('skin', 'fairing')) & (k.frame == 'fuselage')
    m = shape.body(s, 4)
    girth = np.degrees(np.arctan2(h - m, np.maximum(np.abs(x), 1)))
    for q in (1790, 2290, 2890, 3850, 4420, 4830, 5640, 6260, 6700, 7180):
        k.joint(skin, s - q, girth * 7)
    for q, a, b_ in ((38, 1316, 6700), (-22, 1316, 7600), (-62, 1500, 4420), (62, 1316, 2890)):
        k.joint(skin & (s > a) & (s < b_), (girth - q) * np.radians(1) * shape.body(s, 3), s)
    cowl = k.piece == 'cowl'
    turn = np.degrees(np.arctan2(x, h))
    k.joint(cowl, s - 352, turn * 9)
    k.joint(cowl, s - 1166, turn * 9)
    for q in (-150, -90, -30, 30, 90, 150):
        k.joint(cowl & (s > 352) & (s < 1166), (turn - q) * 9.6, s)
    q = (turn + 360) % 15 - 7.5                              # the gills
    k.joint(cowl & (s > 1166), q * 9.2, s, 6, rivets=False)
    w = k.wing & (k.piece == 'skin')
    k.ribs(w, (560, 1060, 1620, 2240, 2981, 3560, 4180, 4830), ((0.13, 500, 5000), (0.32, 500, 5100), (0.55, 560, 4830)), shape.WING)
    v = np.abs(x)
    k.flap(w, s - (shape.HINGES['wing'] + (shape.AILERON[1] - v) * 0.0405), v, *shape.AILERON)
    k.flap(w & (n[:, 1] < 0), s - np.interp(v, (560, 2981), (3080, 2858)), v, 560, 2975, 6)
    t = k.tail
    k.ribs(t, (420, 800, 1150), ((0.33, 180, 1300),), shape.TAIL)
    k.joint(t, s - shape.HINGES['tail'], v, 9, rivets=False)
    k.joint(k.fin & (h > 560), s - shape.HINGES['fin'], h, 9, rivets=False)
    for q in (760, 1010, 1260):
        k.joint(k.fin, h - q, s)
    # ---- markings
    white = np.array((206.0, 203, 192))
    fade = k.fade
    on = skin & (under < 0.9) | skin
    c[:] = mix(c, white * (0.90 + 0.12 * k.mid)[:, None], 0.95 * fade * (on & (s > 4830) & (s < 5640)))
    r = np.where(left, 1.0, -1.0)
    out = skin & (h > -260)
    k.words(c, out, '5', r * (s - 5235), h - 190, 480, (150, 34, 26), 0.95)
    # the blue framed badge of the squadron: an arrow
    u, v_ = r * (s - 6110), h - 200
    sq = np.maximum(np.abs(u), np.abs(v_)) - 150
    a, b_ = (u + v_) * 0.7071, (u - v_) * 0.7071
    c[:] = mix(c, (52, 96, 150), 0.92 * fade * (out & (sq < 0)))
    c[:] = mix(c, white, 0.92 * fade * (out & (sq < -34)))
    c[:] = mix(c, (116, 44, 30), 0.92 * fade * (out & ((np.abs(b_) < 9) & (np.abs(a) < 105) | (a > 50) & (a < 118) & (np.abs(b_) < (118 - a) * 0.5))))
    # the ace of clubs of the 153rd group: a card with a cudgel, standing askew
    t_ = np.radians(-14) * r
    u, v_ = r * (s - 4115), h - 330
    u, v_ = u * np.cos(t_) - v_ * np.sin(t_), u * np.sin(t_) + v_ * np.cos(t_)
    card = np.maximum(np.abs(u) - 150, np.abs(v_) - 225)
    c[:] = mix(c, (24, 23, 22), 0.92 * fade * (out & (card < 0)))
    c[:] = mix(c, white, 0.92 * fade * (out & (card < -9)))
    a, b_ = (u + v_ * 1.7) / 1.972, (u * 1.7 - v_) / 1.972
    club = np.abs(b_) < 15 + 24 * ss(-150, 150, a) + 7 * np.sin(a / 21)
    c[:] = mix(c, (62, 84, 44), 0.92 * fade * (out & club & (np.abs(a) < 172)))
    c[:] = mix(c, (128, 62, 34), 0.92 * fade * (out & (np.abs(b_) < 8) & (np.abs(a) < 150)))
    for a0, b0, s_ in ((-60, 34, 1), (20, -44, -1), (80, 52, 1)):
        c[:] = mix(c, (150, 34, 26), 0.92 * fade * (out & (np.hypot((a - a0) * 0.6, (b_ - b0)) < 17)))
    # the cross on the tail and the arms of Savoy on it
    f_ = k.fin
    cross = f_ & ((np.abs(s - 7395) < 122) | (np.abs(h - 985) < 122) & (s > 7050))
    c[:] = mix(c, white * (0.90 + 0.12 * k.mid)[:, None], 0.94 * fade * cross)
    u, v_ = r * (s - 7395), h - 975
    shield = np.maximum(np.abs(u) - 62 * np.clip(1 - np.maximum(-v_ - 10, 0) / 80, 0, 1) ** 0.6, v_ - 72) * f_
    c[:] = mix(c, (44, 74, 136), 0.9 * fade * (f_ & (shield < 0) & (v_ > -90)))
    c[:] = mix(c, (150, 30, 26), 0.9 * fade * (f_ & (shield < -11) & (v_ > -78)))
    c[:] = mix(c, white, 0.9 * fade * (f_ & (shield < -11) & (v_ > -78) & ((np.abs(u) < 12) | (np.abs(v_ - 8) < 12))))
    c[:] = mix(c, (170, 132, 52), 0.9 * fade * (f_ & (np.abs(u) < 46) & (v_ > 78) & (v_ < 96 + 20 * np.abs(np.sin(u / 15)))))
    # wings: black fasces above and below, their tops to the leading edge
    for side in (-1, 1):
        k.disc(c, w & (np.sign(x) == side), side * (x - side * 3960), -(s - 2330), 430.0, fasces)
    # small writing
    k.words(c, out, 'MM 8307', r * (s - 6560), h - 60, 42, (30, 28, 25), 0.8)
    k.words(c, out, 'NON TOCCARE', r * (s - 2560), h + 70, 24, (30, 28, 25), 0.7)
    k.words(c, k.fin, 'M.C. 200', r * (s - 7010), h - 700, 46, white, 0.75)
    # the slits that let the engine's heat out
    for q, h0 in [(1385, 165), (1455, 165), (1385, -75), (1455, -75), (1690, 175), (1755, 175), (1820, 175), (1885, 175), (1820, 485), (1885, 485), (1885, -60)]:
        u, v_ = s - q, np.maximum(np.abs(h - h0) - 42, 0)
        e = np.hypot(u, v_)
        c[:] = mix(c, (20, 19, 17), 0.9 * (skin & (e < 9 + 3 * k.level)))
        c[:] = mix(c, sand * 1.12, 0.6 * (skin & (e >= 9) & (e < 17) & (u > 0) & (k.level < 2)))
    # ---- the exhausts' soot, oil from the engine, powder at the guns
    way = s - 1420
    trail = np.exp(-(((np.abs(x) - 335 - 0.02 * way) / (70 + 0.055 * np.maximum(way, 0))) ** 2)) * ss(-10, 60, way) * ss(2600, 200, way) * (h < -150)
    k.soot = 0.80 * trail * (0.55 + 0.6 * k.mid)
    run = noise(p * (1, 1, 0.09), 34, 50)
    k.soot = np.maximum(k.soot, 0.62 * ss(0.56, 0.78, run) * ss(2300, 1150, s) * ss(1100, 1180, s) * (k.frame == 'fuselage'))
    k.soot = np.maximum(k.soot, 0.5 * ss(0.60, 0.80, run) * ss(500, 1300, s) * np.isin(k.piece, ('cowl', 'lumps')))
    gun = np.exp(-(((np.abs(x) - 226) / 55) ** 2)) * (h > 380) * ss(1300, 1420, s) * ss(1900, 1560, s)
    k.soot = np.maximum(k.soot, 0.55 * gun)
    # where the crew climbs up: the left wing's root
    k.trodden = w & (x < 0) & (v < 1100) & (n[:, 1] > 0) & (s > 2300)


def balkenkreuz(edge):
    """The German bar cross, black in white angles; `edge`: with a thin black line round it."""
    def go(c, u, v, r, fade):
        a, b = np.abs(u), np.abs(v)
        w = r * 0.27                                       # half of the black bars' width
        bar = lambda wide, long_: (a < wide) & (b < long_) | (b < wide) & (a < long_)      # noqa: E731
        c = mix(c, (30, 29, 28), 0.92 * fade * (edge * bar(w * 1.72, r)))
        c = mix(c, (206, 203, 194), 0.94 * fade * (bar(w * 1.60, r * (0.985 if edge else 1)) & ~bar(w * 1.04, r * 2)))
        return mix(c, (30, 29, 28), 0.94 * fade * bar(w, r * (0.985 if edge else 1)))
    return go


def messerschmitt(k):
    """Sand above, light blue below, white spinner, band and wing tips, a black 8: the markings of the game's own aeroplane."""
    p, x, h, s, n = k.p, k.x, k.h, k.s, k.n
    noise, shape, c = k.noise, k.shape, k.c
    left = np.where(k.fin | k.body, np.where(np.abs(n[:, 0]) > 0.02, n[:, 0], x) < 0, x < 0)
    v = np.abs(x)
    sand = np.array((158.0, 125, 74)) * (0.86 + 0.28 * k.big)[:, None]
    sand = mix(sand, (176, 146, 98), 0.45 * ss(0.45, 0.72, k.mid))
    sand = mix(sand, (118, 92, 54), 0.30 * ss(0.52, 0.75, noise(p, 4.5, 41)))
    low = np.interp(s, (0, 512, 1300, 1900, 2900, 4200, 5500, 6500, 7400, 8300), (-120, -130, -215, -250, -290, -325, -262, -120, 60, 215)) + 46 * (noise(p, 4, 48) - 0.5)
    under = np.where(k.lift, ss(0.10, -0.10, n[:, 1]), np.where(k.fin, 0, ss(low + 34, low - 34, h)))
    blue = np.array((126.0, 141, 149)) * (0.90 + 0.20 * k.big)[:, None]
    blue = mix(blue, (148, 160, 164), 0.4 * ss(0.5, 0.75, k.mid))
    k.under = under
    c[:] = mix(sand, blue, under)
    # ---- joints
    skin = k.part == 'fuselage__skin'
    m = np.interp(s, shape.BODY[:, 0], shape.BODY[:, 4])
    wide = np.interp(s, shape.BODY[:, 0], shape.BODY[:, 3])
    girth = np.degrees(np.arctan2(h - m, np.maximum(v, 1)))
    for q in (690, 1690, 2330, 2880, 3900, 4260, 4740, 5230, 5710, 6200, 6690, 7110, 7440):
        k.joint(skin & ((s < 2900) | (s > 3895)), s - q, girth * 6)
    for q, a, b_ in ((56, 700, 2330), (-14, 700, 1940), (24, 2330, 3900), (-36, 700, 1230), (90, 700, 2330), (-48, 3900, 7400)):
        k.joint(skin & (s > a) & (s < b_), (girth - q) * np.radians(1) * wide, s)
    k.rivets = np.maximum(k.rivets, 0.7 * (skin & (k.level == 0) & (s > 4260)) * ss(5.0, 2.6, np.hypot((s + 1e4) % 48 - 24, ((girth + 720) % 19 - 9.5) * np.radians(1) * wide)))
    u, w_ = np.where(left, 1, -1) * (s - 6130), h - 155     # the radio's door
    k.joint(skin & (np.abs(u) < 150) & (np.abs(w_) < 125), np.minimum(135 - np.abs(u), 110 - np.abs(w_)), u + w_)
    w = k.wing & (k.piece == 'skin')
    k.ribs(w, (560, 1130, 1810, 2240, 2620, 2802, 3090, 3360, 3630, 3880, 4110, 4370, 4640), ((0.14, 450, 2400), (0.36, 450, 4640), (0.44, 450, 4640)), shape.WING)
    te = shape.WING.at(v)[1]
    chord = te - shape.WING.at(v)[0]
    k.flap(w, s - (te - chord * np.interp(v, shape.AILERON, (0.27, 0.215))), v, *shape.AILERON)
    k.flap(w & (n[:, 1] > 0), s - (te - chord * 0.275), v, 1130, 2795)
    k.flap(w & (n[:, 1] < 0), s - (te - chord * 0.275), v, 480, 2795, 7)
    le = te - chord
    k.joint(w & (v > shape.SLAT[0]) & (v < shape.SLAT[1]), s - (le + np.where(n[:, 1] > 0, 124, 70)), v, 8, rivets=False)
    for q in shape.SLAT:
        k.joint(w & (s < le + np.where(n[:, 1] > 0, 124, 70)), v - q, s, 6, rivets=False)
    t = k.tail
    k.ribs(t, (330, 560, 800, 1040, 1262), ((0.05, 200, 1300),), shape.TAIL)
    k.joint(t & (v < 1362), s - shape.HINGES['tail'], v, 9, rivets=False)
    f_ = k.fin
    k.joint(f_ & (h < 1425), s - shape.HINGES['fin'], h, 9, rivets=False)
    for q in (690, 840, 1210):
        k.joint(f_ & (s < 8250), h - q, s)
    for q in (420, 560, 700, 960, 1120, 1280):             # the rudder's ribs under its fabric
        k.lines = np.where(f_ & (s > 8250), np.maximum(k.lines, 0.30 * ss(16, 4, np.abs(h - q))), k.lines)
    # ---- markings
    white = np.array((208.0, 205, 196))
    fade = k.fade
    pale = white * (0.88 + 0.14 * k.mid)[:, None]
    ring = np.isin(k.frame, ('fuselage', 'engine')) & k.paint & (s < 690)
    c[:] = mix(c, pale, 0.96 * ((k.frame == 'vrtule') | ring))
    c[:] = mix(c, pale, 0.95 * fade * (skin & (s > 5905) & (s < 6545)))
    c[:] = mix(c, pale, 0.95 * fade * (w & (v > 4372)))
    r = np.where(left, 1.0, -1.0)
    k.disc(c, skin, r * (s - 5335), h - 205, 385.0, balkenkreuz(True))
    out = skin & (h > -330)
    eight = softened(k.letters('8', 350), 560, 4)
    q = np.flatnonzero(out & (np.abs(s - 4585) < 330) & (np.abs(h - 190) < 330))
    if len(q):                                             # black, with a white line round it
        wd = 380.0
        ink = lambda grow: writing(eight, (r[q] * (s[q] - 4585)) / grow[0] + wd / 2, (h[q] - 190) / grow[1] + 280, wd, 560)      # noqa: E731
        c[q] = mix(c[q], white, 0.92 * fade[q] * ink((1.12, 1.08)))
        c[q] = mix(c[q], (31, 30, 29), 0.94 * fade[q] * ink((1.0, 1.0)))
    tri = lambda u, w, a: (w > -a * 0.5) & (np.abs(u) < (a - w) * 0.577)     # noqa: E731
    for s0, h0, a, to in ((4585, 602, 92, (166, 36, 26)), (610, 110, 34, (166, 36, 26)), (4125, 300, 74, (196, 158, 44))):
        u, w_ = r * (s - s0), h - h0
        c[:] = mix(c, white, 0.9 * fade * ((skin | ring) & tri(u, w_ + a * 0.05, a * 1.22)))
        c[:] = mix(c, to, 0.92 * fade * ((skin | ring) & tri(u, w_, a)))
    k.words(c, skin, '87', r * (s - 4125), h - 288, 34, (30, 29, 28), 0.9)
    # the badge on the cowling: a palm on a white disc
    u, w_ = r * (s - 1130), h - 205
    e = np.hypot(u, w_)
    q = skin & (e < 158)
    c[:] = mix(c, (30, 29, 28), 0.92 * fade * q)
    c[:] = mix(c, white, 0.94 * fade * (q & (e < 144)))
    c[:] = mix(c, (150, 112, 62), 0.92 * fade * (q & (e < 144) & (w_ < -76 + 10 * np.sin(u / 34))))
    trunk = (np.abs(u - 10 - 20 * np.cos(w_ / 60)) < 9 - w_ * 0.03) & (w_ > -92) & (w_ < 46)
    c[:] = mix(c, (74, 52, 34), 0.92 * fade * (q & trunk))
    a, b_ = u - 24, w_ - 46
    leaf = np.zeros(len(u), bool)
    for turn, long_ in ((-78, 92), (-40, 82), (4, 74), (46, 84), (84, 96)):
        d = np.radians(turn)
        along = a * np.sin(d) + b_ * np.cos(d)
        side = a * np.cos(d) - b_ * np.sin(d) + np.sign(turn) * along ** 2 / 190
        leaf |= (along > -4) & (along < long_) & (np.abs(side) < 11 * np.sin(np.clip(along / long_, 0, 1) * np.pi) ** 0.6 + 1.5)
    c[:] = mix(c, (54, 82, 46), 0.92 * fade * (q & leaf & (e < 140)))
    # wings
    for side in (-1, 1):
        k.disc(c, w & (np.sign(x) == side) & (n[:, 1] > 0), x - side * 3180, s - 2880, 415.0, balkenkreuz(False))
        k.disc(c, w & (np.sign(x) == side) & (n[:, 1] < 0), x - side * 3260, s - 2880, 440.0, balkenkreuz(True))
    ink_ = (32, 31, 29)
    k.words(c, f_, 'W.Nr. 10137', r * (s - 7880), h - 1050, 40, ink_, 0.85)
    k.words(c, skin, 'Hier anheben', r * (s - 7560), h - 210, 26, ink_, 0.75)
    k.words(c, w & (n[:, 1] > 0), 'Nicht betreten', -x - 2000, -(s - te + chord * 0.14), 34, (140, 34, 24), 0.8)
    k.words(c, w & (n[:, 1] > 0), 'Nicht betreten', -x + 2000, -(s - te + chord * 0.14), 34, (140, 34, 24), 0.8)
    # ---- soot from the exhausts over the wing's root and the flank; oil under the engine; powder in the troughs
    way = s - 900
    height = np.interp(s, (900, 1950, 2500, 3300, 4600, 6000), (-160, -165, -80, -60, -130, -140))
    k.soot = 0.86 * skin * np.exp(-(((h - height) / (46 + 0.045 * np.maximum(way, 0))) ** 2)) * ss(0, 160, way) * ss(4600, 700, way) * (0.5 + 0.65 * k.mid)
    k.soot = np.maximum(k.soot, 0.70 * w * (n[:, 1] > 0) * np.exp(-(((v - 440) / 150) ** 2)) * ss(4300, 2100, s) * (0.5 + 0.65 * k.mid))
    run = noise(p * (1, 1, 0.09), 34, 50)
    k.soot = np.maximum(k.soot, 0.42 * ss(0.50, 0.80, 0.6 * run + 0.4 * noise(p * (1, 1, 0.07), 80, 51)) * ss(4200, 1800, s) * ss(500, 900, s) * ss(-150, -330, h) * k.body)
    k.soot = np.maximum(k.soot, 0.55 * skin * (h > 380) * np.exp(-(((v - 113) / 42) ** 2)) * ss(900, 1200, s) * ss(1800, 1500, s))
    outlet = np.exp(-(((v - 917) / 330) ** 4)) * w * (n[:, 1] < 0) * ss(3600, 3680, s)
    k.soot = np.maximum(k.soot, 0.35 * outlet * (0.4 + 0.8 * k.mid))
    k.trodden = w & (x < 0) & (v < 900) & (n[:, 1] > 0) & (s > 2500)


def finished(k, own):
    """All of the aeroplane: its own paint, then joints, wear, dirt, shade; and everything that is not painted sheet."""
    p, n, c, kind, piece, noise = k.p, k.n, k.c, k.kind, k.piece, k.noise
    big, mid, fine, grit = k.big, k.mid, k.fine, k.grit
    k.fade = 0.96 - 0.55 * ss(0.62, 0.78, 0.55 * mid + 0.45 * fine)
    k.soot, k.trodden = np.zeros(len(p)), np.zeros(len(p), bool)
    own(k)
    P = k.paint
    up = np.clip(n[:, 1], 0, 1)
    # ---- the sun, the joints, chips down to the metal
    c[P] = mix(c, (172, 160, 134), 0.13 * up * ss(0.3, 0.7, big))[P]
    streak = noise(p * np.where(k.lift[:, None] | k.body[:, None], (1.0, 1.0, 0.10), (1, 0.1, 1)), 30, 6)
    c[P] = (c * (0.90 + 0.18 * streak)[:, None])[P]
    dirt = np.zeros(len(p))
    soft = k.lines
    c[P] = mix(c, (30, 28, 23), 0.74 * soft)[P]
    c[P] = mix(c, (38, 35, 29), 0.42 * k.rivets)[P]
    dirt += 0.30 * ss(0.50, 0.75, 0.6 * streak + 0.4 * mid)
    le = np.zeros(len(p))
    for on, w in ((k.wing, k.shape.WING), (k.tail, k.shape.TAIL)):
        q = np.flatnonzero(on)
        if len(q):
            le[q] = ss(75, 8, k.s[q] - w.at(np.abs(k.x[q]))[0])
    chip = 0.42 * mid + 0.34 * fine + 0.24 * grit
    edge = np.maximum.reduce((le * 0.12, 0.10 * ss(5, 0.5, k.mm), 0.09 * k.trodden, 0.05 * np.minimum(k.lines * 3, 1)))
    c[P] = mix(c, BARE * (0.86 + 0.2 * grit)[:, None], 0.80 * ss(0.675, 0.72, chip + edge) * (0.3 + 0.7 * ss(0.40, 0.62, big + edge)))[P]
    c[P] = mix(c, (44, 40, 33), np.clip(dirt * 0.45, 0, 1))[P]
    much = getattr(k.shape, 'GRIME', 0.0)                  # brown filth in clouds and in streaks along the airflow, as on the game's own
    if much:
        long = noise(p * np.where(k.lift[:, None] | k.body[:, None], (1.0, 1.0, 0.16), (1, 0.16, 1)), 13, 61)
        cloud = 0.40 * big + 0.34 * long + 0.26 * noise(p, 5.2, 62)
        filth = 0.62 * ss(0.46, 0.68, cloud) + 0.34 * ss(0.52, 0.80, 0.55 * streak + 0.45 * fine) * ss(0.38, 0.60, cloud) + 0.22 * np.minimum(k.lines * 2, 1)
        c[P] = mix(c, (66, 49, 28), much * np.clip(filth, 0, 0.8) * (0.55 + 0.45 * (n[:, 1] > -0.4)))[P]
        c[P] = mix(c, (186, 168, 128), much * 0.35 * ss(0.70, 0.78, 0.5 * grit + 0.5 * fine))[P]
    c[P] = mix(c, (24, 22, 20), np.clip(k.soot, 0, 0.9))[P]

    # ---- bare things
    for q, v in BASE.items():
        c[kind == q] = v
    bare = np.isin(kind, list(BASE))
    c[bare] = (c * (0.82 + 0.20 * mid + 0.16 * fine)[:, None])[bare]
    inside = kind == 'Inside'
    c[inside] = (np.array(getattr(k.shape, 'INSIDE', (104, 112, 92)), float) * (0.82 + 0.3 * mid)[:, None])[inside]
    for q, to, much in (('Engine', (178, 176, 170), 0.5), ('Hub', (176, 182, 182), 0.5), ('Steel', (120, 121, 122), 0.5), ('Blade', (104, 110, 114), 0.45), ('Black', (84, 84, 84), 0.4), ('Leather', (140, 104, 72), 0.5), ('Jacket', (0, 0, 0), 0)):
        m = kind == q
        c[m] = mix(c, to, much * ss(4.5, 0.5, k.mm) * ss(0.25, 0.65, mid))[m]
    m = kind == 'Engine'
    c[m] = mix(c, (40, 34, 27), 0.55 * ss(0.45, 0.72, 0.6 * mid + 0.4 * fine))[m]
    m = kind == 'Rust'
    c[m] = mix(c, (48, 43, 40), 0.6 * ss(0.45, 0.7, mid))[m]
    m = kind == 'Jacket'
    if m.any():
        fold = noise(p * (1, 0.6, 1), 26, 12)
        c[m] = (np.array(k.shape.CLOTH, float) * (0.62 + 0.62 * fold)[:, None])[m]
    m = kind == 'Skin'
    c[m] = mix(c, (134, 80, 60), 0.4 * ss(0.4, 0.7, mid))[m]
    m = np.flatnonzero(kind == 'Dial')
    if len(m) and (k.level[m] == 0).any():
        # dials: a ring of strokes and a hand; each knows its own middle from the source
        for x0, h0, r in k.shape.DIALS:
            u, v = k.x[m] - x0, k.h[m] - h0
            e = np.hypot(u, v)
            on = e < r + 1
            q = m[on]
            t = np.degrees(np.arctan2(u[on], v[on]))
            tone = np.full((len(q), 3), 20.0)
            tone[(np.abs((t + 15) % 30 - 15) * np.radians(1) * e[on] < r * 0.05) & (e[on] > r * 0.62) & (e[on] < r * 0.88)] = (206, 204, 184)
            a = np.radians((x0 * 7 + h0 * 3) % 270 - 135)
            tone[(np.abs(u[on] * np.cos(a) - v[on] * np.sin(a)) < r * 0.05) & (u[on] * np.sin(a) + v[on] * np.cos(a) > -r * 0.1) & (e[on] < r * 0.7)] = (226, 220, 190)
            c[q] = tone
    # the blades: yellow tips and the maker's sign
    m = np.flatnonzero(kind == 'Blade')
    if len(m):
        s0, tip = k.shape.AIRSCREW
        r = np.hypot(k.x[m], k.h[m])
        run = noise(p[m], 30, 14)
        c[m] = mix(c[m], (70, 74, 78), 0.35 * ss(0.5, 0.8, run))
        c[m[r > tip - 95]] = getattr(k.shape, 'TIP', (172, 134, 40))
        c[m] = mix(c[m], (176, 140, 60), 0.75 * (k.shape.__name__ == 'macchi_source') * ((np.abs(r - 660) < 62) & (n[m, 2] > 0.2) & (noise(p[m], 60, 15) > 0.36) & (np.abs(k.s[m] - s0) < 26)))
        c[m] = mix(c[m], (128, 130, 128), 0.6 * ss(0.62, 0.72, 0.5 * mid[m] + 0.5 * fine[m]) * ss(400, 1300, r))

    # ---- grime in the corners, light from above
    keep = np.where(np.isin(kind, ('Dial', 'Skin')), 0.3, 1.0)
    c = mix(c, (24, 22, 18), 0.46 * ss(0.55, 0.10, k.ao) * keep)
    c *= ((0.38 + 0.62 * np.clip(k.ao, 0, 1)) * (0.97 + 0.11 * n[:, 1]))[:, None]
    gloss = np.clip(n @ np.array((-0.3, 0.88, 0.36)), 0, 1) ** 9 * k.ao
    c += (gloss * np.where(P, 10, np.where(bare, 8, 3)))[:, None]
    return c


def blurred(size, tip, tone, spinner):
    """The turning propeller: colour and opacity (0 to 1), three faint fans and the tips' ring. The square is 2.1 tips wide."""
    q = (np.arange(size) + 0.5) / size * 2 - 1
    u, v = np.meshgrid(q, q)
    e = np.hypot(u, v) * 1.05
    t = np.degrees(np.arctan2(u, v)) % 120
    fan = np.exp(-(t / 26.0)) + np.exp(-((120 - t) / 7.0))
    a = (0.13 + 0.30 * np.clip(fan, 0, 1)) * ss(1.0, 0.985, e) * (0.60 + 0.40 * ss(1.0, 0.3, e)) * ss(spinner * 0.6, spinner * 1.1, e)
    c = np.ones((size, size, 3)) * np.array(tone, float)
    ring = ss(0.925, 0.94, e)
    c = c * (1 - ring[..., None]) + np.array(tip, float) * ring[..., None]
    return c / 255, np.clip(a, 0, 1)


def glass(size):
    """Perspex: colour and opacity."""
    import paint
    y, x = np.meshgrid(np.arange(size), np.arange(size), indexing='ij')
    p = np.stack((x, y, x * 0), -1).reshape(-1, 3) / size
    a = paint.noise(p * (1, 5, 1), 5, 1).reshape(size, size)
    b = paint.noise(p, 40, 2).reshape(size, size)
    tone = np.array((128.0, 146, 156)) * (0.92 + 0.16 * a)[..., None]
    return tone / 255, 0.20 + 0.10 * ss(0.45, 0.8, a) + 0.05 * ss(0.6, 0.8, b)


def painted(shape):
    own = {'macchi_source': macchi, 'bf109_source': globals().get('messerschmitt')}[shape.__name__]
    return lambda p, n, ids, names, ao, d, noise, letters, look: finished(Skin(shape, p, n, ids, names, ao, d, noise, letters), own)
