"""left_grip.py : closes the left hand round the fore-end in finished clips, without making them again.

A hand of the game's that only lies against a gun looks loose: the thumb stands off the wood, the fingers hang open (found by play, 2026-12-31). `fit` moves the hand a little, turns it at the wrist and bends all fourteen
finger joints until palm, fingers and thumb lie on the gun as the packaged model has it. What a joint can do is taken from all the left hands in the game's clips (natural_left_all.npz, natural_left.py), so no finger bends
in a way the game's never do. `apply` gives the hold to every clip of the gun, in the frames in which the hand is there; on its way to the magazine or the bolt it keeps the clip's own pose.

    python tools/left_grip.py fit MODELS IDLE grip.json GUN.4ds[,GUN2.4ds] [skip=FRAME,FRAME] [side=x,y,z]
    python tools/left_grip.py apply MODELS BASE grip.json [IDLE]
    python tools/left_grip.py land MODELS IDLE grip.json GUN.4ds[,GUN2.4ds] CLIP[@FROM-TO] ...

`land` is for the clips that draw the gun and put it away (#FPV..Arm, #FPV..Disarm), after apply: there the hand came within some centimetres and was on its hold one frame later, in plain sight (found by play, 2027-01-01).
With frames it is for reloads too: `#FPVxxxReload@44-57` comes to the hold on the way from frame 44 to 57, `#FPVxxxReload@7-0` leaves it on the way from 0 to 7. A hand that has to get round a magazine in front of it looks for a way forward as well.

MODELS: folder with the clips and models; IDLE: the clip whose first frame shows the hold. grip.json keeps the old and the new hold, both in the gun's axes: a gun's *_clips.py calls closed() at the end of make."""
import glob
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

sys.dont_write_bytecode = True
sys.path[:0] = [str(Path(__file__).resolve().parent)]
import close as C
import hand_fit as HF
import hd2_4ds as h4
import hd2_5ds as h5
import left_hand as LH
import own_clips as OC
import weapon_kit as wk

ALLJ, UP = LH.ALLJ, lambda j: "bip01 l hand" if len(j) == 1 else "bip01 l finger" + (j[0] if j[1] in "10" else j[0] + "1")
FAR, ON = 45.0, 5.0                                                      # mm from the hold: here the clip's own pose counts alone; up to here the new hold
low = lambda N: {k.lower(): v for k, v in N.items()}


def axes(models, idle):
    """4x4 from the clips' gun axes to ours (x right, y up, z forward): the clips hold the gun upright and pointing forward, but each in its own axes."""
    g = low(wk.pose_clip(idle, 0, models_dir=models)[0])["fpv_weapon"][:3, :3]
    g = g / np.linalg.norm(g, axis=1)[:, None]
    o, used = np.zeros((3, 3)), []
    for eye in (2, 1):                                                   # forward first, then up
        k = max((i for i in range(3) if i not in used), key=lambda i: abs(g[i, eye]))
        o[k, eye] = np.sign(g[k, eye])
        used.append(k)
    k = ({0, 1, 2} - set(used)).pop()
    o[k, 0] = 1
    o[k, 0] = np.linalg.det(o)
    m = np.eye(4)
    m[:3, :3] = o
    return m


def gun(path, F, skip):
    """Vertices (mm, our axes) and faces of the packaged model at rest."""
    m, W, V, T, n = h4.load(str(path)), [], [], [], 0
    for f in m["frames"]:
        L = wk.trs(f["pos"], f["rot"], f["scale"])
        W.append(L @ W[f["parent"] - 1] if f["parent"] else L)
    root = np.linalg.inv(next(w for f, w in zip(m["frames"], W) if f["name"].lower() == "fpv_weapon")) @ F
    for f, w in zip(m["frames"], W):
        if f.get("lods") and f["name"].lower() not in ("flash", *skip):
            l = f["lods"][0]
            v = np.frombuffer(l["vertices"], "<f4").reshape(-1, 8)[:, :3].astype(float)
            V.append((np.c_[v, np.ones(len(v))] @ w @ root)[:, :3] * 1e3)
            T += [np.frombuffer(g["faces"], "<u2").reshape(-1, 3).astype(int) + n for g in l["groups"]]
            n += len(v)
    return np.vstack(V), np.vstack(T)


