"""refit.py : the right hand fitted from the Kar 98k's finished one (same clips). The Carcano's small of the stock begins 25 mm further back, so the hand may move more freely than in hand_fit, starts further back with a straighter index finger,
and the fingertip on the trigger counts more. Writes fingers.json when better than what is there."""
import json, os, sys, tempfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
os.environ.setdefault("OMP_NUM_THREADS", "1"); os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
sys.dont_write_bytecode = True
H = Path(__file__).resolve().parent; sys.path[:0] = [str(H)]
import carcano_clips as C, numpy as np, hand_fit as HF
HF.ALL[0] = ("off", (6.0, 8.0, 12.0)); HF.ALL[1] = ("h", (.14, .22, .22))
class Fit(HF.Fit):
    def residual(s, x, detail=False):
        r = super().residual(x, detail); r, info = r if detail else (r, None); o = s.split(x); e = []
        for h, t in zip(s.H, ({k: v for k, v in o.items() if k not in ("off", "s11", "s12")}, {**{k: v for k, v in o.items() if k not in ("off", "s11", "s12")}, "11": o["s11"], "12": o["s12"]})):
            q = h.samples(h.pose(o["off"], t))[h.m["finger12"]].mean(0); e += [(q[0] - 1.0) * .7, (q[1] - s.S.touch_y) * .5]
        r = np.concatenate([r, e]); return (r, info) if detail else r
def one(q):
    path, src, d, st = q; j = json.loads(Path(src).read_text()); f = Fit(C.spec(), np.load(path), (0, 0, 0)); x = np.zeros(len(f.sig))
    for i, (k, _) in enumerate(f.keys):
        if k in j: x[3 * i:3 * i + 3] = j[k]
        if k == "off": x[3 * i:3 * i + 3] += d
        if k in ("11", "s11"): x[3 * i + 1] -= st
        if k in ("12", "s12"): x[3 * i + 1] -= st * .5
    f.x0 = x[f.free]; r0 = f.residual(f.x0); s, o, info = f.run(26); return s, o, info, "%s %s (began at %.0f)" % (d, st, r0 @ r0)
if __name__ == "__main__":
    S = C.spec(); ax = [np.arange(S.lo[i], S.hi[i] + .1) for i in range(3)]; g = np.stack(np.meshgrid(*ax, indexing="ij"), -1).reshape(-1, 3); path = H / ("work/field%s.npy" % ("_91" if C.M.L else "")); K = next(p for p in (H.parent / "k98k", H.parents[1] / "base_game" / "k98k") if p.exists()) / "fingers.json"
    A = [a.split(",") for a in sys.argv[1:]]                                    # refit.py [source,dx,dy,dz,straighter ...]: "me" = the hand that is there
    Q = [(path, C.FILE("fingers") if a[0] == "me" else K, tuple(float(v) for v in a[1:4]) or (0, 0, 0), float(a[4]) if len(a) > 4 else 0.0) for a in A] or [(path, K, d, st) for d, st in (((-2, -8, -18), .4), ((-3, -12, -22), .6), ((-1, -14, -14), .3), ((-4, -10, -28), .7), ((-2, -16, -20), .5), ((0, -8, -10), .2))]
    with ProcessPoolExecutor(6) as ex:
        if not path.exists() or path.stat().st_mtime < C.GLB.stat().st_mtime: np.save(path, np.concatenate(list(ex.map(HF._field, [(C.spec, c, False) for c in np.array_split(g, 72)]))).reshape([len(a) for a in ax]))
        O = sorted(ex.map(one, Q), key=lambda r: r[0])
    old = 1e9
    if (C.FILE("fingers")).exists():
        j = json.loads((C.FILE("fingers")).read_text()); f = Fit(C.spec(), np.load(path), (0, 0, 0)); x = np.array([v for k, _ in f.keys for v in j.get(k, (0, 0, 0))])[f.free]; r = f.residual(x); old = float(r @ r)
    for r in O[:3]: print("%.0f from %s  moved %s\n   %s" % (r[0], r[3], np.round(r[1]["off"], 1).tolist(), str(r[2][0])[:420]))
    print("the one there: %.0f" % old)
    if O[0][0] < old: (C.FILE("fingers")).write_text(json.dumps(O[0][1], indent=1)); print("written")
