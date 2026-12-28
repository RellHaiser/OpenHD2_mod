"""hand_fit.py : lays the game's right hand on a gun by numbers. The hand stands still against the gun in the clips; only the index finger moves.
Least squares over the hand's place and small natural turns of the finger joints: no skin in the gun, thumb along the side, fingertips on the grip, the last joint of the index on the trigger's
front at rest and pulled. Two rounds: the whole hand from several places, then the index alone from several bends. A gun gives a Spec (all in millimetres, gun axes: x right, y up, z forward);
`fit(spec, "fingers.json")` writes what own_clips.make needs. Look at the result from the left and the right: a distance alone does not know which side of the trigger a finger is on."""
import json
import os
import tempfile
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

import config
import hands as HD
import natural as NA
import weapon_kit as wk
from own_clips import turn as _turn

GAME_HANDS = str(wk._find_ci(config.UNPACKED_MODELS_DIR, "FPV_hands.4ds"))
OUR_HANDS = config.REPO / "mods" / "First_Person_Arms" / "Models" / "FPV_hands.4ds"
HANDS = str(OUR_HANDS) if OUR_HANDS.exists() else GAME_HANDS                                  # the hand the player sees (12-27)
NATURAL = np.load(Path(__file__).resolve().parent / "natural_hand.npz")                       # every joint's turns in the game's own clips (natural.py)
HINGE = ("01", "11", "12", "21", "22", "31", "32", "41", "42")                                # these only bend (y)
KIDS = {"0": ["01"], "1": ["11", "12"], "11": ["12"], "2": ["21", "22"], "21": ["22"], "3": ["31", "32"], "31": ["32"], "4": ["41", "42"], "41": ["42"]}
ORDER = ("0", "01", "1", "11", "12", "2", "21", "22", "3", "31", "32", "4", "41", "42")


@dataclass
class Spec:
    base: str                                       # the clips' name
    solids: object                                  # function: points -> distance to the gun without its trigger
    trigger: np.ndarray                             # its outline [(z, y)]
    pin: tuple                                      # and pin (z, y)
    pulled: float                                   # degrees it turns back, or millimetres it slides back (slides=True)
    slides: bool = False
    half: float = 3.7                               # half its width
    flip: np.ndarray = field(default_factory=lambda: np.eye(4))      # from the clip's gun axes (m) to these
    guard: tuple = None                             # (outline [(z, y)] of the trigger guard with its hole, half its width): forbidden for all but the index. A thin strip can go
    #                                                 right through a finger without any skin lying in it
    shot: int = 2                                   # frame of Shot with the trigger pulled
    touch_y: float = 0.0                            # height of the fingertip on the trigger
    thumb_x: float = -20.0                          # the thumb's middle joint lies this far to the left
    thumb: tuple = None                             # or its whole place
    thumb_down: tuple = (.10, .45)                  # how far down it points, least and most (sine)
    thumb_ahead: float = 14.0                       # how strongly the thumb points forward
    thumb_skin: float = 2.5                         # how strictly the thumb stays out of the gun (against the other fingers)
    thumb_pull: float = 0.5                         # how strongly the thumb is drawn there
    wrap: float = 12.0                              # half as wide, left grip: the three fingertips lie beyond it
    starts: tuple = ((0, 0, 0), (0, -5, -3), (0, 4, -4), (0, 0, -8), (2, 8, -6), (0, -9, -7))
    heel: float = None                              # bottom of the grip (y): the little finger stays above it, clear of the magazine's way out
    late: object = None                             # solids that only count in the second round, for the joints in `loose` (a magazine's finger rest: grip first, then tuck the little finger in)
    loose: tuple = ()
    lo: tuple = (-26.0, -84.0, -90.0)
    hi: tuple = (26.0, 62.0, 66.0)


