"""mp40_check.py [-] : both hands against the gun through all frames of our clips (build/pack/Models; `-` = the game's own clips): how deep skin lies in metal, per clip. Millimetres."""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.dont_write_bytecode = True
sys.path[:0] = [str(Path(__file__).resolve().parent)]
import mp40_clips as C
import numpy as np

import config
import hand_fit as HF
import hands as HD
import own_clips as OC
import weapon_kit as wk

STOCK = "-" in sys.argv
D = config.UNPACKED_MODELS_DIR if STOCK else config.BUILD_PACK_DIR / "Models"


def one(ev):
    S = C.spec()
    v, f, _, par, inv, vj, names, _ = HD.load(HF.HANDS)
    low = [n.lower() for n in names]
    w = np.array(["" if j == 0 else low[j - 1] for j in vj[:, 0]])
    pick = lambda s: np.nonzero(np.char.find(w, s) >= 0)[0]
    R, L = pick(" r finger"), pick(" l finger")
    thumb, idx = np.char.find(w[R], "finger0") >= 0, np.char.find(w[R], "finger1") >= 0
    j, wt, P = vj[:, 0], vj[:, 1] / 256.0, np.c_[v[:len(vj), :3], np.ones(len(vj))]
    _, mx = wk.pose_clip(C.BASE + ev, 0, models_dir=D)
    o = dict(thumb=(0, 0), index=(0, 0), others=(0, 0), guard=(0, 0), left=(0, 0))
    for k in range(mx + 1):
        N, _ = wk.pose_clip(C.BASE + ev, k, models_dir=D)
        I = np.linalg.inv(N["fpv_weapon"]) @ C.F
        low_ = {n.lower(): N[n] @ I for n in N}
        A = np.array([np.eye(4)] + [inv[i] @ low_[n] for i, n in enumerate(low)])
        q = np.einsum("ni,nij->nj", P, A[j] * (1 - wt)[:, None, None] + A[np.r_[0, par][j]] * wt[:, None, None])[:, :3] * 1e3
        r = q[R]
        d = np.where(((r > np.array(S.lo) + 1) & (r < np.array(S.hi) - 2)).all(1), S.solids(r), 9.0)
        g = HF.plate(S.guard[0], r, -S.guard[1], S.guard[1], .3)
        # the magazine where it is in this frame
        I2 = np.linalg.inv(low_["magazine"]) @ C.REST
        l = q[L]
        dm = np.minimum(C.mag_solid((np.c_[l * 1e-3, np.ones(len(l))] @ I2)[:, :3] * 1e3), C.housing_solid(l)) if low_["bip01 l hand"][3, 1] > -9 else np.full(len(l), 9.0)
        for n, x in (("thumb", -d[thumb].min()), ("index", -d[idx].min()), ("others", -d[~thumb & ~idx].min()), ("guard", -g[~idx].min()), ("left", -dm.min())):
            if n == "left" and x > 1.5 and "-v" in sys.argv: print(ev, k, "left %.1f" % x, w[L][dm.argmin()], l[dm.argmin()].round(0), flush=True)
            if x > o[n][0]: o[n] = (round(float(x), 1), k)
    return ev, mx, o


if __name__ == "__main__":
    evs = sorted(p.name[len(C.BASE):-4] for p in Path(D).iterdir() if p.name.startswith(C.BASE) and p.suffix.lower() == ".5ds")
    evs = [e for e in evs if not [a for a in sys.argv[1:] if a[0] != "-"] or e in sys.argv]
    with ProcessPoolExecutor(5) as ex:
        for ev, mx, o in ex.map(one, evs):
            print("%-8s %2d frames  " % (ev, mx + 1), "  ".join("%s %.1f (frame %d)" % (k, *x) for k, x in o.items()), flush=True)