def solid(V, T, lo, hi):
    """hand_fit.from_mesh for a mesh that is at hand."""
    import sculta as SC
    old = SC.load
    SC.load = lambda _: [("gun", V * 1e-3, T)]
    try:
        return HF.from_mesh("", (), lo, hi)
    finally:
        SC.load = old


def posed(Q, H, R):
    """The pose Q with the left hand at H (4x4) and the joints' turns R {joint: 3x3, against the bone above}; the arm goes along with the wrist."""
    N, h = dict(Q), Q["bip01 l hand"]
    D = np.eye(4)
    D[3, :3] = H[3, :3] - h[3, :3]
    for n in N:
        if " l " in n:
            N[n] = N[n] @ D
    N["bip01 l hand"] = H
    for j in ALLJ:
        b = "bip01 l finger" + j
        l = Q[b] @ np.linalg.inv(Q[UP(j)])
        l = l.copy()
        l[:3, :3] = R[j]
        N[b] = l @ N[UP(j)]
    return N


local = lambda Q: {j: (Q["bip01 l finger" + j] @ np.linalg.inv(Q[UP(j)]))[:3, :3] for j in ALLJ}


class Joints:
    """What the joints of the game's left hands do: for each the middle turn, and how far it goes from there."""
    def __init__(s):
        R = np.load(LH.NA_)["R"]
        s.R, s.mid, s.W = R, {}, {}
        for i, j in enumerate(ALLJ):
            m = R[:, i].mean(0)
            u, _, v = np.linalg.svd(m)
            m = u @ v
            t = np.array([LH.rot(r @ m.T) for r in R[:, i]])
            k = np.cov(t.T) + np.eye(3) * .05 ** 2
            s.mid[j], s.W[j] = m, np.linalg.cholesky(np.linalg.inv(k)).T
            s.mid[j + "c"] = t.mean(0)

    def off(s, j, r):
        return s.W[j] @ (LH.rot(r @ s.mid[j].T) - s.mid[j + "c"])


@np.errstate(all="ignore")
def skin(N, keep):
    """left_hand.skin of some points only."""
    names, _, P0, j, wt, par, inv = LH.skin_of()
    A = np.array([np.eye(4)] + [inv[i] @ N[n] for i, n in enumerate(names)])
    P0, j, wt = P0[keep], j[keep], wt[keep]
    return np.einsum("ni,nij->nj", P0, A[j] * (1 - wt)[:, None, None] + A[par[j]] * wt[:, None, None])[:, :3] * 1e3


def some(n):
    """At most n skin points of every bone."""
    w, r = LH.skin_of()[1], np.random.RandomState(1)
    return np.sort(np.concatenate([r.permutation(np.flatnonzero(w == b))[:n] for b in sorted(set(w))]))


def under(V, T, z0, z1):
    """The gun's lower edge at the hand: the middle of what each centimetre of it has, so that a sling swivel or a stud does not count."""
    r = np.random.RandomState(1)
    a, b, c = (V[T[:, i]] for i in range(3))
    k = r.choice(len(T), 40000, p=(s := np.linalg.norm(np.cross(b - a, c - a), axis=1)) / s.sum())
    u, v = r.rand(2, len(k), 1)
    u, v = np.where(u + v > 1, 1 - u, u), np.where(u + v > 1, 1 - v, v)
    p = a[k] + u * (b - a)[k] + v * (c - a)[k]
    return float(np.median([np.percentile(q, 1) for z in np.arange(z0, z1, 10) if len(q := p[(p[:, 2] >= z) & (p[:, 2] < z + 10), 1]) > 20]))


SIG = np.r_[6.0, 10.0, 10.0, .10, .10, .10]                                # how freely the hand moves (mm) and turns (radians)