def poly(P, q):
    """Signed distance of the points q (z, y) to the polygon P, minus inside."""
    a, b = P, np.roll(P, -1, 0)
    e, w = b - a, q[:, None] - a[None]
    t = np.clip((w * e).sum(-1) / np.maximum((e * e).sum(-1), 1e-9), 0, 1)
    d = np.sqrt(((w - e[None] * t[..., None]) ** 2).sum(-1).min(1))
    c = (a[None, :, 1] <= q[:, None, 1]) != (b[None, :, 1] <= q[:, None, 1])
    x = a[None, :, 0] + (q[:, None, 1] - a[None, :, 1]) * e[None, :, 0] / np.where(e[:, 1] == 0, 1e-9, e[:, 1])[None]
    return np.where((c & (q[:, None, 0] < x)).sum(1) % 2 == 1, -d, d)


def plate(P, q, x0, x1, r=0.0):
    """The same for the outline P between x0 and x1, its edges rounded with r."""
    d = np.stack([poly(np.asarray(P, float), q[:, [2, 1]]) + r, np.abs(q[:, 0] - (x0 + x1) / 2) - (x1 - x0) / 2 + r], -1)
    return np.minimum(d.max(1), 0) + np.linalg.norm(np.maximum(d, 0), axis=1) - r


def from_mesh(glb, skip, lo, hi, shift=(0.0, 0.0, 0.0), reach=14):
    """Distance function of a finished Sculta model (without the parts `skip`): what lies between its left and right outside counts as solid. For guns whose outlines are not at hand; about 0.5 mm."""
    import close as C
    import sculta as SC
    V, F, m = [], [], 0
    for name, v, t in SC.load(str(glb)):
        if name not in skip:
            v = np.asarray(v, float) * 1e3 + np.array(shift)
            V.append(v)
            F.append(np.asarray(t) + m)
            m += len(v)
    V, F = np.vstack(V), np.vstack(F)
    ax = [np.arange(lo[i], hi[i] + .1) for i in range(3)]
    h, w = len(ax[1]), len(ax[2])
    side = []
    for s in (1, -1):                                                                          # from the right, from the left
        i, l = C._raster(V[:, 2] - lo[2] + .5, V[:, 1] - lo[1] + .5, -s * V[:, 0], F, w, h)
        x = np.full(w * h, np.nan)
        k = np.flatnonzero(i >= 0)
        x[k] = (V[F[i[k]], 0] * l[k]).sum(1)
        side.append(x.reshape(h, w))
    X = ax[0][:, None, None]
    full = np.nan_to_num((X <= side[0][None]) & (X >= side[1][None])).astype(bool)

    def far(a):                                                                                # distance to the nearest True, up to `reach`
        d = np.where(a, 0.0, 1e6)
        for n in range(3):
            e = d.copy()
            for k in range(1, reach + 1):
                for q in (k, -k):
                    r = np.roll(d, q, n)
                    r[tuple(slice(None) if j != n else (slice(0, q) if q > 0 else slice(q, None)) for j in range(3))] = 1e6
                    e = np.minimum(e, r + k * k)
            d = e
        return np.sqrt(np.minimum(d, reach * reach))

    grid = far(full) - far(~full)
    grid = np.where(grid > 0, grid - .5, grid + .5)

    def dist(q):
        f = np.clip((q - np.array(lo)) / 1.0, 0, np.array(grid.shape) - 1.001)
        i = f.astype(int)
        t, d = f - i, 0.0
        for c in range(8):
            o = np.array([c & 1, c >> 1 & 1, c >> 2])
            d = d + grid[tuple((i + o).T)] * np.prod(np.where(o, t, 1 - t), 1)
        return d

    return dist


def strip(line, q, t, h):
    """A bent strip (trigger guard): t thick, 2 h wide."""
    g = np.asarray(line, float)
    p = q[:, [2, 1]]
    d = np.minimum.reduce([np.linalg.norm(p - (a + (b - a) * np.clip(((p - a) @ (b - a)) / ((b - a) @ (b - a)), 0, 1)[:, None]), axis=1) for a, b in zip(g[:-1], g[1:])]) - t / 2
    return np.maximum(d, np.abs(q[:, 0]) - h)


