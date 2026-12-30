"""woods.py : one wood look for every family of guns.

Why colours are given as the finished texture's middle colour: the game shows red 5 to 14 % stronger than green, and wood that is red AND strong looks bright and
cheap on the screen. The No.4's wood (70, 47, 30) is the yardstick: colourfulness / lightness 0.78 in the game's light; the red guns had 1.1 to 1.4. Keep below about 1.0."""
import numpy as np

# middle colour of the wood in the finished first-person texture
LOOK = {
    "no5": (72, 48, 30),            # chocolate as the No.4, a little warmer
    "smle": (62, 41, 25),           # chocolate, older and darker, golden
    "delisle": (59, 37, 23),        # chocolate, darkest, a trace of red
    "g43": (81, 54, 30),            # honey and ochre, open pale grain
    "k98k": (75, 54, 36),           # laminated beech: grey-yellow brown with bands
    "mosin": (65, 38, 20),          # birch under orange shellac, dark streaks; at (83, 46, 22) it glowed orange in the sun
}
LOOK.update({                       # 2026-12-28, the rest
    "garand": (46, 31, 25),         # very dark plum brown
    "springfield": (57, 38, 30),    # flat red-brown, matt
    "m1": (57, 38, 25), "m1a1": (49, 33, 23), "m2": (61, 43, 27),      # carbines: warm brown, no red (at (63, 37, 25) they were loud again); the paratroopers' darker, the M2 golden
    "th_m1a1": (56, 30, 25), "th_m1928": (53, 28, 21),                 # Thompsons: dark burgundy
    "bar": (52, 36, 26),            # greyed walnut
    "dp28": (70, 44, 23),           # golden amber, the lighter sister of the Mosin
    "zb26": (47, 34, 27),           # dark grey-brown
    "bren1": (58, 39, 26), "bren3": (49, 35, 25),                      # chocolate as the Lee-Enfields, darker
    "sten5": (40, 28, 22), "sten6": (47, 32, 24),                      # nearly black-brown
    "mp44": (62, 43, 31),           # plain brown
    "drilling": (68, 41, 21),       # figured walnut, varnished: gold with dark flames
    "arisaka": (44, 25, 19),        # dark lacquer, nearly black plum
    "type100": (76, 47, 29),        # orange brown, black round the steel; lower board of the butt lighter
    "type99": (66, 43, 28), "type99h": (80, 49, 28),              # warm brown; the carrying handle more orange
    "carcano": (76, 50, 36),        # rosy beech with short dark flecks
    "carcano91": (74, 43, 27),      # the long M91: warm red-amber walnut with dark figure
    "beretta": (66, 41, 28),        # red-brown beech, short pale flecks across the grain
    "fm2429": (60, 35, 25),         # dark mahogany red-brown with darker streaks
    "mas38": (72, 48, 27), "mas38g": (62, 36, 23),                     # golden walnut with dark figure; the grip redder
    "svt40": (72, 41, 21),          # birch as the Mosin's, its shellac thicker and a little more orange
    "mas36": (78, 56, 39),          # light tan, sandy; pale beside all others
})
CARRIED = 1.18                      # the carried texture is this much lighter than the first-person one


def settle(W, kind, carried=False, gain=1.0, on=None):
    """Colours W brought to the family's middle colour, light and dark places kept; `gain`: the factor paint.py puts on the whole texture afterwards (GAIN).
    Call it before `used_wood`, so that dirt and bare edges keep their own colours, and once more after it for the small rest."""
    m = np.median(W if on is None else W[on], 0)
    return W * (np.array(LOOK[kind], float) * (CARRIED if carried else 1.0) / gain / np.maximum(m, 1.0))


def worn(W, kind, carried, gain, P, n, AO, d, noise, seed, on=None, shade=1.0, **kw):
    """The family's colour, then a soldier's use (`surf.used_wood` with its own arguments), then the small rest of the colour. `shade`: this piece a little lighter or darker."""
    import surf as SF
    return settle(SF.used_wood(settle(W, kind, carried, gain, on) * shade, P, n, AO, d, noise, seed, **kw), kind, carried, gain, on) * shade


def streaks(W, P, noise, seed, amount=.5, wide=30, fine=105, lo=.42, hi=.66):
    """Long dark streaks along the gun: stain that soaked in unevenly (birch), or strong figure (walnut)."""
    k = 0.5 * noise(P * (1, 1, .30), wide, seed) + 0.5 * noise(P * (1, 1, .09), fine, seed + 1)
    t = np.clip((k - lo) / (hi - lo), 0, 1)
    return W * (1 - (t * t * (3 - 2 * t))[:, None] * amount * np.array([.88, 1.0, 1.02]))


def pale_grain(W, q, noise, seed, amount=.35, colour=(1.30, 1.27, 1.18)):
    """Thin pale lines along the grain (open pores with the stain rubbed out). q: points with z along the grain, metres."""
    a = noise(q * (1, 1, .030), 620, seed)
    b = noise(q * (1, 1, .10), 60, seed + 1)
    k = (np.clip((a - .60) / .16, 0, 1) * np.clip((b - .35) / .3, 0, 1) * amount)[:, None]
    return W * (1 - k) + W * np.array(colour) * 1.25 * k
