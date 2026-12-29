"""breda30_hands.py : lays the player's hands on the parts of the Breda Mod. 30 that they hold.
    breda30_hands.py lib            the finger poses of the game's own first-person clips -> work/handlib.npz
    breda30_hands.py fit [HOLD...]  -> hold_<name>.json (needs work/solid_*.npz: breda30_solid.py)
A hold = the hand's place in the axes of what it holds (millimetres; `box`, `pull` and `loop`: the shut magazine's) and the turns of its 14 finger joints. The fingers start from poses the game itself has, left hands
mirrored for the right and the other way round, and leave them only a little: so they never look broken."""
import functools
import glob
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.dont_write_bytecode = True
sys.path[:0] = [str(HERE), str(ROOT)]
import config

config.setup_sys_path()
import hands as HD
import numpy as np
import weapon_kit as wk
from own_clips import turn

HANDS = str(config.REPO / "mods" / "First_Person_Arms" / "Models" / "FPV_hands.4ds")
J = ("0", "01", "1", "11", "12", "2", "21", "22", "3", "31", "32", "4", "41", "42")
UP = {j: "hand" if len(j) == 1 else "finger" + (j[0] if j[1] == "1" else j[0] + "1") for j in J}
SEEDS = config.REPO / "mods" / "Light_Machine_Guns" / "Models"
MIRROR = np.array([-1.0, 1, -1])                     # a turn (axis times angle) seen in the other hand
unit = lambda v: np.asarray(v, float) / np.linalg.norm(v)


def vec(R):
    """Turn R (rows) as axis times angle, radians."""
    a = np.arccos(np.clip((np.trace(R) - 1) / 2, -1, 1)); w = np.array([R[1, 2] - R[2, 1], R[2, 0] - R[0, 2], R[0, 1] - R[1, 0]])
    if a > 3.1: q = np.array(wk.quat(R), float); w = -q[:3] if np.abs(turn(q[:3] / np.linalg.norm(q[:3]) * a) - R).max() > .1 else q[:3]
    v = a * w / (np.linalg.norm(w) + 1e-12)
    return v if np.abs(turn(v) - R).max() <= np.abs(turn(-v) - R).max() else -v


def _clip(f):
    base = Path(f).name[:-4]; o = []
    try:
        mx = wk.pose_clip(base, 0, models_dir=config.UNPACKED_MODELS_DIR)[1]
        for k in range(0, mx + 1, 6):
            N = {a.lower(): b for a, b in wk.pose_clip(base, k, models_dir=config.UNPACKED_MODELS_DIR)[0].items()}
            for s, m in (("r", 1), ("l", MIRROR)): o.append([vec((N["bip01 %s finger%s" % (s, j)] @ np.linalg.inv(N["bip01 %s %s" % (s, UP[j])]))[:3, :3]) * m for j in J])
    except (KeyError, FileNotFoundError, NotImplementedError, AssertionError, ValueError): pass
    return o


def lib():
    F = sorted(glob.glob(glob.escape(str(config.UNPACKED_MODELS_DIR)) + "/[#]FPV*.5DS"))[::2]; A = []
    with ProcessPoolExecutor(8) as ex:
        for o in ex.map(_clip, F, chunksize=8): A += o
    A = np.array(A); keep = []
    for i in np.random.default_rng(1).permutation(len(A)):
        if all(np.abs(A[i] - A[k]).max() > .22 for k in keep): keep.append(i)
        if len(keep) >= 900: break
    np.savez(HERE / "work" / "handlib.npz", v=A[keep]); print("LIB", len(F), "clips", len(A), "poses", len(keep), "kept")


