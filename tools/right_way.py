"""right_way.py : the right hand's way round the gun between grip, bolt and clip, for any gun whose clips module C has: spec() (hand_fit.Spec), BASE, F (4x4 from the clips' gun axes to the script's), AWAY {event, lower case: [(frame, 0 to 1)]},
ROUND (what this makes: {event, lower case: [(mm right, up, forward) for each frame]}, added in C.free), make(folder). First made for the Kar 98k (tools/guns/k98k/k98k_way.py).
    find("lee_clips", ("Shot", ...), "way.json", work)
For every frame all shifts of the hand on a grid are tried against the gun, then the cheapest chain through the frames is taken: little skin in the wood, small shifts, no jumps."""
import importlib
import itertools
import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

import hand_fit as HF
import hands as HD
import weapon_kit as wk

G = np.array(list(itertools.product(range(0, 49, 6), range(-18, 37, 6), range(-12, 13, 12))), float)


def one(q):
    mod, where, folder, ev, k = q
    import sys
    if where not in sys.path:
        sys.path.insert(0, where)
    C = importlib.import_module(mod)
    S = C.spec()
    v, f, _, par, inv, vj, names, _ = HD.load(HF.HANDS)
    low = [n.lower() for n in names]
    w = np.array(["" if j == 0 else low[j - 1] for j in vj[:, 0]])
    R = np.nonzero(np.char.find(w, " r finger") >= 0)[0]
    N = wk.pose_clip(C.BASE + ev, k, models_dir=folder)[0]
    I = np.linalg.inv(N["fpv_weapon"]) @ C.F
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


def find(mod, events, out, work, scale=1.0):
    C = importlib.import_module(mod)
    raw = Path(work)
    raw.mkdir(parents=True, exist_ok=True)
    C.ROUND = {}
    C.make(raw)
    evs = {e: wk.pose_clip(C.BASE + e, 0, models_dir=raw)[1] for e in events}
    D = {}
    with ProcessPoolExecutor(6) as ex:
        for ev, k, o in ex.map(one, [(mod, str(Path(C.__file__).parent), str(raw), e, k) for e, n in evs.items() for k in range(n + 1)], chunksize=6):
            D[ev, k] = o
    step, size, W = np.linalg.norm(G[:, None] - G[None], axis=2), np.linalg.norm(G, axis=1), {}
    for ev, n in evs.items():
        a = [C.ease(k, C.AWAY[ev.lower()]) for k in range(n + 1)]
        cost = [D[ev, k] + size * .03 + (size * 9 if a[k] < 1e-6 else 0) for k in range(n + 1)]
        best, back = cost[0], []
        for k in range(1, n + 1):
            t = best[:, None] + .00175 * step ** 2
            i = t.argmin(0)
            back.append(i)
            best = t[i, np.arange(len(G))] + cost[k]
        i = int(best.argmin())
        way = [i]
        for b in back[::-1]:
            i = int(b[i])
            way.append(i)
        way = way[::-1]
        W[ev.lower()] = G[way].tolist()
        left = [round(float(D[ev, k][way[k]]), 1) for k in range(n + 1)]
        z = int((size == 0).argmax())
        print("%-9s deepest %.1f mm before, %.1f after; frames with more than 1: %s" % (ev, max(D[ev, k][z] for k in range(n + 1)), max(left), [(k, x) for k, x in enumerate(left) if x > 1]), flush=True)
    Path(out).write_text(json.dumps(W))
