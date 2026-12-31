"""type97.py : Base-game WW2 Japanese Type 97 Fragmentation Grenade (A1 remake of w_97typeFPV.4ds / w_97type.4ds).

Calibrated to Type_97_grenade.jpg and matched 1:1 to stock w_97typeFPV.4ds,
w_97type.4ds, and #FPVGren97Idle1 / #FPVGren97Shot animated frames:
  - fpv_weapon : 50-block (10x5) cast-iron cylindrical pineapple body w/ flanged rims & tall slotted brass fuze/cap!
  - zavlacka   : Steel safety fork pin through brass striker cap at y = +136.8 mm, z in [-39.7, +19.6]
  - provazek   : Braided hemp/cotton pull-cord loop hanging from fork eyelet at (0.2, 110..138, -47..-30)
"""
import math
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

# Baker settings (read by tools/bake.py)
WEIGHTED = True
UVANGLE = 66
UVMARGIN = 0.0016
UVPACK = "ADD"                  # "FRACTION" searches for minutes on some meshes
WORLD_LODS = 4
FLAT = ("core",)
FLATCOL = (12, 12, 13)


def _id(p, n):
    return np.array(p, float), np.array(n, float)


FRAMES = {
    "fpv": (
        _id,
        {
            "fpv_weapon": None,
            "zavlacka": ["pin"],
            "provazek": ["cord"],
        },
    ),
    "world": (_id, {"w_97type": None}),
}


# --------------------------------------------------------------------------- Sculta-Pipe geometry helpers (direct mm)

def ccw(p):
    p = [tuple(q) for q in p]
    area = sum(p[i - 1][0] * p[i][1] - p[i][0] * p[i - 1][1] for i in range(len(p)))
    return p if area > 0 else p[::-1]


def rg(h, p):
    return "(%.4f,[%s])" % (h, ",".join("(%.4f,%.4f)" % q for q in ccw(p)))


def vertical(R):
    """Loft along game +Y (Sculta +Z): R = [(y_mm, [(game_x, game_z), ...])]."""
    return "loft([%s])" % ",".join(rg(y, [(z, -x) for x, z in p]) for y, p in sorted(R, key=lambda r: r[0]))


def circ(r, n=32, o=0.5):
    return [(r * math.cos((j + o) * 2 * math.pi / n), r * math.sin((j + o) * 2 * math.pi / n)) for j in range(n)]


def turn_y(prof, n=32):
    return vertical([(y, circ(r, n)) for y, r in prof])


def tube_game(pts_xyz, r=1.4, segs=10):
    return "tube([%s],r=%.3f,segs=%d)" % (
        ",".join("(%.3f,%.3f,%.3f)" % (z, -x, y) for x, y, z in pts_xyz), r, segs
    )


# --------------------------------------------------------------------------- Type 97 Cylindrical Cast-Iron Profile

# traced from Type_97_grenade.jpg: 0.263 mm a pixel of the scan, the rims then have the 40.4 mm of the stock model
T97 = [(-9.5, 20.6), (-9.0, 21.8), (-7.6, 23.4), (0.0, 31.6), (5.6, 37.6), (7.0, 39.4), (8.4, 40.2), (9.8, 40.1), (11.0, 39.2), (12.6, 37.9), (15.0, 37.6), (74.0, 37.6), (76.4, 37.9), (78.0, 39.2),
       (79.4, 40.1), (81.0, 40.3), (82.6, 39.5), (84.0, 38.0), (89.0, 33.6), (92.4, 30.8), (93.6, 30.2), (96.6, 29.8), (97.6, 29.2), (98.0, 28.2)]
T97_ROWS = [21.5, 34.5, 47.5, 60.2, 72.6]


def t97_r(y):
    return float(np.interp(y, [q[0] for q in T97], [q[1] for q in T97]))


CORD_Z = -45.5                              # the pull cord hangs from the eye of the pin, clear of the rim


