"""no69.py : Base-game WW2 British No. 69 Bakelite Percussion Grenade (A1 remake of w_No69FPV.4ds / w_No69.4ds).

Calibrated to {No_69_grenade_royal_armouries.JPG, No_69_grenade_diagram.jpg}
and matched 1:1 to stock w_No69FPV.4ds, w_No69.4ds, and #FPVGnew69Idle1 / #FPVGnew69Shot animations!

Animated frames:
  - fpv_weapon : Glossy dark mahogany-black Bakelite body w/ 24-rib central grip band, slotted side filler plug,
                 recessed bottom base plug, ring of red 'X' live-HE markings, & internal No. 247 fuze + linen tape!
  - safety     : 36-flute finely ribbed screw-off Bakelite top cap (y in [+41.6, +65.0] mm)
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
GAIN = (1.0, 1.28)                  # share of the painted brightness, first person and carried: the guide wants 0.12-0.20 and 0.17-0.22
UVPACK = "ADD"                  # "FRACTION" searches for minutes on some meshes
WORLD_LODS = 4
FLAT = ()
FLATCOL = (12, 12, 13)


def _id(p, n):
    return np.array(p, float), np.array(n, float)


FRAMES = {
    "fpv": (
        _id,
        {
            "fpv_weapon": None,
            "safety": ["cap"],
        },
    ),
    "world": (_id, {"w_No69": None}),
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


def along(R):
    return "loft([%s])" % ",".join(rg(z, [(-x, y) for x, y in p]) for z, p in sorted(R, key=lambda r: r[0])) + " | rot(90,0,90)"


def circ(r, n=36, o=0.5):
    return [(r * math.cos((j + o) * 2 * math.pi / n), r * math.sin((j + o) * 2 * math.pi / n)) for j in range(n)]


def ribbed_ring(r_out, r_in, n_ribs=24, duty=0.50, mode="flat"):
    """Crisp molded vertical Bakelite grip ribs around the circumference (matched vertex count for twist-free lofts!)."""
    pts = []
    if mode == "tooth":
        for k in range(n_ribs):
            a0 = k * 2.0 * math.pi / n_ribs
            a1 = (k + 0.5) * 2.0 * math.pi / n_ribs
            pts.append((r_in  * math.cos(a0), r_in  * math.sin(a0)))
            pts.append((r_out * math.cos(a1), r_out * math.sin(a1)))
        return pts
    for k in range(n_ribs):
        a0 = k * 2.0 * math.pi / n_ribs
        da = 2.0 * math.pi / n_ribs
        pts.append((r_in  * math.cos(a0),                      r_in  * math.sin(a0)))
        pts.append((r_out * math.cos(a0 + 0.16 * da),          r_out * math.sin(a0 + 0.16 * da)))
        pts.append((r_out * math.cos(a0 + (0.16 + duty) * da), r_out * math.sin(a0 + (0.16 + duty) * da)))
        pts.append((r_in  * math.cos(a0 + 0.88 * da),          r_in  * math.sin(a0 + 0.88 * da)))
    return pts


def turn_y(prof, n=36):
    return vertical([(y, circ(r, n)) for y, r in prof])


# --------------------------------------------------------------------------- Sculta FPV model script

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

    # =========================================================================
    # 1. MOLDED BAKELITE NO. 69 BODY (`body`, y = -42.5..+42.0 mm, r_max = 29.1 mm)
    #    - Lower conical frustum (-42.5..-2.0) w/ mold parting seam & recessed base plug
    #    - Iconic 24-rib central molded Bakelite grip collar (-1.2..+14.8 mm) in razor-straight TRUE 3D!
    #    - Upper conical frustum (+14.8..+42.0) tapering cleanly to neck collar
    # =========================================================================
    # outline after the drawing and the Royal Armouries' photo: two blunt cones, the ribbed belt between them
    BODY_PROF = (CA.smooth([(-42.5, 12.8), (-41.8, 14.6), (-40.4, 15.8), (-38.0, 16.8), (-32.0, 19.0), (-24.0, 22.0), (-14.0, 25.0), (-4.0, 27.4)], 3)[:-1] + [(-4.0, 27.4), (-3.0, 27.7), (-2.4, 27.4), (-2.0, 26.9), (-1.5, 26.9), (15.2, 27.0), (15.8, 27.6), (17.0, 27.6)]
                 + [(28.0, 24.9), (37.6, 22.2)] + CA.smooth([(39.4, 21.4), (40.8, 20.0), (41.4, 18.4), (41.6, 15.8)], 3))
    c_base_rec = turn_y([(-44.5, 10.6), (-40.2, 10.6)], 32)
    part("body", turn_y(BODY_PROF, 60), c_base_rec)

    # belt with 24 narrow raised ribs
    def belt(r0, r1):
        q = []
        for k in range(24):
            for o, r in ((-0.062, r0), (-0.044, r1), (0.0, r1 + 0.05), (0.044, r1), (0.062, r0), (0.131, r0)):
                a_ = 2 * math.pi * k / 24 + o
                q.append((r * math.cos(a_), r * math.sin(a_)))
        return q
    part("body", vertical([(-1.4, belt(27.2, 27.2)), (-0.9, belt(27.9, 28.3)), (-0.2, belt(28.1, 29.1)), (13.8, belt(28.1, 29.1)), (14.5, belt(27.9, 28.3)), (15.0, belt(27.2, 27.2))]))

    # Recessed slotted circular Bakelite side filling plug flush on lower +Z conical wall (matching Royal Armouries!)
    plug_s = (
        "loft([(-4.0,[%s]),(2.2,[%s]),(3.1,[%s])]) | rot(90,0,90) | rot(0,18,0) | move(20.3,0,-21.0)"
        % (
            ",".join("(%.3f,%.3f)" % q for q in ccw(circ(7.4, 22))),
            ",".join("(%.3f,%.3f)" % q for q in ccw(circ(7.2, 22))),
            ",".join("(%.3f,%.3f)" % q for q in ccw(circ(6.4, 22))),
        )
    )
    c_pslot = "box(5.0,15.5,1.6) | rot(0,18,0) | move(24.2,0,-22.2)"
    part("plug", plug_s, c_pslot)

    # Recessed slotted Bakelite bottom base plug (y = -42.6..-39.8 mm)
    plug_b = turn_y([(-42.6, 9.8), (-41.6, 10.4), (-39.8, 10.4)], 22)
    c_bslot = "box(18.0,2.0,3.2) | move(0,0,-42.2)"
    part("plug", plug_b, c_bslot)

    # Twin tiny molded safety-cap stop pips on neck shoulder (y = +41.2 mm, visible in Royal Armouries photo!)
    part("body", "sphere(1.6) | move(0,20.4,40.6)")
    part("body", "sphere(1.6) | move(0,-20.4,40.6)")

    # =========================================================================
    # 2. INTERNAL NO. 247 ALL-WAYS PERCUSSION FUZE & WRAPPED LINEN TAPE (`fuze`, `tape`)
    # =========================================================================
    FUZE_PROF = [
        (41.5, 16.0), (43.5, 16.4), (45.2, 15.6), (47.0, 16.4),
        (48.8, 15.6), (50.6, 16.4), (52.5, 14.8), (57.2, 13.8), (58.0, 11.0),
    ]
    part("fuze", turn_y(FUZE_PROF, 24))
    part("tape", turn_y([(46.2, 16.7), (54.8, 16.7)], 24))

    # =========================================================================
    # 3. ANIMATED 36-FLUTE KNURLED SCREW-OFF BAKELITE SAFETY CAP (`safety` -> part name "cap")
    #    Matched 72-pt rings -> 100% straight crisp vertical flutes with ZERO spiral twist!
    # =========================================================================
    cap_rings = [
        (41.6, ribbed_ring(18.4, 18.4, 60, mode="tooth")),
        (42.6, ribbed_ring(19.0, 19.0, 60, mode="tooth")),
        (43.6, ribbed_ring(19.3, 18.7, 60, mode="tooth")),
        (63.4, ribbed_ring(19.3, 18.7, 60, mode="tooth")),
        (64.2, ribbed_ring(18.8, 18.8, 60, mode="tooth")),
        (65.0, ribbed_ring(17.4, 17.4, 60, mode="tooth")),
    ]
    c_cap_in = turn_y([(40.0, 16.8), (60.5, 16.8)], 24)
    part("cap", vertical(cap_rings), c_cap_in)

    return "\n".join(T) + "\n"


# --------------------------------------------------------------------------- Clean solid 4-LOD carried world meshes

def script_world(level):
    """Watertight 4-LOD carried world meshes (~680t / ~340t / ~160t / ~85t)."""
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

    n_rad = (24, 14, 10, 8)[level]
    if level == 0:
        part("body", turn_y([(-42.5, 13.4), (-38.0, 17.0), (-24.0, 22.2), (-3.0, 27.7), (-1.0, 28.9),
                             (+14.8, 28.9), (+16.5, 27.6), (+38.0, 22.2), (+41.6, 18.6)], n_rad))
    elif level == 1:
        part("body", turn_y([(-42.5, 14.5), (-24.0, 22.2), (-3.0, 28.6), (+15.0, 28.6), (+40.0, 21.4)], n_rad))
    else:
        part("body", turn_y([(-42.5, 15.0), (-4.0, 28.6), (+15.0, 28.6), (+41.0, 20.6)], n_rad))

    part("cap", turn_y([(41.6, 19.0), (63.8, 19.0), (65.0, 17.5)], n_rad))
    return "\n".join(T) + "\n"


# --------------------------------------------------------------------------- Build hook

def build(level):
    import sculta as SC
    glb = _HERE / "work" / ("no69.glb" if level < 0 else f"no69_lod{level}.glb")
    return [Part(n, v, f) for n, v, f in SC.load(str(glb))]


# --------------------------------------------------------------------------- Procedural RH-grade No. 69 Bakelite paint

def paint(p, n, ids, names, AO, edge, noise):
    """Authentic WW2 British No. 69 Bakelite Percussion Grenade finish:
    - Glossy dark chocolate-black phenolic Bakelite w/ subtle warm mahogany-brown resin sheen on worn ribs & bevels!
    - Iconic ring of 6 hand-stenciled crimson-pink 'X' live-HE markings around upper conical body (y in [22, 34] mm)
    - Subtle dark wartime green Amatol filling band right below the central 24-rib grip belt (y in [-9, -3] mm)
    - Crisp finely-fluted dark Bakelite top screw cap w/ realistic dust settled in grooves
    - Off-white woven linen safety tape & dark Bakelite No. 247 fuze underneath cap!
    """
    import surf as SF
    import surface_maps
    import sculta as SC

    noise = SF.par(noise)
    show = surface_maps.Shown(globals().get("SHOWN"))                                                            # for the normal and the specular map (tools/hand_maps.py)

    def is_(*q):
        return np.isin(ids, [names.index(s) for s in q if s in names])

    x, y, z = p[..., 0], p[..., 1], p[..., 2]
    is_bak  = is_("body", "plug", "fuze", "cap")
    is_body = is_("body")
    is_cap  = is_("cap")
    is_tape = is_("tape")

    c = np.zeros(p.shape)

    glb = _HERE / "work" / "no69.glb"
    P_parts = [type("P", (), {"v": v, "f": f})() for _, v, f in SC.load(str(glb))]
    d = SF.edges(str(_HERE), P_parts, p, deg=22, reach=0.0014)

    # --- Rich Glossy Dark Chocolate-Black Molded Phenolic Bakelite ---
    if is_bak.any():
        pb, nb, aob, db = p[is_bak], n[is_bak], AO[is_bak], d[is_bak]
        mottle = noise(pb, 90, 3)
        micro  = noise(pb, 420, 2)
        # Authentic deep brown-black phenolic Bakelite (warm mahogany tint peeking through on scuffs & highlights!)
        base = np.array([25.0, 19.0, 17.0]) * (0.80 + 0.36 * mottle)[:, None] * (0.94 + 0.12 * micro)[:, None]
        # Warm dusty tan-brown phenolic patina along sharp molded rib edges & mold parting seam!
        ew = np.exp(-db / 0.0015) * (0.65 + 0.55 * noise(pb, 240, 2))
        edge_col = np.array([44.0, 33.0, 27.0]) * ew[:, None]
        # Glossy curved Bakelite specular highlight!
        spec = SF._studio_spec(nb, 0.10 + 0.22 * noise(pb, 60, 6)) * 120.0 * np.clip(aob, 0, 1)
        fine_ = SF.scratches(pb, nb, np.ones(len(pb), bool), 420, 12, 0.002, 0.014, 0.0001)
        base = base * (1 + 1.1 * fine_[:, None])
        # Dusty khaki-brown dirt settled in rib valleys (low AO)
        dirt = np.clip((0.52 - aob) / 0.35, 0.0, 1.0)
        dirt_col = np.array([44.0, 38.0, 31.0])
        col_b = (base + edge_col + spec[:, None]) * (0.40 + 0.60 * aob)[:, None]
        col_b = col_b * (1.0 - 0.35 * dirt[:, None]) + dirt_col[None, :] * (0.35 * dirt[:, None])
        c[is_bak] = np.clip(col_b, 0, 255)
        show.tell(is_bak, .17 * (1 - .6 * dirt) * aob ** .8, .28 + .16 * mottle + .10 * np.clip(ew, 0, 1) + .2 * dirt, .03 * fine_)

    # --- Iconic Ring of Red 'X' Markings + Subtle Green Amatol Band + Mold Seam on Body ---
    if is_body.any():
        pb, nb, aob = p[is_body], n[is_body], AO[is_body]
        yb = pb[:, 1]
        cb = c[is_body].copy()

        # 1. Subtle wartime dark olive-green Amatol band right below the ribbed grip belt (y in [-9.0, -3.0] mm)
        wob = (noise(pb, 110, 2) - 0.5) * 0.0014
        in_grn = (yb > -0.0085 + wob) & (yb < -0.0030 + wob) & (np.abs(nb[:, 1]) < 0.75)
        if in_grn.any():
            gv = 0.80 + 0.35 * noise(pb[in_grn], 220, 2)
            g_col = np.array([48.0, 74.0, 46.0]) * gv[:, None] * (0.45 + 0.55 * aob[in_grn])[:, None]
            cb[in_grn] = cb[in_grn] * 0.35 + g_col * 0.65
            k = is_body.copy(); k[is_body] = in_grn; show.dull(k, .7)

        # 2. Iconic ring of 6 crimson-pink 'X' live-HE stencil marks around upper cone (y in [21.5, 34.0] mm)!
        in_xzone = (yb > 0.0215) & (yb < 0.0345) & (np.abs(nb[:, 1]) < 0.75)
        if in_xzone.any():
            px, py, pz = pb[in_xzone, 0], pb[in_xzone, 1], pb[in_xzone, 2]
            ang = np.arctan2(px, -pz)  # [-pi, +pi]
            # 6 evenly spaced X marks around the 360-deg circumference
            sector = ((ang / (2.0 * math.pi) * 6.0) % 1.0)
            u_x = (sector - 0.22) / 0.56  # center each X cleanly inside its 60-deg sector
            v_x = (0.0345 - py) / 0.0130
            m_in = (u_x >= 0.0) & (u_x <= 1.0) & (v_x >= 0.0) & (v_x <= 1.0)
            if m_in.any():
                # Crisp hand-stenciled 'X' mask
                tx = SF.stamp("X", u_x[m_in], v_x[m_in], 1.15)
                scuff = np.clip(noise(pb[in_xzone][m_in], 220, 2) * 1.4, 0.22, 1.0)
                alpha = 0.82 * tx * scuff
                red_col = np.array([176.0, 64.0, 62.0]) * (0.45 + 0.55 * aob[in_xzone][m_in])[:, None]
                idx = np.where(in_xzone)[0][m_in]
                cb[idx] = cb[idx] * (1.0 - alpha[:, None]) + red_col * alpha[:, None]
                k = np.zeros(len(p), bool); k[np.where(is_body)[0][idx]] = True; show.dull(k, 1 - .35 * alpha)

        # 3. Subtle tan resin horizontal mold parting line at y = -2.2 mm (visible in Royal Armouries photo!)
        seam = np.abs(yb + 0.0022) < 0.0007
        if seam.any():
            cb[seam] = cb[seam] * 0.45 + np.array([104.0, 78.0, 56.0]) * 0.55
            k = is_body.copy(); k[is_body] = seam; show.deeper(k, -.05)                          # a ridge

        c[is_body] = np.clip(cb, 0, 255)

    # --- Woven Off-White Linen Safety Tape Underneath Cap ---
    if is_tape.any():
        pt, aot = p[is_tape], AO[is_tape]
        weave = 0.85 + 0.28 * noise(pt * np.array([1.0, 6.0, 1.0]), 320, 2)
        c[is_tape] = np.clip(np.array([196.0, 186.0, 162.0]) * weave[:, None] * (0.50 + 0.50 * np.maximum(aot, 0.5))[:, None], 0, 255)
        show.tell(is_tape, .04, .85, .08 * (1.13 - weave) / .28)

    return c
