"""mills36.py : Base-game WW2 British Mills Bomb No. 36M (A1 stock remakes of w_No36a & w_No36b) built with Sculta.
  - no36a : Red-band HE Fragmentation Mills Bomb No. 36M -> w_No36aFPV.4ds / w_No36a.4ds (W_M36AFPV.BMP / W_M36AW.BMP)
  - no36b : Blue-band variant Mills Bomb No. 36M         -> w_No36bFPV.4ds / w_No36b.4ds (W_M36BFPV.BMP / W_M36BW.BMP)

Calibrated 1:1 to stock w_No36aFPV.4ds, w_No36a.4ds, and #FPV69GBIdle1 / #FPV69GShot animated frames:
  - fpv_weapon : 48-block cast-iron pineapple body, striker-guide bridge, slotted brass side filler & bottom base plugs
  - packa      : Stamped curved sheet-steel fly-off safety lever (spoon) on -Z side (held down by right fingers!)
  - zavlacka   : Folded steel split cotter pin through striker bridge ears at (y = +40.2, z = -14.8)
  - kolecko    : Round wire steel pull ring linked through cotter pin at (-18.5, +40.2, -14.8) for left index finger pull!

Set environment variable MILLS_VARIANT=no36a|no36b to choose paint band (geometry is shared).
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

VARIANT = os.environ.get("MILLS_VARIANT", "no36a").lower()
assert VARIANT in ("no36a", "no36b"), f"Unknown MILLS_VARIANT={VARIANT!r}"

# Baker settings (read by tools/bake.py)
WEIGHTED = True
UVANGLE = 66
UVMARGIN = 0.0016
UVPACK = "ADD"                  # "FRACTION" searches for minutes on some meshes
WORLD_LODS = 4
FLAT = ()
FLATCOL = (12, 12, 13)


def _id(p, n):
    return np.array(p, float), np.array(n, float)


_WLD_ROOTS = {"no36a": "w_No36a", "no36b": "w_No36b"}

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
# Game axes: X right, Y up (grenade vertical axis!), Z forward
# Sculta axes: X = game Z, Y = -game X, Z = game Y!
# Therefore, a native Sculta `loft([...])` with NO rotation has its loft axis along Sculta Z = GAME +Y (vertical)!

def ccw(p):
    p = [tuple(q) for q in p]
    area = sum(p[i - 1][0] * p[i][1] - p[i][0] * p[i - 1][1] for i in range(len(p)))
    return p if area > 0 else p[::-1]


def rg(h, p):
    return "(%.4f,[%s])" % (h, ",".join("(%.4f,%.4f)" % q for q in ccw(p)))


ACR = " | rot(90,0,0)"
ALG = " | rot(90,0,90)"


def vertical(R):
    """Loft along game +Y (Sculta +Z): R = [(y_mm, [(game_x, game_z), ...])].
    Maps (game_x, game_z) -> (sculta_x = game_z, sculta_y = -game_x).
    """
    return "loft([%s])" % ",".join(rg(y, [(z, -x) for x, z in p]) for y, p in sorted(R, key=lambda r: r[0]))


def across(R):
    return "loft([%s])" % ",".join(rg(h, p) for h, p in sorted(R, key=lambda r: r[0])) + ACR


def along(R):
    return "loft([%s])" % ",".join(rg(z, [(-x, y) for x, y in p]) for z, p in sorted(R, key=lambda r: r[0])) + ALG


def circ(u, v, r, n=28, o=0.5):
    return [(u + r * math.cos((j + o) * 2 * math.pi / n), v + r * math.sin((j + o) * 2 * math.pi / n)) for j in range(n)]


def body_zy(pts_zy, x0, x1, b=0.45):
    if b > 0:
        return across([
            (x0, SH.inset(pts_zy, b)),
            (x0 + b, pts_zy),
            (x1 - b, pts_zy),
            (x1, SH.inset(pts_zy, b)),
        ])
    return across([(x0, pts_zy), (x1, pts_zy)])


def tube_game(pts_xyz, r=1.4, segs=12):
    """Swept Sculta tube from game-axis (x, y, z) points -> Sculta (z, -x, y)."""
    return "tube([%s],r=%.3f,segs=%d)" % (
        ",".join("(%.3f,%.3f,%.3f)" % (z, -x, y) for x, y, z in pts_xyz), r, segs
    )


# --------------------------------------------------------------------------- shape, traced from two photos on Wikimedia Commons:
# "Mills N°36 PGM" (front, 0.188 mm a pixel) and "N°5-MkII N°23-MkII N°36-MkI" (side); the bare casting "Brut de fonderie-01" for the lugs

PROFILE = [(-48.5, 16.6), (-46.0, 17.6), (-40.0, 18.4), (-36.5, 20.4), (-31.5, 23.6), (-24.5, 27.0), (-16.5, 29.2), (-5.0, 30.7), (5.0, 30.9),
           (15.0, 30.0), (24.0, 28.2), (31.0, 25.8), (36.5, 22.4), (40.0, 18.2), (42.0, 13.0)]
R = CA.radius(PROFILE)
ROWS = [-31.0, -9.5, 13.5]                    # the three level grooves
Y_LO, Y_HI = -41.5, 33.0                     # ends of the upright grooves
FILL = (26.6, 25.5, 24.0)                    # filler screw on +z: distance from the axis, height, how far it looks up (degrees)


def _keep(a, y):
    """No grooves round the filler screw."""
    a = abs((a + math.pi) % (2 * math.pi) - math.pi)
    return 1.0 - (1.0 - min(max((a - 0.62) / 0.16, 0.0), 1.0)) * min(max((y - 14.5) / 2.0, 0.0), 1.0)


LUG = [(3.5, 36.0), (3.5, 48.6), (-3.0, 49.4), (-6.0, 48.0), (-7.8, 46.2), (-9.4, 47.6), (-10.4, 52.6), (-12.5, 53.6), (-23.0, 53.0), (-25.6, 51.2), (-26.0, 47.0), (-24.4, 42.0), (-22.0, 35.0)]
LEVER = [(1.5, 47.4), (-8.0, 48.4), (-16.5, 47.8), (-23.0, 44.2), (-27.4, 37.0), (-30.3, 26.0), (-32.0, 13.0), (-32.4, 0.0), (-31.7, -12.0), (-30.3, -23.0), (-29.8, -29.0), (-30.8, -34.0)]


def ring_wire(n, r, segs):
    """The pull ring, where the stock animation holds it."""
    t = math.radians(14.0)
    a = [i * math.radians(352.0) / (n - 1) for i in range(n)]
    return tube_game([(-19.2 + 14 * math.cos(q) * math.sin(t), 39.2 + 14 * math.sin(q), -15.6 + 14 * math.cos(q) * math.cos(t)) for q in a], r=r, segs=segs)


def script():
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

    def tilted(R_):
        """Turned part [(distance outwards, radius), ...] on the axis of the filler screw."""
        z, y, up = FILL
        return "loft([%s]) | rot(0,%.2f,0) | move(%.3f,0,%.3f)" % (",".join(rg(h, circ(0, 0, r, 32)) for h, r in R_), 90 - up, z, y)

    # 1. cast body: 12 columns, three level grooves
    ys = [-48.5, -47.6, -46.0, -43.5, -41.5, -39.5, -37.0, -34.5, -27.5, -24.0, -20.0, -16.0, -13.0, -5.5, -1.0, 3.0, 6.5, 10.0, 17.5, 21.5, 25.5, 29.0, 31.0, 33.0, 35.0, 37.0, 39.0, 40.6, 42.0]
    part("body", vertical(CA.blocks(R, ROWS, 12, 1.75, 0.35, 2.1, Y_LO, Y_HI, ys, phase=math.pi / 12, keep=_keep)), vertical([(-52.0, circ(0, 0, 14.6, 36)), (-47.0, circ(0, 0, 14.6, 36))]))
    # rim of the filler hole and its brass screw
    part("body", tilted([(-9.0, 11.8), (0.6, 11.0), (2.2, 10.3), (3.0, 9.5)]), tilted([(1.6, 8.0), (6.0, 8.0)]))
    z, y, up = FILL
    part("brass", tilted([(-2.0, 7.8), (2.0, 7.8), (2.5, 7.3)]), "box(3.0,20.0,1.7) | rot(20,0,0) | rot(0,%.2f,0) | move(%.3f,0,%.3f)" % (-up, z + 3.2 * math.cos(math.radians(up)), y + 3.2 * math.sin(math.radians(up))))

    # 2. the two lugs with the hole for the pin, the striker between them
    hole = across([(-16.0, circ(-14.8, 40.2, 2.1, 16)), (16.0, circ(-14.8, 40.2, 2.1, 16))])
    lug = CA.smooth(LUG, 2)[:-1]
    for s in (-1, 1):
        part("bridge", body_zy(lug, *sorted((s * 6.3, s * 11.4)), b=0.9), hole)
    part("striker", vertical([(36.0, circ(0, 0, 4.1, 24)), (52.6, circ(0, 0, 4.1, 24)), (54.4, circ(0, 0, 3.5, 24)), (55.6, circ(0, 0, 2.2, 24)), (56.0, circ(0, 0, 0.8, 24))]))

    # 3. base plug with its milled rim and slot
    teeth = lambda r0, r1: [((r1 if j % 4 < 2 else r0) * math.cos((j + .5) * math.pi / 60), (r1 if j % 4 < 2 else r0) * math.sin((j + .5) * math.pi / 60)) for j in range(120)]
    part("brass", vertical([(-51.8, teeth(12.6, 12.6)), (-51.2, teeth(13.1, 14.0)), (-46.6, teeth(13.1, 14.0))]), "box(3.2,40.0,3.0) | move(0,0,-52.0)")

    # 4. the lever, a curved strip: narrow between the lugs, wide below them (`packa`)
    part("spoon", across(CA.plate(LEVER, 1.6, 5.7, 0.35, n=5)))
    part("spoon", across(CA.plate(LEVER[4:], 1.7, 8.4, 1.25, round_=2.6, n=9)))

    # 5. split pin (`zavlacka`) and ring (`kolecko`), on the stock axes
    part("pin", tube_game([(12.8, 41.6, -14.8), (6.0, 41.1, -14.8), (-14.5, 41.1, -14.8), (-17.8, 42.6, -14.8), (-20.4, 41.8, -14.8), (-21.2, 40.2, -14.8), (-20.4, 38.6, -14.8),
                           (-17.8, 37.8, -14.8), (-14.5, 39.3, -14.8), (6.0, 39.3, -14.8), (12.8, 38.4, -14.8)], r=0.90, segs=10))
    part("ring", ring_wire(40, 1.35, 12))
    return "\n".join(T) + "\n"


def script_world(level):
    """Carried model, four levels."""
    T = ['units("mm")']
    N = {}

    def part(name, e):
        N[name] = N.get(name, 0) + 1
        T.append("%s_%d = %s" % (name, N[name], e))

    if level == 0:
        ys = [-48.5, -40.0, -31.0, -20.0, -9.5, 2.0, 13.5, 24.0, 33.0, 38.5, 42.0]
        part("body", vertical(CA.blocks(R, ROWS, 12, 1.75, 0.0, 2.4, Y_LO, Y_HI, ys, phase=math.pi / 12, keep=_keep, fine=0)))
    else:
        ys = ([-48.5, -40.0, -28.0, -12.0, 5.0, 22.0, 35.0, 42.0], [-48.5, -36.0, -14.0, 12.0, 33.0, 42.0], [-48.5, -22.0, 14.0, 42.0])[level - 1]
        part("body", vertical([(y, circ(0.0, 0.0, R(y), (14, 10, 7)[level - 1])) for y in ys]))
    lug = [(3.5, 38.0), (3.5, 49.0), (-7.0, 47.0), (-10.4, 53.4), (-25.0, 52.5), (-26.0, 46.0), (-22.0, 37.0)]
    for x0, x1 in ([(-11.4, -6.3), (6.3, 11.4)] if level < 2 else [(-11.0, 11.0)]):
        part("bridge", body_zy(lug if level < 2 else [lug[0], (3.5, 51.0), lug[4], lug[6]], x0, x1, b=0.0))
    if level < 2:
        part("striker", vertical([(38.0, circ(0, 0, 4.1, 8)), (55.5, circ(0, 0, 3.4, 8))]))
        part("brass", "loft([%s]) | rot(0,%.2f,0) | move(%.3f,0,%.3f)" % (",".join(rg(h, circ(0, 0, r, (12, 8)[level])) for h, r in ((-6.0, 11.6), (2.4, 10.6))), 90 - FILL[2], FILL[0], FILL[1]))
        part("ring", ring_wire((16, 10)[level], 1.5, (5, 4)[level]))
    if level < 3:
        part("spoon", across(CA.plate(LEVER[4::2] if level else LEVER[4:], 1.8, 8.2, 1.0, n=(4, 2, 2)[level], k=1)))
    if level == 0:
        part("spoon", across(CA.plate(LEVER[1:6:2], 1.8, 5.6, 0.0, n=2, k=2)))
        part("brass", vertical([(-51.4, circ(0, 0, 13.8, 14)), (-48.0, circ(0, 0, 13.8, 14))]))
    return "\n".join(T) + "\n"


# --------------------------------------------------------------------------- Build hook

def build(level):
    import sculta as SC
    glb = _HERE / "work" / ("mills36.glb" if level < 0 else f"mills36_lod{level}.glb")
    return [Part(n, v, f) for n, v, f in SC.load(str(glb))]


# --------------------------------------------------------------------------- Procedural RH-grade Mills Bomb No. 36M paint

def paint(p, n, ids, names, AO, edge, noise):
    """Authentic WW2 British Mills Bomb No. 36M finishes:
    - Coarse sand-cast pebbled dark olive-charcoal cast iron w/ dusty rust patina in the 48-block grooves
    - Hand-painted chipped identification band around center belt:
        * no36a: wartime matte crimson-red HE band (w/ thin green/red filling marks)
        * no36b: wartime matte cobalt-blue band (matching stock w_No36b)
    - Tarnished aged brass side filler screw & slotted bottom base plug
    - Oiled/galvanized stamped sheet-steel safety spoon, split cotter pin & wire pull ring!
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
    is_brass  = is_("brass")
    is_spoon  = is_("spoon", "bridge")
    is_pin    = is_("pin", "ring", "striker")

    c = np.zeros(p.shape)
    # cast iron under brown-black shellac, as on the photos; lever and lugs under the same shellac, worn thinner
    c[is_body]  = (56, 45, 39)
    c[is_spoon] = (62, 54, 48)
    c[is_pin]   = (124, 128, 132) # steel cotter pin & wire pull ring
    c[is_brass] = (158, 132, 74)  # tarnished machined brass filler & base plugs

    glb = _HERE / "work" / "mills36.glb"
    P_parts = [type("P", (), {"v": v, "f": f})() for _, v, f in SC.load(str(glb))]
    d = SF.edges(str(_HERE), P_parts, p, deg=22, reach=0.0014)

    # Apply multi-layer RH brushed/cast metal shader to steel & spoon parts
    d_iron = CA.cast_wear(d, AO, is_body, p, noise)
    c0 = c
    c = SF.metal(c0, p, n, AO, d_iron, noise, ~is_brass, sheen=1.5, keep=show.kept)
    show.steel(~is_brass, c0, .50, AO)

    # --- Cast-iron pineapple pebble grain, rusty groove dirt & chipped painted identification band! ---
    if is_body.any():
        pb, nb, aob, db = p[is_body], n[is_body], AO[is_body], d[is_body]
        yb = pb[:, 1]
        # Coarse sand-cast iron pitting texture
        pebble = 0.88 + 0.22 * noise(pb, 900, 3)
        cb = c[is_body] * pebble[:, None]
        # Subtle warm oxide/dust patina settled deep inside the segmentation grooves (low AO!)
        in_groove = np.clip((0.55 - aob) / 0.35, 0.0, 1.0)
        rust = np.array([62.0, 44.0, 30.0]) * (0.7 + 0.5 * noise(pb, 220, 2))[:, None]
        cb = cb * (1.0 - 0.50 * in_groove[:, None]) + rust * (0.50 * in_groove[:, None])
        # red filling mark round the top, seen on both photos
        top_ = SF.ss(0.0345, 0.0355, yb + (noise(pb, 95, 6) - 0.5) * 0.0016) * SF.ss(0.0392, 0.0384, yb) * SF.ss(0.30, 0.42, noise(pb, 260, 4))
        cb = cb * (1 - 0.75 * top_[:, None]) + np.array([128.0, 34.0, 26.0]) * (0.4 + 0.6 * aob)[:, None] * 0.75 * top_[:, None]

        # Hand-painted chipped identification band around center belt (y in [-18, +18] mm)!
        band_col = np.array([148.0, 34.0, 28.0]) if VARIANT == "no36a" else np.array([34.0, 56.0, 146.0])
        # Slight hand-brushed wavy top/bottom paint edge + realistic edge chipping on raised cast block corners!
        wobble = (noise(pb, 95, 2) - 0.5) * 0.0022
        in_band = (yb > -0.0062 + wobble) & (yb < +0.0100 + wobble)          # one row of blocks
        # Chip paint off sharp convex edges & random wear spots
        chip_n = noise(pb, 140, 3)
        paint_mask = in_band & ~((db < 0.0009) & (chip_n > 0.42)) & (0.6 * chip_n + 0.4 * noise(pb, 520, 5) > 0.33) & (aob > 0.45)
        if paint_mask.any():
            pm_var = 0.84 + 0.30 * noise(pb[paint_mask], 320, 2)
            p_rgb = band_col[None, :] * pm_var[:, None] * (0.38 + 0.62 * aob[paint_mask])[:, None]
            cb[paint_mask] = cb[paint_mask] * 0.18 + p_rgb * 0.82

        c[is_body] = np.clip(cb, 0, 255)
        show.dull(is_body, (1 - .6 * in_groove) * (1 - .4 * paint_mask))
        show.deeper(is_body, .07 * (1.10 - pebble) / .22 - .04 * paint_mask)                          # the cast skin, and the paint on it

    # --- Tarnished machined brass side filler plug & bottom No. 36M base plug ---
    if is_brass.any():
        pbr, nbr, aobr, dbr = p[is_brass], n[is_brass], AO[is_brass], d[is_brass]
        pat = 0.78 + 0.38 * noise(pbr, 240, 3)
        ew = np.exp(-dbr / 0.0014) * 32.0
        spec = np.power(np.clip(np.abs(nbr[:, 1]) * 0.5 + np.abs(nbr[:, 2]) * 0.5, 0.0, 1.0), 4.0) * 28.0
        c[is_brass] = np.clip((np.array([140.0, 112.0, 64.0]) * pat[:, None] + ew[:, None] + spec[:, None]) * (0.42 + 0.58 * aobr)[:, None], 0, 255)
        show.brass(is_brass, np.broadcast_to([140., 112, 64], (len(pbr), 3)), p, AO, noise)
        show.dull(is_brass, .7)

    return c