def across_x(r, y):
    """A hole through the fuze along x."""
    q = ",".join("(%.3f,%.3f)" % (r * math.cos(j * math.pi / 7), y + r * math.sin(j * math.pi / 7)) for j in range(14))
    return "loft([(-20.0,[%s]),(20.0,[%s])]) | rot(90,0,0)" % (q, q)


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

    # 1. cast body, 10 columns of 5 blocks with rounded edges between two rims
    ys = [q[0] for q in T97] + [28.0, 41.0, 53.8, 66.4, 16.8]
    base = turn_y([(-11.5, 13.5), (-8.0, 13.5)], 40)
    part("body", vertical(CA.blocks(t97_r, T97_ROWS, 10, 1.9, 0.9, 3.1, 12.4, 76.0, ys, phase=math.pi / 10)), base)
    part("body", turn_y([(-9.2, 12.6), (-8.8, 13.1), (-7.0, 13.1)], 36))

    # 2. slim brass fuze: round waist, a slot for the pin near the top, a small hole at the foot
    slot = "box(3.6,40.0,13.0) | move(0,0,134.6)"
    foot = across_x(1.3, 104.4)
    part("fuze", turn_y([(97.0, 13.4), (98.8, 13.4), (99.4, 12.4), (100.0, 11.2), (101.0, 11.0), (118.4, 11.4), (120.4, 11.2), (121.8, 10.3), (122.6, 10.1), (123.6, 10.4), (125.2, 11.4), (143.0, 11.5), (144.6, 11.1), (145.4, 10.0)], 48),
         turn_y([(103.0, 9.2), (143.0, 9.2)], 28), slot, foot, "box(0.5,40.0,17.0) | move(0,0,113.5)")
    part("core", turn_y([(102.0, 8.6), (143.4, 8.6)], 24))
    part("fuze", turn_y([(128.0, 9.0), (131.6, 9.0)], 24))

    # =========================================================================
    # 3. ANIMATED SAFETY FORK PIN (`zavlacka` -> part name "pin")
    #    Matched 1:1 to animated stock `zavlacka`: x in [-10.3,+10.6], y=+136.8, z in [-39.7,+19.6]!
    # =========================================================================
    # Authentic Japanese Type 97 twin-pronged U-fork safety pin:
    # Prongs pass through striker cap at y = +136.8 mm from z = +19.5 back to eyelet at z = -39.5!
    pin_pts = [
        ( 4.6, 136.8, +19.4), ( 4.4, 136.8, -14.0), ( 2.2, 136.8, -28.0),
        ( 3.2, 136.8, -36.5), ( 2.4, 136.8, -39.6), ( 0.2, 136.8, -40.5),
        (-2.0, 136.8, -39.6), (-2.8, 136.8, -36.5), (-1.8, 136.8, -28.0),
        (-4.0, 136.8, -14.0), (-4.2, 136.8, +19.4),
    ]
    part("pin", tube_game(pin_pts, r=1.05, segs=10))

    # =========================================================================
    # 4. ANIMATED BRAIDED HEMP PULL CORD LOOP (`provazek` -> part name "cord")
    #    Matched 1:1 to animated stock `provazek`: x in [-1.2,+1.6], y in [+109.5,+139.7], z in [-47.4,-29.0]!
    #    Linked cleanly through the fork pin eyelet at (0.2, 136.8, -39.5) so left fingers pinch & pull it!
    # =========================================================================
    # two strands laid round each other, down to a tassel
    for ph in (0.0, math.pi):
        q = [(0.2, 137.6, -36.8), (0.2 + 2.6 * math.cos(ph), 139.4, -39.4)]
        for i in range(25):
            t = i / 24
            q.append((0.2 + 1.45 * math.cos(ph + 11.0 * t), 137.0 - 31.5 * t, -41.4 + (CORD_Z + 41.4) * min(1.0, 2.2 * t) + 1.45 * math.sin(ph + 11.0 * t)))
        part("cord", tube_game(q, r=1.45, segs=9))
    part("cord", "%s | move(%.3f,-0.2,14.5)" % (turn_y([(74.0, 2.6), (74.6, 4.2), (80.0, 4.6), (85.0, 4.1), (88.0, 3.0), (89.4, 3.2), (91.4, 3.0), (92.4, 1.8)], 16), CORD_Z))

    return "\n".join(T) + "\n"


# --------------------------------------------------------------------------- Clean solid 4-LOD carried world meshes