def pulled(S, a):
    if S.slides:
        return S.trigger - np.array([a, 0.0])
    c, s = np.cos(np.radians(a)), np.sin(np.radians(a))
    q = S.trigger - np.array(S.pin)
    return np.array(S.pin) + np.stack([q[:, 0] * c + q[:, 1] * s, -q[:, 0] * s + q[:, 1] * c], -1)


class Hand:
    def __init__(s, S, ev, f, d=None):
        Q, _ = wk.pose_clip(S.base + ev, f, models_dir=d or config.UNPACKED_MODELS_DIR)
        I = np.linalg.inv(Q["fpv_weapon"]) @ S.flip
        s.N = {k.lower(): Q[k] @ I for k in Q}
        v, F, _, par, inv, vj, names, _ = HD.load(HANDS)
        s.low = [n.lower() for n in names]
        for i, n in enumerate(s.low):                                                         # a fingertip the clip leaves out (the P08's shot) follows the joint before it
            if n not in s.N and "finger" in n:
                p = n[:-1] + str(int(n[-1]) - 1) if n[-1] == "2" else n[:-1]
                s.N[n] = np.linalg.inv(inv[i]) @ inv[s.low.index(p)] @ s.N[p]
        s.rest = {n.lower(): np.linalg.inv(inv[i]) for i, n in enumerate(names)}
        s.v, s.inv, s.vj, s.par = np.c_[v[:len(vj), :3], np.ones(len(vj))], inv, vj, par
        w = np.array(["" if j == 0 else s.low[j - 1] for j in vj[:, 0]])
        own = np.array([(" r finger" in n) or n.endswith("r hand") for n in w])
        T = F[(F < len(vj)).all(1)]
        T = T[own[T].any(1)]
        s.T, s.B = T, np.array([(i, j, 3 - i - j) for i in range(4) for j in range(4 - i)], float) / 3 if len(T) < 2500 else np.full((1, 3), 1 / 3)      # a fine mesh: one place on each triangle will do
        s.of = np.repeat(w[T[:, 0]], len(s.B))
        s.dense = min(1.0, (7420 / max(1, len(s.of))) ** .5)                                 # as much weight for the skin whatever the number of places
        s.w = np.where(np.char.find(s.of, "finger0") >= 0, S.thumb_skin, 1.0) * np.where(np.char.find(s.of, "finger") >= 0, 1.0, .33)                          # the palm may press in: nobody sees it
        s.m = {k: np.nonzero(np.char.endswith(s.of, k))[0] for k in ("finger01", "finger22", "finger32", "finger42", "finger12")}
        s.others = np.nonzero((np.char.find(s.of, "finger") >= 0) & (np.char.find(s.of, "finger1") < 0))[0]
        s.little = np.nonzero(np.char.find(s.of, "finger4") >= 0)[0]
        s.index = np.nonzero(np.char.find(s.of, "finger1") >= 0)[0]

    def pose(s, off, t):
        N, D = dict(s.N), np.eye(4)
        D[3, :3] = np.array(off) * 1e-3
        for n in N:
            if " r " in n:
                N[n] = N[n] @ D
        if "h" in t and np.any(t["h"]):                                                          # the wrist: the whole hand turns about it
            R = np.eye(4)
            R[:3, :3] = _turn(t["h"])
            M = np.linalg.inv(N["bip01 r hand"]) @ R @ N["bip01 r hand"]
            for n in N:
                if n == "bip01 r hand" or " r finger" in n:
                    N[n] = N[n] @ M
        for k in ORDER:
            if k in t and np.any(t[k]):
                b, R = "bip01 r finger" + k, np.eye(4)
                R[:3, :3] = _turn(t[k])
                nw = R @ N[b]
                M = np.linalg.inv(N[b]) @ nw
                N[b] = nw
                for c in KIDS.get(k, ()):
                    N["bip01 r finger" + c] = N["bip01 r finger" + c] @ M
        return N

    def samples(s, N):
        M = np.array([np.eye(4)] + [s.inv[i] @ N[n] for i, n in enumerate(s.low)])
        j, w = s.vj[:, 0], s.vj[:, 1] / 256.0
        A = M[j] * (1 - w)[:, None, None] + M[np.r_[0, s.par][j]] * w[:, None, None]
        return np.einsum("bk,fkd->fbd", s.B, np.einsum("ni,nij->nj", s.v, A)[:, :3][s.T] * 1e3).reshape(-1, 3)


