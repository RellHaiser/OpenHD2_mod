"""stielhandgranate.py : Base-game WW2 German Stielhandgranate 24 (A1 remake of w_sthndgrFPV.4ds / w_sthndgr.4ds).

Calibrated to {M24_1_noBG.png, Stielhandgranate_20260110_112359.jpg}
and matched 1:1 to stock w_sthndgrFPV.4ds, w_sthndgr.4ds, and #FPVSTHgranIdle1 / #FPVSTHgranThr animations!

Animated frames:
  - fpv_weapon : Feldgrau sheet-steel head w/ crimped lip & stepped collar, waisted beech handle, threaded cap sleeve,
                 and internal white porcelain pull bead inside hollow bottom bore!
  - safe       : Knurled screw-off sheet-metal bottom cap (y in [-75.5, -45.5])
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
GAIN = (0.76, 0.78)                  # share of the painted brightness, first person and carried: the guide wants 0.12-0.20 and 0.17-0.22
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
            "safe": ["cap"],
        },
    ),
    "world": (_id, {"w_sthndgr": None}),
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


def knurled_ring(r_out, r_in, n_flutes=24):
    """Crisp 3D ribbed/knurled grip ring in (game_x, game_z)."""
    pts = []
    for k in range(n_flutes):
        a0 = k * 2.0 * math.pi / n_flutes
        da = 2.0 * math.pi / n_flutes
        pts.append((r_in  * math.cos(a0),            r_in  * math.sin(a0)))
        pts.append((r_out * math.cos(a0 + 0.35 * da), r_out * math.sin(a0 + 0.35 * da)))
        pts.append((r_out * math.cos(a0 + 0.65 * da), r_out * math.sin(a0 + 0.65 * da)))
    return pts


def turn_y(prof, n=32):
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
    # 1. FELDGRAU SHEET-STEEL EXPLOSIVE HEAD (`head`, y = +121..+199.5 mm)
    #    Authentic rolled bottom lip flange, recessed top crimped lid seam, & stepped threaded neck collar!
    # =========================================================================
    HEAD_PROF = [
        (101.0, 16.6),   # neck sleeve lip gripping wood handle
        (102.0, 17.8),   # crimped retention ring
        (105.0, 17.8),
        (106.5, 17.2),   # subtle groove
        (114.5, 17.6),   # upper neck cylinder
        (116.0, 20.5),   # stepped collar shoulder
        (119.5, 22.8),   # wide collar flange
        (121.5, 33.8),   # iconic rolled bottom crimp flange of M24 can!
        (123.5, 34.2),
        (125.5, 32.2),   # lower wall of cylindrical charge can
        (195.5, 31.8),   # upper wall of charge can (slight authentic draw taper!)
        (197.5, 32.4),   # top rolled crimp rim
        (199.2, 31.4),   # chamfered top lid edge
        (199.5, 29.0),
    ]
    # Subtle concave recessed top lid face (1.5 mm deep, authentic crimped steel lid!)
    c_top_rec = turn_y([(198.0, 28.6), (202.0, 28.6)], 32)
    part("head", turn_y(HEAD_PROF, 60), c_top_rec)
    # Center top crimped lid dome + fuse-well cover boss
    part("head", turn_y([(197.5, 28.8), (198.4, 28.6), (198.6, 12.0)], 32))

    # =========================================================================
    # 2. TURNED WAISTED BEECH WOODEN HANDLE (`handle`, y = -49..+102 mm)
    #    Slimmed cleanly inside #FPVSTHgranIdle1 fist (r = 12.8..13.8 mm) -> ZERO finger clipping!
    # =========================================================================
    # as on the photo: thick at both ends, straight between
    HANDLE_PROF = [(-49.0, 15.4)] + CA.smooth([(-40.0, 16.0), (-34.0, 15.9), (-28.0, 15.1), (-21.0, 13.8), (-14.0, 13.2)], 4) + CA.smooth([(52.0, 13.2), (59.0, 13.7), (66.0, 14.9), (73.0, 15.9), (80.0, 16.3)], 4) + [(101.8, 16.3)]
    # Hollow central pull-cord bore inside bottom of handle (y = -52..-18 mm)
    c_bore = turn_y([(-54.0, 7.2), (-18.0, 7.2)], 18)
    part("handle", turn_y(HANDLE_PROF, 48), c_bore)

    # =========================================================================
    # 3. LOWER THREADED STEEL CAP SLEEVE + WHITE PORCELAIN PULL BEAD (`threads`, `bead`)
    # =========================================================================
    THR_PROF = [
        (-55.0, 14.6),   # bottom rolled thread lip
        (-53.5, 16.0),   # thread crest 1
        (-51.8, 15.0),   # thread root 1
        (-50.2, 16.0),   # thread crest 2
        (-48.5, 15.0),   # thread root 2
        (-46.8, 16.0),   # thread crest 3
        (-45.2, 15.6),   # collar onto wood handle
        (-41.5, 15.6),
        (-40.5, 14.8),
    ]
    part("threads", turn_y(THR_PROF, 28), c_bore)
    # Iconic white glazed porcelain pull bead tucked inside hollow handle bore (y = -52..-42 mm)
    part("bead", turn_y([(-52.5, 2.2), (-50.5, 5.4), (-47.5, 6.2), (-44.5, 5.4), (-42.5, 2.2)], 16))

    # =========================================================================
    # 4. ANIMATED KNURLED SCREW-OFF SHEET-METAL BOTTOM CAP (`safe` -> part name "cap")
    #    Matched 1:1 to stock `safe`: x/z in [-18.5, +18.5], y in [-75.5, -45.0] mm!
    # =========================================================================
    # Upper smooth cap body + 24-flute 3D knurled grip skirt + rolled bottom rim
    cap_rings = [
        (-75.5, circ(15.2, 24)),
        (-74.6, circ(17.4, 24)),
        (-72.8, circ(17.6, 24)),
        (-72.0, knurled_ring(18.2, 17.2, 24)),
        (-61.0, knurled_ring(18.2, 17.2, 24)),
        (-60.0, circ(17.4, 24)),
        (-47.5, circ(17.4, 24)),
        (-45.2, circ(18.2, 24)),  # rolled upper lip of screw cap
        (-44.6, circ(17.2, 24)),
    ]
    # Hollow interior of screw cap so it genuinely sleeves over the threaded lower end!
    c_cap_in = turn_y([(-68.0, 15.4), (-42.0, 15.4)], 24)
    part("cap", vertical(cap_rings), c_cap_in)

    return "\n".join(T) + "\n"


# --------------------------------------------------------------------------- Clean solid 4-LOD carried world meshes

def script_world(level):
    """Watertight 4-LOD carried world meshes (~780t / ~380t / ~180t / ~90t)."""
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
    if level <= 1:
        part("head", turn_y([(101.5, 17.6), (115.5, 17.6), (119.5, 22.8), (122.0, 34.0), (125.0, 32.2),
                             (196.5, 31.8), (199.0, 31.4)], n_rad))
    else:
        part("head", turn_y([(101.5, 17.6), (121.0, 33.4), (198.5, 31.8)], n_rad))

    if level <= 1:
        part("handle", turn_y([(-48.0, 15.8), (-32.0, 15.8), (-15.0, 13.2), (+53.0, 13.2), (+74.0, 16.0), (+101.5, 16.3)], n_rad))
    else:
        part("handle", turn_y([(-48.0, 15.0), (+20.0, 13.2), (+101.5, 15.6)], n_rad))

    part("cap", turn_y([(-75.2, 16.5), (-72.5, 18.0), (-45.0, 18.0)], n_rad))
    return "\n".join(T) + "\n"


# --------------------------------------------------------------------------- Build hook

def build(level):
    import sculta as SC
    glb = _HERE / "work" / ("sth24.glb" if level < 0 else f"sth24_lod{level}.glb")
    return [Part(n, v, f) for n, v, f in SC.load(str(glb))]


# --------------------------------------------------------------------------- Procedural RH-grade Stielhandgranate 24 paint

def paint(p, n, ids, names, AO, edge, noise):
    """Authentic WW2 German Stielhandgranate 24 finishes:
    - Matte Wehrmacht Feldgrau (field olive-grey) painted stamped sheet-steel head w/ chipped bare steel edges!
    - Crisp white wartime stencil facing the player (-Z):
          VOR GEBRAUCH
          SPRENGKAPSEL
           EINSETZEN
    - Warm oiled European beech wooden handle w/ subtle longitudinal grain, darkened palm patina & faint '5 1/2 Sek' burn mark!
    - Dark zinc/blued-grey threaded lower sleeve & knurled Feldgrau/darkened screw-off bottom cap
    - Glossy white glazed porcelain pull bead tucked inside hollow handle bore!
    """
    import surf as SF
    import surface_maps
    import sculta as SC

    noise = SF.par(noise)
    show = surface_maps.Shown(globals().get("SHOWN"))                                                            # for the normal and the specular map (tools/hand_maps.py)

    def is_(*q):
        return np.isin(ids, [names.index(s) for s in q if s in names])

    x, y, z = p[..., 0], p[..., 1], p[..., 2]
    is_head = is_("head")
    is_hdl  = is_("handle")
    is_thr  = is_("threads")
    is_cap  = is_("cap")
    is_bead = is_("bead")

    c = np.zeros(p.shape)
    # Matte Wehrmacht Feldgrau painted sheet steel (rich olive-slate green-grey like M24_1_noBG.png!)
    c[is_head] = (68, 76, 62)
    c[is_cap]  = (54, 60, 52)
    c[is_thr]  = (78, 82, 86)
    c[is_bead] = (224, 220, 212)

    glb = _HERE / "work" / "sth24.glb"
    P_parts = [type("P", (), {"v": v, "f": f})() for _, v, f in SC.load(str(glb))]
    d = SF.edges(str(_HERE), P_parts, p, deg=22, reach=0.0014)

    # Multi-layer RH metal shader for painted steel head, cap & threads
    m_metal = is_head | is_cap | is_thr
    c0 = c
    c = SF.metal(c0, p, n, AO, d, noise, m_metal, sheen=1.18, keep=show.kept)
    show.steel(m_metal, c0, .48, AO)

    # --- Painted Feldgrau sheet-steel weathering + iconic German 3-line white stencil on -Z (facing player!) ---
    if is_head.any():
        ph, nh, aoh, dh = p[is_head], n[is_head], AO[is_head], d[is_head]
        ch = c[is_head].copy()
        # Subtle Feldgrau lacquer mottling + bright bare sheet-steel paint chips on crimped rims & scratches!
        lacq = 0.86 + 0.28 * noise(ph, 75, 3)
        ch *= lacq[:, None]
        chip = (dh < 0.0011) & (noise(ph, 180, 3) > 0.44)
        if chip.any():
            steel_col = np.array([148.0, 152.0, 156.0]) * (0.55 + 0.45 * aoh[chip])[:, None]
            ch[chip] = ch[chip] * 0.25 + steel_col * 0.75

        # Authentic 3-line white stencil on cylindrical wall facing -Z (camera view in #FPVSTHgranIdle1!)
        # Looking at -Z face from behind/camera (-Z), +X is RIGHT -> angle atan2(x, -z) increases LEFT-TO-RIGHT!
        ang = np.arctan2(ph[:, 0], -ph[:, 2])  # radians: -pi/2 (left) .. 0 (center) .. +pi/2 (right)
        on_wall = (np.abs(nh[:, 1]) < 0.3) & (ph[:, 2] < -0.015) & (np.abs(ang) < 0.72)
        if on_wall.any():
            # Map angular arc width ~46 mm -> u in [0, 1] left-to-right!
            yw = ph[on_wall, 1]
            t_all = np.zeros(on_wall.sum())
            for txt, y_lo, y_hi in (("VOR GEBRAUCH", 0.173, 0.183), ("SPRENGKAPSEL", 0.160, 0.170), ("EINSETZEN", 0.147, 0.157)):
                half = 0.70 * len(txt) / 12.0                                       # every line centred on its own width
                m_ln = (yw >= y_lo) & (yw <= y_hi) & (np.abs(ang[on_wall]) < half)
                if m_ln.any():
                    t_all[m_ln] = SF.stamp(txt, (ang[on_wall][m_ln] + half) / (2 * half), (y_hi - yw[m_ln]) / (y_hi - y_lo), 64.0 * half / 10.0)
            # Slightly weathered/scuffed wartime white stencil ink!
            ink_wear = np.clip(noise(ph[on_wall], 240, 2) * 1.45, 0.25, 1.0)
            alpha = 0.76 * t_all * ink_wear
            ink_col = np.array([218.0, 214.0, 202.0]) * (0.45 + 0.55 * aoh[on_wall])[:, None]
            ch[on_wall] = ch[on_wall] * (1.0 - alpha[:, None]) + ink_col * alpha[:, None]

        c[is_head] = np.clip(ch, 0, 255)
        show.lacquer(is_head, AO, .75 * chip, light=.12, rough=.54)
    show.lacquer(is_cap, AO, light=.12, rough=.52)

    # --- Warm Oiled European Beech / Birch Wooden Stick Handle ---
    if is_hdl.any():
        pw, nw, aow, dw = p[is_hdl], n[is_hdl], AO[is_hdl], d[is_hdl]
        dw = SF.edges(str(_HERE), [type("P", (), {"v": v, "f": f})() for q, v, f in SC.load(str(glb)) if q == "handle"], pw, deg=30, reach=0.0014)
        held = np.exp(-((pw[:, 1] - 0.012) / 0.034) ** 2)
        w = SF.walnut(pw, nw, aow, dw, noise, (0.03, 0.999, 0.03), (0.0, 0.0), 23, grain=0.45) * np.array([1.95, 1.92, 1.50])      # beech
        w = SF.used_wood(w, pw, nw, aow, dw, noise, 61, steel=p[is_head | is_thr][::7], hands=held, used=0.75, keep=show.kept)
        # Subtle stamped dark ink lot mark '44  5.5 SEK' on upper handle facing -Z (y in [64, 78])
        ang_h = np.arctan2(pw[:, 0], -pw[:, 2])
        mh = (pw[:, 2] < -0.006) & (np.abs(ang_h) < 0.65) & (pw[:, 1] > 0.064) & (pw[:, 1] < 0.075)
        if mh.any():
            th = SF.stamp("44  5.5 SEK", (ang_h[mh] + 0.65) / 1.30, (0.075 - pw[mh, 1]) / 0.011, 20.0 / 11.0)
            w[mh] = w[mh] * (1.0 - 0.45 * th[:, None]) + np.array([32.0, 24.0, 18.0]) * (0.45 * th[:, None])
        c[is_hdl] = np.clip(w, 0, 255)
        show.wood(is_hdl, AO)

    # --- Glossy White Glazed Porcelain Pull Bead ---
    if is_bead.any():
        nb, aob = n[is_bead], AO[is_bead]
        spec = np.power(np.clip(np.abs(nb[:, 1]) * 0.5 + np.abs(nb[:, 2]) * 0.5, 0.0, 1.0), 6.0) * 35.0
        c[is_bead] = np.clip((np.array([224.0, 220.0, 210.0]) + spec[:, None]) * (0.55 + 0.45 * np.maximum(aob, 0.5))[:, None], 0, 255)
        show.tell(is_bead, .30, .16)                                                              # glazed

    return c