def script_world(level):
    """Watertight 4-LOD carried world meshes (~860t / ~420t / ~190t / ~95t)."""
    T = ['units("mm")']
    N = {}

    def tmp(e):
        N["_"] = N.get("_", 0) + 1
        T.append("_w%d = %s" % (N["_"], e))
        return "_w%d" % N["_"]

    def part(name, e, *cuts):
        N[name] = N.get(name, 0) + 1
        b_ = tmp(e)
        T.append("%s_%d = %s" % (name, N[name], b_) + "".join(" | cut(%s)" % tmp(c) for c in cuts))

    if level == 0:
        ys = [-9.5, 6.4, 9.0, 13.4, 28.0, 41.0, 53.8, 66.4, 76.8, 80.2, 83.4, 93.0, 98.0]
        part("body", vertical(CA.blocks(t97_r, T97_ROWS, 10, 1.9, 0.0, 3.0, 12.4, 76.0, ys, phase=math.pi / 10, fine=0)))
    else:
        ys = ([-9.5, 8.0, 14.0, 75.0, 81.0, 93.0, 98.0], [-9.5, 9.0, 81.0, 98.0], [-9.5, 9.0, 81.0, 98.0])[level - 1]
        part("body", vertical([(y, circ(t97_r(y), (16, 11, 8)[level - 1])) for y in ys]))
    n_f = (16, 10, 7, 5)[level]
    part("fuze", turn_y([(97.0, 11.4), (118.6, 11.4), (122.4, 10.2), (126.0, 11.5), (145.0, 11.2)] if level == 0 else [(97.0, 11.4), (145.0, 11.3)], n_f))
    if level <= 1:
        part("pin", tube_game([(0.2, 136.8, +18.0), (0.2, 136.8, -39.0)], r=1.4, segs=5))
        part("cord", tube_game([(0.2, 138.0, -37.5), (0.2, 128.0, -43.0), (0.2, 117.0, CORD_Z), (0.2, 105.0, CORD_Z)][:: 1 if level == 0 else 3], r=2.3, segs=5))
        part("cord", "%s | move(%.3f,-0.2,14.5)" % (turn_y([(74.0, 3.0), (80.0, 4.8), (92.0, 2.6)], 7), CORD_Z))

    return "\n".join(T) + "\n"


# --------------------------------------------------------------------------- Build hook

def build(level):
    import sculta as SC
    glb = _HERE / "work" / ("type97.glb" if level < 0 else f"type97_lod{level}.glb")
    return [Part(n, v, f) for n, v, f in SC.load(str(glb))]


# --------------------------------------------------------------------------- Procedural RH-grade Type 97 paint