# how far each joint may go, radians, about its axes: x = twist, y = bend, z = sideways (tried on the game's hand; the thumb mixes them); 0 = not at all. off: millimetres
ALL = [("off", (.8, 2.0, 2.0)), ("h", (.10, .16, .16)), ("0", (.30, .45, .45)), ("01", (0, .40, 0)), ("1", (.05, .25, .14)), ("11", (0, .40, 0)), ("12", (0, .35, 0)), ("s11", (0, .40, 0)), ("s12", (0, .35, 0)),
       ("2", (0, .25, .03)), ("21", (0, .30, 0)), ("22", (0, .22, 0)), ("3", (0, .25, .03)), ("31", (0, .30, 0)), ("32", (0, .22, 0)), ("4", (0, .25, .03)), ("41", (0, .30, 0)), ("42", (0, .22, 0))]
INDEX = {"1": (.08, .30, .20), "11": (0, .60, 0), "12": (0, .45, 0), "s11": (0, .60, 0), "s12": (0, .45, 0)}
RANGE = {j: (float(np.percentile(NA.vec(NATURAL[j])[:, 1], 1)) - 5, float(np.percentile(NA.vec(NATURAL[j])[:, 1], 99)) + 4) for j in HINGE}


def unnatural(N, rest):
    """Per joint, how many degrees it turns beyond what the game's own hands do: hinges against their range, sideways not at all; the thumb's root and the knuckles against the nearest pose of the game (8 degrees free)."""
    o = []
    for j in NA.J:
        R = NA.turns(N, rest, j)
        if j in HINGE:
            v = NA.vec(R)
            o.append(np.hypot(max(0.0, RANGE[j][0] - v[1], v[1] - RANGE[j][1]), max(0.0, float(np.hypot(v[0], v[2])) - 1.0)))
        else:
            c = (np.einsum("ij,kij->k", R, NATURAL[j]) - 1) / 2
            o.append(max(0.0, float(np.degrees(np.arccos(np.clip(c.max(), -1, 1)))) - 8.0))
    return np.array(o)


