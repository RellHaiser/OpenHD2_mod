"""drilling_check.py [-] [-v] [event ...] : both hands against the rifle through all frames of our clips (`-` = the game's own): how deep skin lies in it, per clip, mm; and what of the moving parts lies in the way:
bolt face against the rounds and the clip, the knob against the hand that works it."""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.dont_write_bytecode = True
sys.path[:0] = [str(Path(__file__).resolve().parent)]
import drilling_clips as C
import numpy as np

import config
import hand_fit as HF
import hands as HD
import weapon_kit as wk

STOCK = "-" in sys.argv
D, B = (C.ORIG, C.BASE) if STOCK else (config.BUILD_PACK_DIR / "Models", C.NAME)


def _pick(m):
    """The workers import this file anew, without the arguments."""
    global C, B
    import importlib
    C = importlib.import_module(m)
    B = C.BASE if STOCK else C.NAME


def one(ev):
    S = C.spec()
    v, f, _, par, inv, vj, names, _ = HD.load(HF.HANDS)
    low = [n.lower() for n in names]
    w = np.array(["" if j == 0 else low[j - 1] for j in vj[:, 0]])
    R, L = (np.nonzero(np.char.find(w, s) >= 0)[0] for s in (" r finger", " l finger"))
    thumb, idx = np.char.find(w[R], "finger0") >= 0, np.char.find(w[R], "finger1") >= 0
    j, wt, P = vj[:, 0], vj[:, 1] / 256.0, np.c_[v[:len(vj), :3], np.ones(len(vj))]
    _, mx = wk.pose_clip(B + ev, 0, models_dir=D)
    o = dict(thumb=(0, 0), index=(0, 0), others=(0, 0), guard=(0, 0), left=(0, 0))
    for k in range(mx + 1):
        N, _ = wk.pose_clip(B + ev, k, models_dir=D)
        I = np.linalg.inv(N["fpv_weapon"]) @ C.F
        n = {a.lower(): N[a] @ I for a in N}
        A = np.array([np.eye(4)] + [inv[i] @ n[a] for i, a in enumerate(low)])
        q = np.einsum("ni,nij->nj", P, A[j] * (1 - wt)[:, None, None] + A[np.r_[0, par][j]] * wt[:, None, None])[:, :3] * 1e3
        r, l = q[R], q[L]
        d = np.where(((r > np.array(S.lo) + 1) & (r < np.array(S.hi) - 2)).all(1), S.solids(r), 9.0)
        g = HF.plate(S.guard[0], r, -S.guard[1], S.guard[1], .3)
        b = (np.c_[l * 1e-3, np.ones(len(l))] @ np.linalg.inv(C.swung(ev, k)))[:, :3] * 1e3           # as the barrels stand
        e = np.minimum(np.where(((b > np.array(C.FLO) + 1) & (b < np.array(C.FHI) - 1)).all(1), C.fore(b), 9.0), np.where(((l > np.array(C.RLO) + 1) & (l < np.array(C.RHI) - 1)).all(1), C.frame(l), 9.0))
        for a, x in (("thumb", -d[thumb].min()), ("index", -d[idx].min()), ("others", -d[~thumb & ~idx].min()), ("guard", -g[~idx].min()), ("left", -e.min())):
            if x > 1.5 and "-v" in sys.argv: print(ev, k, a, round(float(x), 1), w[L][e.argmin()] if a == "left" else "", l[e.argmin()].round(0) if a == "left" else r[d.argmin()].round(0), flush=True)
            if x > o[a][0]: o[a] = (round(float(x), 1), k)
    return ev, mx, o


if __name__ == "__main__":
    evs = sorted(p.name[len(B):-4] for p in Path(D).iterdir() if p.name.lower().startswith(B.lower()) and p.suffix.lower() == ".5ds")
    pick = [a for a in sys.argv[1:] if a[0] != "-"]
    with ProcessPoolExecutor(5, initializer=_pick, initargs=(C.__name__,)) as ex:
        for ev, mx, o in ex.map(one, [e for e in evs if not pick or e in pick]):
            print("%-8s %2d frames  " % (ev, mx + 1), "  ".join("%s %.1f (frame %d)" % (k, *x) for k, x in o.items()), flush=True)