@functools.lru_cache(None)
def rig(s):
    """The hand's skin alone: (bones, first bone's number of each point, points, second, weight, inverse rest places, joints' places in their parents, triangles' points)."""
    v, f, _, par, inv, vj, names, _ = HD.load(HANDS); low = [n.lower() for n in names]; own = ["bip01 %s hand" % s] + ["bip01 %s finger%s" % (s, j) for j in J]
    idx = {n: i for i, n in enumerate(own)}; jn = vj[:, 0] - 1; pa = np.r_[0, par][vj[:, 0]] - 1
    k = np.array([i for i in range(len(vj)) if low[jn[i]] in idx]); a = np.array([idx[low[jn[i]]] for i in k]); b = np.array([idx.get(low[pa[i]], 0) for i in k])
    N = wk.pose_clip("#FPVBrenIdle1up", 0, models_dir=config.UNPACKED_MODELS_DIR)[0]; N = {q.lower(): m for q, m in N.items()}
    at = np.array([(N["bip01 %s finger%s" % (s, j)] @ np.linalg.inv(N["bip01 %s %s" % (s, UP[j])]))[3, :3] for j in J])
    I = np.array([inv[low.index(n)] for n in own]); w = vj[k, 1] / 256.0; P = np.c_[v[k, :3], np.ones(len(k))]
    return P, a, b, w, I, at


def bones(s, H, F):
    """Places of hand and finger joints: H the hand's 4 x 4 (metres), F the 14 turns."""
    at = rig(s)[5]; W = [H]; n = {"hand": 0}
    for i, j in enumerate(J):
        L = np.eye(4); L[:3, :3] = turn(F[i]); L[3, :3] = at[i]; W.append(L @ W[n[UP[j]]]); n["finger" + j] = i + 1
    return np.array(W)


def skin(s, H, F, sub=None):
    """Its points in millimetres."""
    P, a, b, w, I, _ = rig(s); A = np.einsum("nij,njk->nik", I, bones(s, H, F))
    if sub is not None: P, a, b, w = P[sub], a[sub], b[sub], w[sub]
    return (np.einsum("ni,nij->nj", P, A[a]) * (1 - w)[:, None] + np.einsum("ni,nij->nj", P, A[b]) * w[:, None])[:, :3] * 1e3


@functools.lru_cache(None)
def solid(k):
    if k == "under":                                      # what the left hand holds, and the magazine as a full block, all the way from half open on, 3 mm larger
        import breda30 as M; at, D = solid("left"); D = D.copy(); g = np.stack(np.meshgrid(*[np.arange(n) * at[3] + o for n, o in zip(D.shape, at[:3])], indexing="ij"), -1)
        lo, hi, pin = np.array([M.MX, M.MY - M.MH - 1, M.M0 - 3.6]) - 3, np.array([M.MX + M.ML, M.MY + M.MH + 1, M.M1 + 3.4]) + 3, np.array(M.HINGE)
        for w in np.radians(np.arange(45, 91, 5)):
            c, n = np.cos(w), np.sin(w); q = (g - pin) @ np.array([[c, 0, n], [0, 1, 0], [-n, 0, c]]).T + pin; o = np.maximum(lo - q, q - hi); D = np.minimum(D, np.linalg.norm(np.maximum(o, 0), axis=-1) + np.minimum(o.max(-1), 0))
        return at, D
    if k in ("block", "loop block"):                                      # the shut magazine as a full block: its sheets are so thin that a finger would be through them and in the hollow behind
        import breda30 as M; at, D = solid("box" if k == "block" else "loop"); g = np.stack(np.meshgrid(*[np.arange(n) * at[3] + o for n, o in zip(D.shape, at[:3])], indexing="ij"), -1)
        o = np.maximum(np.array([M.MX, M.MY - M.MH, M.M0 - 3.6]) - g, g - np.array([M.MX + M.ML, M.MY + M.MH, M.M1 + 3.4])); return at, np.minimum(D, np.linalg.norm(np.maximum(o, 0), axis=-1) + np.minimum(o.max(-1), 0))
    z = np.load(HERE / "work" / ("solid_%s.npz" % k)); return z["at"], z["d"].astype(float)