class Fit:
    def __init__(s, S, field_, start=(0, 0, 0), keep=None, bend=None):
        s.S, s.F, s.keep, s.start = S, field_, keep, np.array(start, float)
        s.second = {**INDEX, **{k: (0, .55, 0 if k in HINGE else .10) for k in S.loose}}
        s.keys = [(k, s.second.get(k, (0, 0, 0)) if keep else v) for k, v in ALL]
        s.sig = np.array([v for _, q in s.keys for v in q], float)
        s.free = np.nonzero(s.sig)[0]
        s.H = Hand(S, "Idle1", 0), Hand(S, "Shot", S.shot)
        s.x0 = np.zeros(len(s.free))
        if bend is not None:
            s.x0[[1, 3, 6]] = bend
        q = s.H[0].samples(s.H[0].N)
        s.thumb = np.array(S.thumb) if S.thumb else np.r_[S.thumb_x, q[s.H[0].m["finger01"]].mean(0)[1:]]

    def split(s, x):
        f = np.zeros(len(s.sig))
        f[s.free] = x
        o = {k: f[3 * i:3 * i + 3] for i, (k, _) in enumerate(s.keys)}
        o["off"] = o["off"] + s.start
        if s.keep:
            o.update({k: np.array(v) for k, v in s.keep.items() if k not in s.second})
        return o

    def dist(s, q, a, blade):
        S = s.S
        lo = np.array(S.lo)
        f = q - lo
        ok = ((f >= 0) & (f < np.array(s.F.shape) - 1.001)).all(1)
        f = np.where(ok[:, None], f, 0.0)
        i = f.astype(int)
        t, d = f - i, 0.0
        for c in range(8):
            o = np.array([c & 1, c >> 1 & 1, c >> 2])
            d = d + s.F[tuple((i + o).T)] * np.prod(np.where(o, t, 1 - t), 1)
        d = np.where(ok, d, 9.0)
        d[blade] = np.minimum(d[blade], plate(pulled(S, a), q[blade], -S.half, S.half, .6))
        return d

    def residual(s, x, detail=False):
        S, o = s.S, s.split(x)
        rest = {k: v for k, v in o.items() if k not in ("off", "s11", "s12")}
        out, info = [], []
        for h, t, a, slack in zip(s.H, (rest, {**rest, "11": o["s11"], "12": o["s12"]}), (0.0, S.pulled), (.8, 0.0)):
            n = h.pose(o["off"], t)
            q = h.samples(n)
            d = s.dist(q, a, h.index)
            out.append(np.maximum(0, .15 - d) * h.w * .35 * h.dense)
            wrong = unnatural(n, h.rest)
            out.append(wrong * np.where(np.array(NA.J) == "0", .5, .25))                             # the thumb's root shows most
            low = 0.0
            if S.guard:
                e = plate(S.guard[0], q[h.others], -S.guard[1], S.guard[1], .3)
                low = max(0.0, float(-e.min()))
                out.append(np.maximum(0, .3 - e) * .5)
            for k, w in (("finger01", 1.2), ("finger22", .5), ("finger32", .5), ("finger42", .5)):
                out.append(np.array([(np.sort(d[h.m[k]])[:6].mean() - .1) * w]))
            for k in ("finger22", "finger32", "finger42"):                                       # round the grip, not in front of it
                out.append(np.array([max(0.0, q[h.m[k]].mean(0)[0] + S.wrap + 1.0) * .8]))
            if S.heel is not None:
                out.append(np.maximum(0, S.heel - q[h.little][:, 1]) * .5)
            out.append(np.array([max(0.0, q[h.m["finger01"]].mean(0)[0] + S.wrap + 3.5) * .8]))              # and the thumb on its side, not behind it
            th = q[h.m["finger01"]].mean(0)
            out.append((th - s.thumb) * np.array((.10, .14, .22)) * S.thumb_pull)
            t1 = n["bip01 r finger01"][0, :3]                                                    # the thumb points forward along the side, as in the game: at most 30 degrees down
            t1 = t1 / np.linalg.norm(t1)
            out.append(np.array([max(0.0, -S.thumb_down[1] - t1[1]), max(0.0, t1[1] + S.thumb_down[0]), max(0.0, .80 - t1[2])]) * S.thumb_ahead)
            p = q[h.m["finger12"]]
            mid, T = p.mean(0), pulled(S, a)
            if S.guard:                                                                          # inside the guard, not through its bottom
                out.append(np.array([max(0.0, S.guard[0][:, 1].min() + 8.0 - mid[1]) * 1.5]))
            near = T[np.abs(T[:, 1] - np.clip(mid[1], T[:, 1].min() + 3, S.pin[1] - 8)) < 3.0]
            zf = near[:, 0].max() if len(near) else T[:, 0].max()
            ax = mid - n["bip01 r finger12"][3, :3] * 1e3
            ax = ax / np.linalg.norm(ax)
            out.append(np.array([(mid[0] - (2.5 if slack else .5)) * .4, (mid[1] - S.touch_y) * .25, (np.sort(np.abs(plate(T, p, -S.half, S.half, .6)))[:5].mean() - slack) * 1.5,
                                 min(0.0, mid[2] - zf - 4.5) * 2.5, max(0.0, ax[2] + .15) * 6.0]))
            info.append("%s thumb points %s, joints beyond nature %.0f deg, in the gun %.1f mm (%s), fingers in the guard %.1f, index %s before the blade by %.1f" % ("pulled" if a else "rest", t1.round(2).tolist(), wrong.max(), max(0, -d.min()), str(h.of[d.argmin()])[8:], low, mid.round(0).astype(int).tolist(), mid[2] - zf))
        out.append(x / s.sig[s.free] * .55)
        out.append(np.concatenate([o["s12"] - o["12"], o["s11"] - o["11"]]) * 1.5)
        return (np.concatenate(out), info) if detail else np.concatenate(out)

    def run(s, n=18):
        x, lam = s.x0.copy(), 1.0
        r = s.residual(x)
        st = np.where((s.free < 3), .02, .002)
        for _ in range(n):
            J = np.stack([(s.residual(x + st * (np.arange(len(x)) == i)) - r) / st[i] for i in range(len(x))], -1)
            A, g, ok = J.T @ J, J.T @ r, False
            for _ in range(6):
                dx = -np.linalg.solve(A + lam * np.diag(np.diag(A) + 1e-3), g)
                q = s.residual(x + dx)
                if q @ q < r @ r:
                    ok = (r @ r - q @ q) > 5e-4 * (r @ r)
                    x, r, lam = x + dx, q, lam * .4
                    break
                lam *= 3
            if not ok:
                break
        return float(r @ r), {k: np.round(v, 5).tolist() for k, v in s.split(x).items()}, s.residual(x, True)[1]


