"""k98k_way.py : the right hand's way round the stock between grip, bolt and clip (way.json, read by k98k_clips.py). For every frame all shifts of the hand on a grid are tried against the rifle, then the cheapest chain through the
frames is taken: little skin in the wood, small shifts, no jumps. Writes the clips without a way first, to start from."""
import itertools
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE)]
import k98k_clips as C
import numpy as np

import hand_fit as HF
import hands as HD
import weapon_kit as wk

OUT = HERE / "work" / "noway"
G = np.array(list(itertools.product(range(0, 49, 6), range(-18, 37, 6), range(-12, 13, 12))), float)


def one(q):
    ev, k = q
    S = C.spec()
    v, f, _, par, inv, vj, names, _ = HD.load(HF.HANDS)
    low = [n.lower() for n in names]
    w = np.array(["" if j == 0 else low[j - 1] for j in vj[:, 0]])
    R = np.nonzero(np.char.find(w, " r finger") >= 0)[0]
    N = wk.pose_clip(C.BASE + ev, k, models_dir=OUT)[0]
    I = np.linalg.inv(N["fpv_weapon"])
    n = {a.lower(): N[a] @ I for a in N}
    A = np.array([np.eye(4)] + [inv[i] @ n[a] for i, a in enumerate(low)])
    j, wt = vj[R, 0], vj[R, 1] / 256.0
    s = np.einsum("ni,nij->nj", np.c_[v[R, :3], np.ones(len(R))], A[j] * (1 - wt)[:, None, None] + A[np.r_[0, par][j]] * wt[:, None, None])[:, :3] * 1e3
    lo, hi = np.array(S.lo) + 1, np.array(S.hi) - 2
    o = []
    for g in G:
        q_ = s + g
        d = np.where(((q_ > lo) & (q_ < hi)).all(1), S.solids(q_), 9.0)
        o.append(max(0.0, -d.min() - .8) + .02 * np.maximum(0, -d - .8).sum() ** .5)
    return ev, k, np.array(o)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    C.ROUND = {}
    C.make(OUT)
    evs = {e: wk.pose_clip(C.BASE + e, 0, models_dir=OUT)[1] for e in ("Shot", "AimShot", "OShot", "Reload", "OReload")}
    D = {}
    with ProcessPoolExecutor(6) as ex:
        for ev, k, o in ex.map(one, [(e, k) for e, n in evs.items() for k in range(n + 1)], chunksize=6):
            D[ev, k] = o
    step = np.linalg.norm(G[:, None] - G[None], axis=2)
    W = {}
    for ev, n in evs.items():
        a = [C.ease(k, C.AWAY[ev.lower()]) for k in range(n + 1)]
        size = np.linalg.norm(G, axis=1)
        cost = [D[ev, k] * 1.0 + size * .03 + (size * 9 if a[k] < 1e-6 else 0) for k in range(n + 1)]
        best, back = cost[0], []
        for k in range(1, n + 1):
            t = best[:, None] + .0035 * step ** 2 / 2
            i = t.argmin(0)
            back.append(i)
            best = t[i, np.arange(len(G))] + cost[k]
        i = int(best.argmin())
        way = [i]
        for b in back[::-1]:
            i = int(b[i])
            way.append(i)
        way = G[way[::-1]]
        W[ev.lower()] = way.tolist()
        left = [round(float(D[ev, k][np.abs(G - way[k]).sum(1).argmin()]), 1) for k in range(n + 1)]
        print("%-8s before %.1f, after %.1f; frames with more than 1: %s" % (ev, max(D[ev, k][(G == 0).all(1).argmax()] for k in range(n + 1)), max(left), [(k, x) for k, x in enumerate(left) if x > 1]))
    (HERE / "way.json").write_text(json.dumps(W))