def dist(k, p):
    """Distance to the solids at points (mm), between the grid's places; outside the grid far away."""
    at, d = solid(k); q = (p - at[:3]) / at[3]; n = np.array(d.shape); out = ((q < 0) | (q >= n - 1.001)).any(1); q = np.clip(q, 0, n - 1.001); i = q.astype(int); u = q - i; r = 0
    for c in range(8):
        o = np.array([c & 1, c >> 1 & 1, c >> 2 & 1]); r = r + np.prod(np.where(o, u, 1 - u), 1) * d[tuple((i + o).T)]
    return np.where(out, 25.0, r)


# what every hold wants: side, solids, which way the fingers and the palm point (as they would without looking at the gun), the place held and where in the hand it lies (hand's axes, mm: x to the fingers, z out of the
# palm), the fingertips that touch, `to` a fingertip that goes to a point (the index on the trigger), palm: it lies on, `seed` a finished hand to begin with, how freely the hand turns (radians), which clip's hand to begin with
HOLDS = {
    "grip": dict(s="r", k="grip", x=(-.05, -.12, .98), z=(-1, -.10, -.03), at=(0, -36, 6), h=(72, 2, 30), tips=("0", "2", "3", "4"), sig=.07, to={"1": (0, -9, 53.5)}, palm=1, seed=("#FPVZb26Idle1", (0, 13, 0))),
    "left": dict(s="l", k="left", x=(.80, .10, .58), z=(.05, 1, .05), at=(0, 28, 418), h=(82, 0, 18), tips=("0", "1", "2", "3", "4"), sig=.25, palm=1),
    "under": dict(s="l", k="under", x=(.80, .10, .58), z=(.05, 1, .05), at=(0, 28, 418), h=(82, 0, 18), tips=("0", "1", "2", "3", "4"), sig=.25, palm=1, seed="left"),      # out of the open magazine's way
    "box": dict(s="r", k="block", x=(-.30, -.10, .95), z=(-.92, .10, -.25), at=(160, 58, 312), h=(88, 6, 28), tips=("0", "1", "2", "3"), sig=.35),
    "pull": dict(s="r", k="block", x=(.83, -.10, .55), z=(-.52, .15, .84), at=(128, 58, 282), h=(92, 4, 26), tips=("0", "1", "2", "3"), sig=.30),
    "loop": dict(s="r", k="loop block", x=(.95, -.20, .18), z=(-.15, .05, .98), at=(-8, 58, 311), h=(118, 26, 34), tips=("0", "1", "2"), sig=.35, curl="34"),
    "cock": dict(s="r", k="cock", x=(-.45, .25, .86), z=(-.88, .05, -.46), at=(31, 24, 202), h=(98, 6, 22), tips=("1", "2"), sig=.45, to={"1": (29, 38, 213), "2": (29, 21, 213)}, curl="34"),
}


def base(h):
    x = unit(h["x"]); z = np.array(h["z"], float); z = unit(z - x * (z @ x)); return np.array([x, np.cross(z, x), z])


def place(R, off):
    H = np.eye(4); H[:3, :3] = R; H[3, :3] = np.asarray(off) * 1e-3; return H


def parts(s):
    """Per point: which finger (0 thumb ... 4, 5 palm) and whether it is the inner side of the last joint."""
    P, a, *_ = rig(s); f = np.where(a == 0, 5, np.array([0] + [int(j[0]) for j in J])[a]); end = np.isin(a, [1 + J.index(j) for j in ("01", "12", "22", "32", "42")]); return f, end


def pads(s, F):
    """The fingertips' inner sides, from a stretched hand: the end joints' points nearest the side they bend to."""
    f, end = parts(s); P, a, b, w, I, _ = rig(s); L = np.einsum("ni,nij->nj", P, I[a])[:, :3] * 1e3; o = {}
    for q in range(5):
        i = np.flatnonzero((f == q) & end); l = L[i]; o[str(q)] = i[(l[:, 2] > np.quantile(l[:, 2], .72)) & (l[:, 0] > np.quantile(l[:, 0], .30)) & (l[:, 0] < np.quantile(l[:, 0], .85))]
    return o


