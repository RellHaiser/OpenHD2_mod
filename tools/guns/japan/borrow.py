"""borrow.py : finished left hands of our other guns, brought over to a new gun as they are (all in metres, the scripts' axes: x right, y up, z to the muzzle).
hand(base, F) -> bones in that gun's axes; moved(N, M) -> the same, moved by the 4x4 M; best(...) tries places and small turns and says how deep the skin lies in the gun and how far the fingertips are from it."""
import sys
from pathlib import Path
import numpy as np
R = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(R)]
import config; config.setup_sys_path()
import left_hand as LH, own_clips as OC, weapon_kit as wk
PACK = config.BUILD_PACK_DIR / 'Models'
I4, H = np.eye(4), np.diag([-1.0, 1, -1, 1])
RIFLES = {'garand': ('#FPVGarand', I4), 'm1': ('#FPVM1A1', I4), 'k98': ('#FPVK98', I4), 'mosin': ('#FPVMosin', I4), 'aris': ('#FPVArisaka', H), 'mas': ('d_#FPVMAS36', H), 'g43': ('d_#FPVG43', H), 'dri': ('#FPVSBS', H), 'thom': ('#FPVThom', I4)}


def hand(base, F, ev='Idle1', f=0, src=PACK):
    N = wk.pose_clip(base + ev, f, models_dir=src)[0]; I = np.linalg.inv(N['fpv_weapon']) @ F
    return {k.lower(): v @ I for k, v in N.items()}


def turn(deg, at):
    """Turn by deg (about x, y, z) round the point at (metres)."""
    M = np.eye(4); M[:3, :3] = OC.turn(np.radians(deg)); at = np.array(at, float); M[3, :3] = at - at @ M[:3, :3]; return M


def shift(v):
    M = np.eye(4); M[3, :3] = v; return M


moved = lambda N, M: {k: v @ M for k, v in N.items()}
TIPS = ('12', '22', '32', '42', '01')


def score(s, solid, w=None):
    """(cost, depth of the fingers, depth of the palm, gaps of the five tips) for skin points s (mm)."""
    w = LH.skin_of()[1] if w is None else w; d = solid(s); fi = np.char.find(w, 'finger') >= 0
    t = [float(np.sort(d[w == 'bip01 l finger' + n])[:10].mean()) for n in TIPS]; a, b = max(0, -d[fi].min()), max(0, -d[~fi].min())
    return 2.0 * a + .8 * b + .6 * sum(abs(v) for v in t) + .5 * max(0, d[~fi].min()), round(float(a), 1), round(float(b), 1), [round(v, 1) for v in t]


def best(N, solid, zs, about, xs=range(-10, 11, 2), ys=range(-40, 41, 2), rolls=(-12, -6, 0, 6, 12)):
    """The hand N at every place: z (mm) of its middle finger's root in zs, moved x and y, rolled about the bore."""
    o = None; z0 = N['bip01 l finger2'][3, 2]
    for r in rolls:
        n = moved(N, turn((0, 0, r), about)); s = LH.skin(n)
        for z in zs:
            for x in xs:
                for y in ys:
                    v = np.array([x, y, z - z0 * 1e3]); c = score(s + v, solid)
                    if o is None or c[0] < o[0][0]: o = (c, r, v.tolist())
    return o