def _fit(q):
    Q, V, T, start, lo, hi, name = q
    keep = some(45)
    d_, J, w = solid(V[0], T[0], lo, hi), Joints(), LH.skin_of()[1][keep]
    more = [solid(v, t, lo, hi) for v, t in zip(V[1:], T[1:])]
    H0 = Q["bip01 l hand"]
    R0 = {j: np.array(start[i]) for i, j in enumerate(ALLJ)}
    at = {n: np.flatnonzero(w == n) for n in set(w)}
    pads = [("bip01 l finger" + j, 10, .55 if j[-1] == "2" or j == "01" else .3 if j == "0" else .22) for j in ("12", "22", "32", "42", "01", "11", "21", "31", "41", "0")]
    palm, fing = np.flatnonzero(np.char.find(w, "l hand") >= 0), np.char.find(w, "finger") >= 0

    def make(x):
        H = np.eye(4)
        H[:3, :3] = H0[:3, :3] @ OC.turn(x[3:6])
        H[3, :3] = H0[3, :3] + x[:3] * 1e-3
        return H, {j: OC.turn(x[6 + 3 * i:9 + 3 * i]) @ R0[j] for i, j in enumerate(ALLJ)}

    def dist(x):
        s = skin(posed(Q, *make(x)), keep)
        return np.minimum.reduce([f(s) for f in (d_, *more)])

    give = np.where(~fing, -5.0, np.isin(w, ["bip01 l finger" + j for j in "01234"]) * -2.8 + .3)     # the palm may press into the wood, which nobody sees; the fingers may not
    foot = under(V[0], T[0], lo[2] + 40, hi[2] - 40)
    ends = [at["bip01 l finger" + j] for j in ("12", "22", "32", "42", "01")]
    s0 = skin(Q, keep)
    high = np.array([np.clip(s0[e, 1].mean() - 5, foot + 14, foot + 34) for e in ends])    # the tips stay up on the sides, as high as the clip has them: not curled up below the gun
    along = np.array([s0[e, 2].mean() for e in ends])
    along[4] = max(along[4], Q["bip01 l finger0"][3, 2] * 1e3 + 45)                      # the thumb lies forward along the wood

    def res(x):
        s = skin(posed(Q, *make(x)), keep)
        d = np.minimum.reduce([f(s) for f in (d_, *more)])
        r = [np.maximum(0, give - d) * .8, x[:6] / SIG * .8]
        r += [[(np.sort(d[at[n]])[:max(3, k * len(at[n]) // 100)].mean() - .2) * c] for n, k, c in pads] + [[(np.sort(d[palm])[:15].mean() - .2) * .9]]
        r += [np.maximum(0, high - [s[e, 1].mean() for e in ends]) * [.35, .35, .35, .35, .9], ([s[e, 2].mean() for e in ends] - along) * .04]
        R = make(x)[1]
        r += [J.off(j, R[j]) * .34 for j in ALLJ]
        return np.concatenate([np.ravel(v) for v in r])

    n = 6 + 3 * len(ALLJ)
    x, lam, st = np.zeros(n), 1.0, np.r_[np.full(3, .05), np.full(n - 3, .004)]
    r = res(x)
    for _ in range(24):
        A = np.stack([(res(x + st * (np.arange(n) == i)) - r) / st[i] for i in range(n)], -1)
        M, v, ok = A.T @ A, A.T @ r, False
        for _ in range(7):
            dx = -np.linalg.solve(M + lam * np.diag(np.diag(M) + 1e-3), v)
            u = res(x + dx)
            if u @ u < r @ r:
                ok = r @ r - u @ u > 1e-4 * (r @ r)
                x, r, lam = x + dx, u, lam * .4
                break
            lam *= 3
        if not ok:
            break
    d = dist(x)
    return float(r @ r), name, make(x), {n[14:]: round(float(np.sort(d[at[n]])[:5].mean()), 1) for n, k, _ in pads}, round(float(np.sort(d[palm])[:15].mean()), 1), round(float(-d[fing].min()), 1), x[:6].round(2).tolist()


def fit(models, idle, out, guns, skip=(), side=None, starts=(222,)):
    F = axes(models, idle)
    N = low(wk.pose_clip(idle, 0, models_dir=models)[0])
    I = np.linalg.inv(N["fpv_weapon"]) @ F
    Q = {n: v @ I for n, v in N.items()}
    c = Q["bip01 l hand"][3, :3] * 1e3
    s = LH.skin(Q)
    lo, hi = np.floor(np.minimum(s.min(0), c) - 25), np.ceil(np.maximum(s.max(0), c) + 25)
    V, T = zip(*[gun(Path(models) / g, F, skip) for g in guns])
    k = [((v > lo - 30) & (v < hi + 30)).all(1) for v in V]
    T = [t[q[t].any(1)] for t, q in zip(T, k)]
    Z = np.load(LH.NA_)
    was = local(Q)
    if side is not None:
        H = Q["bip01 l hand"].copy()
        H[3, :3] += np.array(side) * 1e-3                                # to the right, up, forward
        Q = posed(Q, H, was)
    R = Z["R"]
    pick = starts
    todo = [(Q, V, T, [was[j] for j in ALLJ], lo, hi, "its own")] + [(Q, V, T, R[i], lo, hi, "%d %s" % (i, Z["name"][i])) for i in pick]
    with ProcessPoolExecutor(7) as ex:
        B = sorted(ex.map(_fit, todo), key=lambda r: r[0])
    for r in B[:4]:
        print("%6.2f %-22s pads %s palm %s deepest %s moved %s" % (r[0], r[1], r[3], r[4], r[5], r[6]), flush=True)
    H, L = B[0][2]
    o = {"idle": idle, "axes": F[:3, :3].tolist(), "from": {"hand": N["bip01 l hand"] @ np.linalg.inv(N["fpv_weapon"])}, "to": {"hand": H @ np.linalg.inv(F)}}
    o["from"].update(was)
    o["to"].update(L)
    o["from"], o["to"] = ({k: np.round(v, 6).tolist() for k, v in o[q].items()} for q in ("from", "to"))
    Path(out).write_text(json.dumps(o))
    return B


quat = lambda m: np.array(wk.quat(np.array(m)[:3, :3]), float)


def between(a, b, t):
    q = a * (1 - t) + (b if a @ b >= 0 else -b) * t
    return q / np.linalg.norm(q)


def apply(models, base, grip, only=None):
    """Every clip `base`*.5DS in the folder gets the hold. A clip whose hand comes to the new place has it already, and is left alone; but begin from the clips before it: an aimed shot that holds the gun some millimetres otherwise is not seen as done."""
    G = json.loads(Path(grip).read_text())
    old, new = (({k: np.array(v) for k, v in G[q].items()}) for q in ("from", "to"))
    D = new["hand"][3, :3] - old["hand"][3, :3]
    turned = old["hand"][:3, :3].T @ new["hand"][:3, :3]                  # in the gun's axes
    hand, clav = "bip01 l hand", "bip01 l clavicle"
    for path in sorted(glob.glob(glob.escape(str(models)) + "/" + glob.escape(base) + "*.5DS")):
        name = Path(path).name[:-4]
        if only and name[len(base):] not in only:
            continue
        m, a = h4.load(path[:-4] + ".4ds"), h5.load(path)
        up = {q["name"].lower(): (m["frames"][q["parent"] - 1]["name"].lower() if q["parent"] else None) for q in m["frames"]}
        names = {**{q["name"].lower(): q["name"] for q in m["frames"]}, **{o["name"].lower(): o["name"] for o in a["objects"]}}
        keys = {o["name"].lower(): OC.keys_of(a, o) for o in a["objects"]}
        near = min(np.linalg.norm((w["bip01 l hand"] @ np.linalg.inv(w["fpv_weapon"]))[3, :3] - new["hand"][3, :3]) for w in (low(wk.pose_clip(name, f, models_dir=models)[0]) for f in range(a["frames"] + 1)))
        if near < 5e-4:
            continue
        rot, pos, on = {b: [] for b in [hand, *("bip01 l finger" + j for j in ALLJ)]}, [], []
        for f in range(a["frames"] + 1):
            W = low(wk.pose_clip(name, f, models_dir=models)[0])
            g = W["fpv_weapon"]
            h = W[hand] @ np.linalg.inv(g)
            d = np.linalg.norm(h[3, :3] - old["hand"][3, :3]) * 1e3 + 60 * np.linalg.norm(LH.rot(h[:3, :3] @ old["hand"][:3, :3].T))
            t = float(np.clip((FAR - d) / (FAR - ON), 0, 1))
            t = t * t * (3 - 2 * t)
            on.append(t)
            go = h[:3, :3] @ OC.turn(LH.rot(turned) * t)
            want = go @ g[:3, :3]
            rot[hand].append(quat(want @ np.linalg.inv(W[up[hand]][:3, :3])))
            for j in ALLJ:
                b = "bip01 l finger" + j
                rot[b].append(between(quat(W[b] @ np.linalg.inv(W[up[b]])), quat(new[j]), t))
            c = W[clav] @ np.linalg.inv(W[up[clav]])
            pos.append((f, tuple(map(float, c[3, :3] + D * t @ g[:3, :3] @ np.linalg.inv(W[up[clav]][:3, :3])))))
        if max(on) == 0:
            continue
        for b, q in rot.items():
            keys.setdefault(b, {})["rot"] = [(f, tuple(map(float, v))) for f, v in enumerate(OC.steady(q))]
        keys.setdefault(clav, {})["pos"] = pos
        Path(path).write_bytes(OC.build(a["frames"], [(names[n], k) for n, k in keys.items()], a["raw"][6:14]))
        print("%-22s %d of %d frames" % (name, sum(t > 0 for t in on), len(on)))


def dense(models, clip):
    """All a clip has: its model, animation, the bones of every frame, and for every frame the hand on the gun and the finger joints."""
    path = str(Path(models) / (clip + ".5DS"))
    m, a = h4.load(path[:-4] + ".4ds"), h5.load(path)
    W = [low(wk.pose_clip(clip, f, models_dir=models)[0]) for f in range(a["frames"] + 1)]
    H = [w["bip01 l hand"] @ np.linalg.inv(w["fpv_weapon"]) for w in W]
    R = [{j: quat(w["bip01 l finger" + j] @ np.linalg.inv(w[UP(j)])) for j in ALLJ} for w in W]
    return path, m, a, W, H, R


def still(H, R, back):
    """The frames in which the hand lies on its hold: from there on to the end (back: from the start up to there)."""
    k = range(len(H)) if back else range(len(H) - 1, -1, -1)
    o, last = k[0], k[0]
    for f in k:
        if np.linalg.norm(H[f][3, :3] - H[o][3, :3]) > 5e-4 or max(np.linalg.norm(between(R[f][j], R[o][j], 0) - R[o][j] * np.sign(R[f][j] @ R[o][j])) for j in ALLJ) > .03:
            break
        last = f
    return last


def way(H, R, a, b, go, c, back):
    """Hand and joints in the frames a..b. The hand leaves the clip's own way with the speed it has there and comes to rest on the hold, by way of `go` (mm, in the gun's axes); the fingers close only in the last part, from c on."""
    n, out = b - a, {}
    s, e = (b, a) if back else (a, b)                                    # s: on the clip's own way, e: on the hold
    v = (H[s][3, :3] - H[s + (1 if back else -1)][3, :3]) * n
    smooth = lambda t: t * t * (3 - 2 * t)
    qs, qe = quat(H[s]), quat(H[e])
    for f in range(a, b + 1):
        t = abs(f - s) / n
        p = (2 * t ** 3 - 3 * t * t + 1) * H[s][3, :3] + (t ** 3 - 2 * t * t + t) * v + (3 * t * t - 2 * t ** 3) * H[e][3, :3] + np.array(go) * 1e-3 * np.sin(np.pi * t) ** 2
        h = np.eye(4)
        h[:3, :3], h[3, :3] = OC.mat(between(qs, qe, smooth(min(1, t / .85)))), p
        k = smooth(float(np.clip((t - c) / (1 - c), 0, 1)))
        out[f] = h, {j: between(R[s][j], R[e][j], k) for j in ALLJ}
    return out


def walk(models, clip, plan):
    """Gives a finished clip the way that `land` found."""
    clip, at = piece(clip)
    back = at[0] > at[1] if at else clip.lower().find("disarm") >= 0
    path, m, a, W, H, R = dense(models, clip)
    new = way(H, R, *plan, back)
    up = {q["name"].lower(): (m["frames"][q["parent"] - 1]["name"].lower() if q["parent"] else None) for q in m["frames"]}
    names = {**{q["name"].lower(): q["name"] for q in m["frames"]}, **{o["name"].lower(): o["name"] for o in a["objects"]}}
    keys = {o["name"].lower(): OC.keys_of(a, o) for o in a["objects"]}
    hand, clav = "bip01 l hand", "bip01 l clavicle"
    rot, pos = {b: [] for b in [hand, *("bip01 l finger" + j for j in ALLJ)]}, []
    for f, w in enumerate(W):
        g, (h, r) = w["fpv_weapon"], new.get(f, (H[f], R[f]))
        want = h @ g
        rot[hand].append(quat(want @ np.linalg.inv(w[up[hand]])))
        for j in ALLJ:
            rot["bip01 l finger" + j].append(r[j])
        go = want[3, :3] - w[hand][3, :3]
        pos.append((f, tuple(map(float, (w[clav] @ np.linalg.inv(w[up[clav]]))[3, :3] + go @ np.linalg.inv(w[up[clav]][:3, :3])))))
    for b, q in rot.items():
        keys.setdefault(b, {})["rot"] = [(f, tuple(map(float, v))) for f, v in enumerate(OC.steady(q))]
    keys.setdefault(clav, {})["pos"] = pos
    Path(path).write_bytes(OC.build(a["frames"], [(names[n], k) for n, k in keys.items()], a["raw"][6:14]))


def piece(clip):
    """"#FPVxxxReload@44-57" -> the clip's name and (44, 57)."""
    name, _, at = clip.partition("@")
    return name, tuple(int(v) for v in at.split("-")) if at else None


def _land(q):
    models, idle, full, guns, before, after = q
    clip, at = piece(full)
    back = at[0] > at[1] if at else clip.lower().find("disarm") >= 0
    path, m, a, W, H, R = dense(models, clip)
    last, n, F = still(H, R, back), a["frames"], axes(models, idle)
    lo_, hi_ = (0, min(n, last + before)) if back else (max(1, last - before), min(n - 1, last + after))
    if at:
        last, lo_, hi_ = at[1], min(at), max(at)
    keep = some(14)
    w_ = LH.skin_of()[1][keep]
    palm = np.char.find(w_, "finger") < 0
    G = [gun(Path(models) / p, F, ()) for p in guns]
    N = {f: {k: v @ np.linalg.inv(W[f]["fpv_weapon"]) @ F for k, v in W[f].items()} for f in range(lo_, hi_ + 1)}
    c0 = N[lo_ if back else hi_]["bip01 l hand"][3, :3] * 1e3
    D = [solid(V, T, c0 - 170, c0 + 170) for V, T in G]
    FI, hold = np.linalg.inv(F)[:3, :3], None

    def deep(go, c, step=1):
        o = []
        for f, (h, r) in way(H, R, lo_, hi_, np.array(go) @ FI, c, back).items():
            if (f - (lo_ if back else hi_)) % step:
                continue
            s = skin(posed(N[f], h @ F, {j: OC.mat(r[j]) for j in ALLJ}), keep)
            d = np.minimum.reduce([p(s) for p in D])
            o.append([-d[~palm].min(), -d[palm].min()])
        o = np.maximum(np.array(o), 0)
        e = o[0 if back else -1]                                         # as deep as on the hold itself is no fault
        return np.maximum(0, o - np.maximum(e, 1.0)).sum(1).max(), o.max(0).round(1).tolist()
    best = None
    for z in (0, 30, 60):                                                # forward only if sideways and down is not enough
        if z and best[0] < 4:
            break
        for c in (.5, .65, .35):
            for y in (0, -20, -40, -60):
                for x in (0, -20, -40, 20):
                    k, _ = deep((x, y, z), c, 3)
                    k += .02 * np.linalg.norm((x, y, z))
                    if best is None or k < best[0] - 1e-6:
                        best = k, (x, y, z), c
    return full, [lo_, hi_, (np.array(best[1]) @ FI).round(3).tolist(), best[2]], "hold at frame %d; frames %d to %d by way of %s, deepest finger and palm %s" % (last, lo_, hi_, best[1], deep(best[1], best[2])[1])


def land(models, idle, grip, guns, clips, before=12, after=5):
    """Lets the hand come to its hold, and leave it, without a jump: looks for a way round the gun, keeps it in grip.json and gives it to the clips."""
    G = json.loads(Path(grip).read_text())
    with ProcessPoolExecutor(min(6, len(clips))) as ex:
        found = list(ex.map(_land, [(models, idle, c, guns, before, after) for c in clips]))
    for clip, plan, said in found:                                       # only now: two pieces of one clip are looked for in the same file
        G.setdefault("land", {})[clip] = plan
        walk(models, clip, plan)
        print(clip, said, flush=True)
    Path(grip).write_text(json.dumps(G, indent=1))


def turn(models, clip, a, b):
    """The wrist turns evenly from its place in frame a to that in frame b. On the way from a handle to the fore-end the BAR's wound back first and then whipped round by 180 degrees (found by play, 2027-01-01)."""
    path, m, o, W, _, _ = dense(models, clip)
    up = next(m["frames"][q["parent"] - 1]["name"].lower() for q in m["frames"] if q["name"].lower() == "bip01 l hand")
    R = OC.steady([quat(w["bip01 l hand"] @ np.linalg.inv(w[up])) for w in W])
    p, q = np.array(R[a]), np.array(R[b])
    w = np.arccos(np.clip(p @ q, -1, 1))
    for f in range(a, b + 1):
        t = (f - a) / (b - a)
        t = t * t * (3 - 2 * t)
        R[f] = (np.sin((1 - t) * w) * p + np.sin(t * w) * q) / np.sin(w)
    keys = [(k["name"], OC.keys_of(o, k)) for k in o["objects"]]
    next(k for n, k in keys if n.lower() == "bip01 l hand")["rot"] = [(f, tuple(map(float, v))) for f, v in enumerate(OC.steady(R))]
    Path(path).write_bytes(OC.build(o["frames"], keys, o["raw"][6:14]))


def closed(models, base, grip):
    """For the end of a gun's make(): nothing if it has no grip.json."""
    if Path(grip).exists():
        apply(models, base, grip)
        G = json.loads(Path(grip).read_text())
        for what, do in (("turn", lambda clip, p: turn(models, clip, *p)), ("land", lambda clip, p: walk(models, clip, p))):
            for clip, plan in G.get(what, {}).items():
                if clip.startswith(base):
                    do(clip, plan)


if __name__ == "__main__":
    what, models, clip, grip, *rest = sys.argv[1:]
    if what == "land":                                                   # GUN.4ds[,GUN2.4ds] CLIP ...
        land(models, clip, grip, rest[0].split(","), rest[1:])
    elif what == "apply":
        apply(models, clip, grip, rest or None)
    else:
        o = dict(r.split("=") for r in rest[1:])
        fit(models, clip, grip, rest[0].split(","), tuple(q.lower() for q in o.get("skip", "").split(",") if q), [float(v) for v in o["side"].split(",")] if "side" in o else None)