def fit(name):
    h = HOLDS[name]; s, R0 = h["s"], base(h); f, _ = parts(s); pad = pads(s, None); m = MIRROR if s == "l" else 1; Lb = np.load(HERE / "work" / "handlib.npz")["v"] * m
    want = np.array(h["at"], float); hand = np.array(h["h"], float) * ([1, -1, 1] if s == "l" else 1); sig = h["sig"]; to = {t: np.array(v, float) for t, v in h.get("to", {}).items()}; rng = np.random.default_rng(3)
    sub = np.sort(np.r_[rng.choice(len(f), 420, replace=False), np.concatenate([pad[t][:8] for t in [*h["tips"], *to]])]); fs = f[sub]; wt = np.where(fs == 5, .8, 1.0); ps = {t: np.flatnonzero(np.isin(sub, pad[t])) for t in h["tips"]}; pw = {t: np.flatnonzero(np.isin(sub, pad[t])) for t in to}

    def rough(R, F, off):
        p = skin(s, place(R, off), F, sub); d = dist(h["k"], p); return (np.maximum(0, -d) ** 2 * wt).mean() * 6 + sum(min(abs(d[ps[t]].mean()), 25) ** 1.2 for t in h["tips"]) * .8 + sum(min(np.linalg.norm(p[pw[t]].mean(0) - v), 60) for t, v in to.items()) * .5 + (abs(np.sort(d[fs == 5])[:12].mean()) * .8 if h.get("palm") else 0)
    O = [R0] + [turn(v) @ R0 for v in rng.normal(size=(5, 3)) * sig * .7]; c = []
    for F in Lb:
        for R in O[:2]: off = want - hand @ R; c.append((rough(R, F, off), F, R, off))
    c.sort(key=lambda q: q[0]); d_ = []
    if isinstance(h.get("seed"), str):                   # begin with another hold of ours
        H, F, _ = load(h["seed"]); R0 = H[:3, :3]; c = []
        for v in np.r_[[[0, 0, 0]], rng.normal(size=(60, 3)) * (6, 3, 6)]:
            for u in (0, .12, .25, .4): G = F.copy(); G[2:, 1] *= 1 - u; o1 = H[3, :3] * 1e3 + v; d_.append((rough(R0, G, o1), G, R0, o1))
    elif "seed" in h:                                    # begin with the finished hand of another of our guns
        N = {a.lower(): b for a, b in wk.pose_clip(h["seed"][0], 0, models_dir=SEEDS)[0].items()}; G = np.linalg.inv(N["fpv_weapon"]); H = N["bip01 %s hand" % s] @ G; R0 = H[:3, :3]; c = []
        F = np.array([vec((N["bip01 %s finger%s" % (s, j)] @ np.linalg.inv(N["bip01 %s %s" % (s, UP[j])]))[:3, :3]) for j in J]); F[11:, 1] = F[8:11, 1] * (1, 1, .9); F[11, [0, 2]] = F[8, [0, 2]]      # the little finger as the ring finger
        for v in np.r_[[[0, 0, 0]], rng.normal(size=(60, 3)) * (2, 3, 5)]: o1 = H[3, :3] * 1e3 + h["seed"][1] + v; d_.append((rough(R0, F, o1), F, R0, o1))
    for _, F, R, off in c[:40]:
        for R1 in O:
            for v in np.r_[[[0, 0, 0]], rng.normal(size=(9, 3)) * 13]: o1 = want - hand @ R1 + v; d_.append((rough(R1, F, o1), F, R1, o1))
    d_.sort(key=lambda q: q[0]); top = []
    for q in d_:
        if all(np.abs(q[1] - t[1]).max() > .3 or np.linalg.norm(q[3] - t[3]) > 9 for t in top): top.append(q)
        if len(top) == 5: break
    best = None
    for c0, F0, R1, o1 in top:
        # unknown: place (mm / 10), turn of the hand, turns of the joints (the end joints only bend)
        free = np.array([(i, k) for i, j in enumerate(J) for k in range(3) if len(j) == 1 or k == 1]); n = 6 + len(free); tol = np.array([.16 if len(J[i]) == 1 and k != 1 else .30 for i, k in free]) * (.35 if isinstance(h.get("seed"), tuple) else 1)

        def put(x):
            F = F0.copy(); F[free[:, 0], free[:, 1]] += x[6:]; return turn(x[3:6]) @ R1, o1 + x[:3] * 10, F

        def res(x):
            R, o, F = put(x); p = skin(s, place(R, o), F); d = dist(h["k"], p); k = rng_all
            a = np.maximum(0, .6 - d[k]) * np.where(f[k] == 5, .16, .22); t = [np.clip(d[pad[q]], -9, 30).mean() * .55 for q in h["tips"]]
            low = np.maximum(0, F[[i for i, j in enumerate(J) if len(j) == 2], 1] - .02) * 12                             # no joint bends backwards (bending is minus)
            t += [e for q, v in to.items() for e in np.clip(p[pad[q]].mean(0) - v, -30, 30) * .5]
            if h.get("palm"): t += [np.sort(d[f == 5])[:120].mean() * .5]
            return np.r_[a, t, x[:3] * 10 / (7 if isinstance(h.get("seed"), tuple) else 14) * .5, (vec(turn(x[3:6]) @ R1 @ R0.T)) / sig * .7, x[6:] / tol * .45, low]
        rng_all = np.arange(0, len(f), 3); x, lam = np.zeros(n), 1.0; r = res(x); st = np.r_[np.full(3, .05), np.full(n - 3, .004)]
        for it in range(14):
            A = np.stack([(res(x + st * (np.arange(n) == i)) - r) / st[i] for i in range(n)], -1); Q, g, ok = A.T @ A, A.T @ r, False
            for _ in range(5):
                dx = -np.linalg.solve(Q + lam * np.diag(np.diag(Q) + 1e-3), g); u = res(x + dx)
                if u @ u < r @ r: ok = r @ r - u @ u > 2e-3 * (r @ r); x, r, lam = x + dx, u, lam * .4; break
                lam *= 3
            if not ok: break
        if best is None or r @ r < best[0]: best = (r @ r, *put(x))
    c, R, o, F = best
    for q in h.get("curl", ()):                           # fingers that hold nothing lie bent into the hand
        i = J.index(q); F[i], F[i + 1], F[i + 2] = (0, -1.05, 0), (0, -1.25, 0), (0, -.70, 0)
    d = dist(h["k"], skin(s, place(R, o), F))
    print("HOLD %-5s cost %.1f  deepest finger %.1f palm %.1f mm  tips %s  turned %.0f deg" % (name, c, max(0, -d[f < 5].min()), max(0, -d[f == 5].min()), {t: round(float(d[pad[t]].mean()), 1) for t in "01234"}, np.degrees(np.linalg.norm(vec(R @ R0.T)))), flush=True)
    (HERE / ("hold_%s.json" % name)).write_text(json.dumps({"side": s, "R": np.round(R, 5).tolist(), "at": np.round(o, 2).tolist(), "fingers": np.round(F, 4).tolist()}) + "\n", newline="\n")


def load(name):
    j = json.loads((HERE / ("hold_%s.json" % name)).read_text()); return place(np.array(j["R"]), j["at"]), np.array(j["fingers"]), j["side"]


if __name__ == "__main__":
    if sys.argv[1] == "lib": lib()
    else:
        with ProcessPoolExecutor(6) as ex: list(ex.map(fit, sys.argv[2:] or list(HOLDS)))