def _field(q):
    load, part, late = q
    S = load()
    return np.minimum(S.solids(part), S.late(part)) if late else S.solids(part)


def _one(q):
    load, path, start, keep, bend = q
    return Fit(load(), np.load(path), start, keep, bend).run()


def fit(load, out, show=3):
    """load: a function at the top level of a module that returns the Spec (it is called again in every process)."""
    os.environ.setdefault("OMP_NUM_THREADS", "1")
    os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
    S = load()
    ax = [np.arange(S.lo[i], S.hi[i] + .1) for i in range(3)]
    g = np.stack(np.meshgrid(*ax, indexing="ij"), -1).reshape(-1, 3)
    path = Path(tempfile.gettempdir()) / ("hand_field_%d.npy" % os.getpid())
    with ProcessPoolExecutor(6) as ex:
        grid = lambda late: np.save(path, np.concatenate(list(ex.map(_field, [(load, c, late) for c in np.array_split(g, 72)]))).reshape([len(a) for a in ax]))
        grid(False)
        R = sorted(ex.map(_one, [(load, path, p, None, None) for p in tuple(S.starts) + ((8, -12, -5), (6, -8, -9), (10, -14, 2), (9, -8, 4))]), key=lambda r: r[0])
        for r in R[:show]:
            print("hand  left %.0f  moved %s  %s" % (r[0], np.round(r[1]["off"], 1).tolist(), "; ".join(r[2])))
        if S.late:
            grid(True)
        B = [None, (0, -.5, -.5), (0, .5, .5), (-.3, 0, 0), (.3, 0, 0), (.3, -.5, -.5)]
        R = sorted(ex.map(_one, [(load, path, (0, 0, 0), R[0][1], b) for b in B]), key=lambda r: r[0])
        for r in R[:2]:
            print("index left %.0f  %s" % (r[0], "; ".join(r[2])))
    path.unlink()
    Path(out).write_text(json.dumps(R[0][1], indent=1))
    return R[0][1]
