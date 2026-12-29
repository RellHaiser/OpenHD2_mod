"""handfit.py : a right hand fitted to a new gun, started from a finished one of ours (its fingers.json counts from the same clips). Used by fm2429_clips.py and mas38_clips.py; the fit itself: tools/hand_fit.py."""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

R = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(R)]
import hand_fit as HF


class Fit(HF.Fit):
    """The fingertip on the trigger counts more, or the finger stays beside the blade."""
    side = 1.0
    palm = 1.2

    def residual(s, x, detail=False):
        r = super().residual(x, detail)
        r, info = r if detail else (r, None)
        o, e = s.split(x), []
        a = {k: v for k, v in o.items() if k not in ("off", "s11", "s12")}
        for h, t in zip(s.H, (a, {**a, "11": o["s11"], "12": o["s12"]})):
            q = h.samples(h.pose(o["off"], t))
            palm = np.nonzero(np.char.endswith(h.of, "r hand"))[0]
            e += [np.sort(s.dist(q, 0.0, h.index)[palm])[:60].mean() * s.palm]             # the palm lies on the grip, not behind it
            q = q[h.m["finger12"]].mean(0)
            e += [(q[0] - s.side) * .7, (q[1] - s.S.touch_y) * .5]
        r = np.concatenate([r, e])
        return (r, info) if detail else r


def one(q):
    spec, path, src, d, st, scale = q
    HF.ALL[0], HF.ALL[1] = scale
    f = Fit(spec(), np.load(path), (0, 0, 0))
    x = np.zeros(len(f.sig))
    j = json.loads(Path(src).read_text()) if src else {}
    for i, (k, _) in enumerate(f.keys):
        if k in j: x[3 * i:3 * i + 3] = j[k]
        if k == "off": x[3 * i:3 * i + 3] += d
        if k in ("11", "s11"): x[3 * i + 1] -= st
        if k in ("12", "s12"): x[3 * i + 1] -= st * .5
    f.x0 = x[f.free]
    r0 = f.residual(f.x0)
    s, o, info = f.run(26)
    return s, o, info, "%s %s (began at %.0f)" % (d, st, r0 @ r0)


def fit(spec, glb, out, seeds, scale=(("off", (6.0, 8.0, 10.0)), ("h", (.14, .22, .22)))):
    """seeds: [(json or None, (dx, dy, dz), how much straighter the index)]; the best result goes to out."""
    S = spec()
    ax = [np.arange(S.lo[i], S.hi[i] + .1) for i in range(3)]
    g = np.stack(np.meshgrid(*ax, indexing="ij"), -1).reshape(-1, 3)
    path = Path(glb).with_name(Path(glb).stem + "_field.npy")
    with ProcessPoolExecutor(6) as ex:
        if not path.exists() or path.stat().st_mtime < Path(glb).stat().st_mtime:
            np.save(path, np.concatenate(list(ex.map(HF._field, [(spec, c, False) for c in np.array_split(g, 72)]))).reshape([len(a) for a in ax]))
        T = sorted(ex.map(one, [(spec, path, a, d, st, scale) for a, d, st in seeds]), key=lambda r: r[0])
    for r in T[:3]:
        print("%.0f from %s  moved %s\n   %s" % (r[0], r[3], np.round(r[1]["off"], 1).tolist(), str(r[2][0])[:420]))
    Path(out).write_text(json.dumps(T[0][1], indent=1))
    return T