def paint(p, n, ids, names, AO, edge, noise):
    """Authentic WW2 Imperial Japanese Army Type 97 Fragmentation Grenade finish:
    - Coarse blackened/lacquered dark charcoal cast-iron 50-block cylindrical body w/ earthy jungle rust in deep grooves
    - Subtle worn crimson-red wartime filling band around the top chamfer shoulder
    - Warm tarnished machined brass tall slotted striker cap & fuze body w/ fine lathe turning lines
    - Weathered dark steel fork pin & natural braided off-white/khaki hemp pull cord!
    """
    import surf as SF
    import surface_maps
    import sculta as SC

    noise = SF.par(noise)
    show = surface_maps.Shown(globals().get("SHOWN"))                                                            # for the normal and the specular map (tools/hand_maps.py)

    def is_(*q):
        return np.isin(ids, [names.index(s) for s in q if s in names])

    x, y, z = p[..., 0], p[..., 1], p[..., 2]
    is_body = is_("body")
    is_fuze = is_("fuze")
    is_pin  = is_("pin")
    is_cord = is_("cord")
    is_core = is_("core")

    c = np.zeros(p.shape)
    c[is_body] = (38, 40, 40)        # lacquered dark charcoal Japanese cast iron
    c[is_pin]  = (118, 122, 128)     # galvanized steel safety fork pin
    c[is_fuze] = (164, 136, 74)      # machined wartime brass fuze & striker cap

    glb = _HERE / "work" / "type97.glb"
    P_parts = [type("P", (), {"v": v, "f": f})() for _, v, f in SC.load(str(glb))]
    d = SF.edges(str(_HERE), P_parts, p, deg=22, reach=0.0014)

    # Multi-layer RH metal shader on cast iron & steel pin
    c0 = c
    c = SF.metal(c0, p, n, AO, CA.cast_wear(d, AO, is_body, p, noise, 0.84), noise, is_body | is_pin, sheen=1.18, keep=show.kept)
    show.steel(is_body | is_pin, c0, .50, AO)

    # --- Coarse Cast-Iron Pebble Texture + Rusty Groove Patina + Subtle Red IJA Top Rim Mark ---
    if is_body.any():
        pb, aob = p[is_body], AO[is_body]
        peb = 0.86 + 0.26 * noise(pb, 900, 3)
        cb = c[is_body] * peb[:, None]
        # Warm jungle oxide/mud settled deep inside the 50-block cast-iron grooves
        in_g = np.clip((0.55 - aob) / 0.35, 0.0, 1.0)
        rust = np.array([70.0, 46.0, 30.0]) * (0.72 + 0.48 * noise(pb, 220, 2))[:, None]
        cb = cb * (1.0 - 0.52 * in_g[:, None]) + rust * (0.52 * in_g[:, None])
        # Authentic thin faded crimson IJA live-HE paint ring right on the upper chamfer rim (y in [88, 94] mm)
        in_red = (pb[:, 1] > 0.0850) & (pb[:, 1] < 0.0915) & (0.5 * noise(pb, 160, 3) + 0.5 * noise(pb, 700, 5) > 0.36)
        if in_red.any():
            r_col = np.array([138.0, 34.0, 28.0]) * (0.42 + 0.58 * aob[in_red])[:, None]
            cb[in_red] = cb[in_red] * 0.38 + r_col * 0.62
        c[is_body] = np.clip(cb, 0, 255)
        show.dull(is_body, 1 - .6 * in_g)
        show.deeper(is_body, .07 * (1.12 - peb) / .26)                                                # the cast skin

    # --- Tarnished Machined Brass Fuze & Striker Cap (with fine horizontal lathe lines!) ---
    if is_fuze.any():
        pf, nf, aof, df = p[is_fuze], n[is_fuze], AO[is_fuze], d[is_fuze]
        # dull brass that has browned, brighter where it is handled; faint marks of the lathe
        brown = SF.ss(0.35, 0.75, 0.6 * noise(pf, 70, 3) + 0.4 * noise(pf, 260, 4))[:, None]
        base = np.array([134.0, 108.0, 62.0]) * (1 - brown) + np.array([86.0, 66.0, 42.0]) * brown
        base = base * (0.95 + 0.10 * noise(pf * np.array([0.05, 1.0, 0.05]), 2600, 6))[:, None]
        wear = (SF.ss(1.2, 0.1, df * 1e3) * SF.ss(0.3, 0.6, noise(pf, 300, 7)))[:, None]
        base = base * (1 - 0.7 * wear) + np.array([192.0, 164.0, 104.0]) * 0.7 * wear
        scr = SF.scratches(pf, nf, np.ones(len(pf), bool), 260, 9, 0.002, 0.012, 0.00012)[:, None]
        base = base * (1 - 0.4 * scr) + np.array([176.0, 150.0, 98.0]) * 0.4 * scr
        col_f = base * (0.34 + 0.66 * aof)[:, None] + (SF._studio_spec(nf, np.full(len(pf), 0.35)) * 44.0 * aof)[:, None] * np.array([1.05, 0.95, 0.70])
        c[is_fuze] = np.clip(col_f, 0, 255)
        show.brass(is_fuze, base, p, AO, noise)
        show.dull(is_fuze, 1 - .5 * brown[:, 0])
        show.deeper(is_fuze, .02 * scr[:, 0])

    # --- Natural Braided Khaki-White Hemp / Cotton Pull Cord ---
    if is_cord.any():
        pc, aoc = p[is_cord], AO[is_cord]
        # Diagonal twisted hemp rope braid pattern
        braid = np.where(pc[:, 1] > 0.1050, 0.76 + 0.42 * (np.sin((pc[:, 1] + 0.6 * pc[:, 0]) * 2600.0) * 0.5 + 0.5), 0.62 + 0.5 * noise(pc * np.array([1.0, 0.12, 1.0]), 1500, 8))
        fiber = 0.85 + 0.28 * noise(pc, 480, 2)
        c[is_cord] = np.clip(np.array([158.0, 140.0, 106.0]) * (braid * fiber)[:, None] * (0.48 + 0.52 * np.maximum(aoc, 0.45))[:, None], 0, 255)
        show.tell(is_cord, .05, .85, .25 * np.clip(1.18 - braid, 0, .5))

    show.hole(c, is_core, (14, 14, 16))
    return c
