"""left_hand.py : lays the game's left hand on what it holds (fore-end, magazine), frame by frame, for own_clips.make(left=, left_bend=). From mp40_clips.py (12-27), made general for the Thompsons and Stens.
A gun's module has a function load() -> Held. All in millimetres and the gun's axes (x right, y up, z forward).

    H = Held(base, src, F, rest, grips={"fore": Grip(...), "mag": Grip(...)}, holds={"Idle1": {"fore": [0]}, "Rel": {"mag": [...], "fore": [...]}})
    fit(load, "left.json")            every frame in `holds`: moves the hand and bends its fingers until the skin lies on the thing; then three times again, each frame drawn to those beside it
    With Held.pin the first fit of each grip is enough: the hand then stays exactly there, turned with the wrist, whatever the clip's own hand does meanwhile.
    M = Moves(load(), "left.json", weights)     M.left and M.bend for own_clips.make
The hand can turn at the wrist (Grip.turn = how freely, radians): the last three numbers of a fit, own_clips key "h".
weights(event, frame) -> {"fore": 0 to 1, "mag": 0 to 1}: which hold counts when; what is left to 1 is the game's own hand."""
import functools
import json
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

import hand_fit as HF
import hands as HD
import own_clips as OC
import weapon_kit as wk

J = ("1", "11", "12", "2", "21", "22", "3", "31", "32", "4", "41", "42")
SIG = np.r_[4, 4, 6, np.full(12, .30), np.full(3, .10), .25, np.full(3, 1e-4)]
ALLJ = ("0", "01", "1", "11", "12", "2", "21", "22", "3", "31", "32", "4", "41", "42")
UP = lambda j: "hand" if len(j) == 1 else "finger" + (j[0] if j[1] in "10" else j[0] + "1")
NA_ = Path(__file__).resolve().parent / "natural_left_all.npz"
NL = Path(__file__).resolve().parent / "natural_left.npz"


@dataclass
class Grip:
    solid: object                        # points -> distance to what is held, in the seated place
    fixed: object = None                 # the rest of the gun, which stays when the thing moves
    foot: tuple = (0.0, 0.0, 0.0)        # how far ours lies from the game's
    thumb: int = None                    # number in natural_left.npz (search_thumb), None: the clip's own
    hand: int = None                     # number in natural_left_all.npz (search_hand): all fingers from there
    thumb_of: int = None                 # with `hand`: the thumb from this other number of natural_left_all.npz
    moves: bool = False                  # the thing moves with the clip's `magazine`
    place: object = None                 # or (event, frame) -> 4x4: how far it has moved from its seated place, in our axes (barrels that break open)
    tips: tuple = ("12", "22", "32", "42", "01")
    turn: float = None                   # how freely the wrist turns in the fit (radians)
    start: tuple = (0.0, 0.0, 0.0)       # its turn to begin with, the hand's own axes
    sig: tuple = None                    # how far the hand may move (x, y, z), instead of 4, 4, 6


@dataclass
class Held:
    base: str
    src: str
    F: np.ndarray                        # 4x4 from the clip's gun axes to ours (metres)
    rest: np.ndarray                     # the magazine's seated place in our axes (4x4)
    grips: dict = field(default_factory=dict)
    holds: dict = field(default_factory=dict)
    pin: bool = False


def rot(R):
    """Turn (rows) as axis times angle, as own_clips.turn takes it."""
    a = np.arccos(np.clip((np.trace(R) - 1) / 2, -1, 1))
    w = np.array([R[1, 2] - R[2, 1], R[2, 0] - R[0, 2], R[0, 1] - R[1, 0]])
    v = a * w / (np.linalg.norm(w) + 1e-12)
    return v if np.abs(OC.turn(v) - R).max() <= np.abs(OC.turn(-v) - R).max() else -v


def thumb_turns(N, k, t=1.0):
    """What turns the clip's left thumb (pose N) into pose k of the game's own thumbs, t of the way."""
    Z = np.load(NL)
    N, o = {n.lower(): v for n, v in N.items()}, {}
    for j, up, key in (("0", "hand", "R0"), ("01", "finger0", "R01")):
        o[j] = rot(Z[key][k] @ (N["bip01 l finger" + j] @ np.linalg.inv(N["bip01 l " + up]))[:3, :3].T) * t
    return o


def hand_turns(N, k):
    """What turns all the clip's left fingers into pose k of the game's own left hands."""
    R, N = np.load(NA_)["R"][k], {n.lower(): v for n, v in N.items()}
    up = lambda j: "hand" if len(j) == 1 else "finger" + (j[0] if j[1] == "1" or j[0] == "0" else j[0] + "1")
    return {j: rot(R[i] @ (N["bip01 l finger" + j] @ np.linalg.inv(N["bip01 l " + up(j)]))[:3, :3].T) for i, j in enumerate(ALLJ)}


def chosen(N, g):
    """The turns into the grip's chosen fingers or thumb."""
    if g.hand is None:
        return thumb_turns(N, g.thumb) if g.thumb is not None else {}
    o = hand_turns(N, g.hand)
    if g.thumb_of is not None:
        t = hand_turns(N, g.thumb_of)
        o["0"], o["01"] = t["0"], t["01"]
    return o


def pose(N, off, bend):
    N = {k.lower(): v for k, v in N.items()}
    D = np.eye(4)
    D[3, :3] = off
    for n in N:
        if " l " in n:
            N[n] = N[n] @ D
    if np.any(bend.get("h", 0)):
        R, old = np.eye(4), N["bip01 l hand"]
        R[:3, :3] = OC.turn(bend["h"])
        T = np.linalg.inv(old) @ R @ old
        for n in N:
            if n == "bip01 l hand" or " l finger" in n:
                N[n] = N[n] @ T
    for k in J + ("0", "01"):
        if k in bend and np.any(bend[k]):
            b, R = "bip01 l finger" + k, np.eye(4)
            R[:3, :3] = OC.turn(bend[k])
            nw = R @ N[b]
            T = np.linalg.inv(N[b]) @ nw
            N[b] = nw
            for c in HF.KIDS.get(k, ()):
                N["bip01 l finger" + c] = N["bip01 l finger" + c] @ T
    return N


@functools.lru_cache(None)
def skin_of():
    v, f, _, par, inv, vj, names, _ = HD.load(HF.HANDS)
    low = [n.lower() for n in names]
    w = np.array(["" if j == 0 else low[j - 1] for j in vj[:, 0]])
    own = np.nonzero((np.char.find(w, " l finger") >= 0) | (np.char.find(w, "l hand") >= 0))[0]
    return low, w[own], np.c_[v[own, :3], np.ones(len(own))], vj[own, 0], vj[own, 1] / 256.0, np.r_[0, par], inv


def skin(N):
    low, _, P0, j, wt, par, inv = skin_of()
    A = np.array([np.eye(4)] + [inv[i] @ N[n] for i, n in enumerate(low)])
    return np.einsum("ni,nij->nj", P0, A[j] * (1 - wt)[:, None, None] + A[par[j]] * wt[:, None, None])[:, :3] * 1e3


def split(x, foot):
    return (np.array(x[:3]) + foot) * 1e-3, {**{k: (0, x[3 + i], 0) for i, k in enumerate(J)}, "0": tuple(x[15:18]), "01": (0, x[18], 0), "h": tuple(x[19:22]) if len(x) > 19 else (0, 0, 0)}


def setting(S, g, ev, k):
    """The clip's pose in the seated thing's axes, and the way back to the gun's."""
    N, _ = wk.pose_clip(S.base + ev, k, models_dir=S.src)
    I = np.linalg.inv(N["fpv_weapon"]) @ S.F
    T = np.linalg.inv(g.place(ev, k)) if g.place else np.linalg.inv(N["magazine"] @ I) @ S.rest if g.moves else np.eye(4)
    Q = {n.lower(): N[n] @ I @ T for n in N}
    return N, Q, np.linalg.inv(T)


def one(q):
    load, ev, name, k, near = q
    S = load()
    g = S.grips[name]
    N, Q, B = setting(S, g, ev, k)
    T0 = chosen(N, g)
    if T0:
        Q = pose(Q, (0, 0, 0), T0)
    w = skin_of()[1]
    tips = [np.nonzero(w == "bip01 l finger" + n)[0] for n in g.tips]
    fing = np.char.find(w, "finger") >= 0
    sig = SIG.copy()
    if g.sig:
        sig[:3] = g.sig
    x0 = np.r_[np.zeros(19), g.start]                                                               # everything is counted from the turn given to begin with
    if g.turn:
        sig[19:] = g.turn

    def dist(x):
        s = skin(pose(Q, *split(x, g.foot)))
        d = g.solid(s)
        return np.minimum(d, g.fixed((np.c_[s * 1e-3, np.ones(len(s))] @ B)[:, :3] * 1e3)) if g.fixed else d

    def res(x):
        d = dist(x)
        r = [np.maximum(0, .2 - d) * np.where(fing, .30, .12)] + [[(np.sort(d[t])[:12].mean() - .1) * .6] for t in tips]
        r += [(x - x0) / sig * (.6 if near is None else .15)] + ([] if near is None else [(x - near) / sig * 2.2])
        return np.concatenate([np.ravel(v) for v in r])

    n = len(sig)
    x, lam = x0.copy() if near is None else np.array(near, float), 1.0
    r = res(x)
    st = np.r_[np.full(3, .05), np.full(n - 3, .004)]
    for _ in range(25 if near is None else 10):
        A = np.stack([(res(x + st * (np.arange(n) == i)) - r) / st[i] for i in range(n)], -1)
        H, v, ok = A.T @ A, A.T @ r, False
        for _ in range(6):
            dx = -np.linalg.solve(H + lam * np.diag(np.diag(H) + 1e-3), v)
            u = res(x + dx)
            if u @ u < r @ r:
                ok = r @ r - u @ u > 1e-4 * (r @ r)
                x, r, lam = x + dx, u, lam * .4
                break
            lam *= 3
        if not ok:
            break
    e = dist(x)
    return (ev, name, k), x, float(max(0, -dist(x0)[fing].min())), float(max(0, -e[fing].min())), [round(float(np.sort(e[t])[:12].mean()), 1) for t in tips]


def fit(load, out, every=1):
    S = load()
    todo = [(ev, g, k) for ev, h in S.holds.items() for g, ks in h.items() for k in ks]
    with ProcessPoolExecutor(6) as ex:
        R = list(ex.map(one, [(load, *t, None) for t in todo], chunksize=2))
        for _ in range(3 if len(todo) > 3 else 0):
            X = {q[0]: q[1] for q in R}
            mid = lambda t: np.median([X[t[0], t[1], k] for k in range(t[2] - 2, t[2] + 3) if (t[0], t[1], k) in X], 0)
            R = list(ex.map(one, [(load, *t, mid(t)) for t in X], chunksize=2))
    o = {}
    for i, ((ev, g, k), x, a, b, t) in enumerate(R):
        o.setdefault(ev, {}).setdefault(g, {})[k] = x.round(5).tolist()
        if i % every == 0:
            print("%-6s %-4s %2d  fingers in it %4.1f -> %.1f  moved %s  most bent %.0f  tips %s" % (ev, g, k, a, b, x[:3].round(1).tolist(), np.degrees(np.abs(x[3:]).max()), t), flush=True)
    Path(out).write_text(json.dumps(o, indent=1))


def search_thumb(load, ev, name, k, x=None, show=12, inner=None):
    """Tries every pose of the game's left thumb on this hold: prints the best (deepest cut, distance of the tip, place and direction of the tip). x: the fit so far. inner(tip place) -> extra cost, to say where the tip should lie."""
    S = load()
    g = S.grips[name]
    Z = np.load(NL)
    _, Q, B = setting(S, g, ev, k)
    w = skin_of()[1]
    th, tip = np.char.find(w, "finger0") >= 0, w == "bip01 l finger01"
    x = np.zeros(len(SIG)) if x is None else np.array(x, float)
    o, b = split(x, g.foot)
    b = {a: v for a, v in b.items() if a not in ("0", "01")}
    Q = pose(Q, o, b)
    R = []
    for i in range(len(Z["R0"])):
        n = dict(Q)
        for j, up, key in (("0", "hand", "R0"), ("01", "finger0", "R01")):
            l = n["bip01 l finger" + j] @ np.linalg.inv(Q["bip01 l " + up])
            l = l.copy()
            l[:3, :3] = Z[key][i]
            n["bip01 l finger" + j] = l @ n["bip01 l " + up]
        s = skin(n)
        d = np.minimum(g.solid(s), g.fixed((np.c_[s * 1e-3, np.ones(len(s))] @ B)[:, :3] * 1e3)) if g.fixed else g.solid(s)
        m = s[tip].mean(0)
        deep, touch = max(0, -d[th].min()), np.sort(d[tip])[:15].mean()
        R.append((deep * 1.5 + abs(touch) + (inner(m) if inner else 0), i, str(Z["name"][i]), round(float(deep), 1), round(float(touch), 1), m.round(0).tolist(), n["bip01 l finger01"][0, :3].round(2).tolist()))
    R.sort(key=lambda r: r[0])
    for r in R[:show]:
        print("%.1f" % r[0], *r[1:])
    return R


def _try(q):
    load, ev, name, k, i, shifts = q
    S = load()
    g = S.grips[name]
    N, Q, B = setting(S, g, ev, k)
    w = skin_of()[1]
    Q = pose(Q, (0, 0, 0), hand_turns(N, i))
    s0 = skin(Q)
    fing = np.char.find(w, "finger") >= 0
    tips = [w == "bip01 l finger" + n for n in ("12", "22", "32", "42", "01")]
    best = None
    for h in shifts:
        s = s0 + np.array(h) + g.foot
        d = g.solid(s)
        if g.fixed:
            d = np.minimum(d, g.fixed((np.c_[s * 1e-3, np.ones(len(s))] @ B)[:, :3] * 1e3))
        t = [float(np.sort(d[m])[:12].mean()) for m in tips]
        c = 1.5 * max(0, -d[fing].min()) + .6 * max(0, -d[~fing].min()) + .5 * sum(abs(v) for v in t) + .5 * max(0, d[~fing].min()) + .05 * float(np.abs(h).sum())
        if best is None or c < best[0]:
            best = (c, i, h, round(float(max(0, -d[fing].min())), 1), round(float(d[~fing].min()), 1), [round(v, 1) for v in t])
    return best


def search_hand(load, ev, name, k, shifts, show=12):
    """Tries every pose of the game's whole left hand on this hold, at each of the shifts (mm): prints cost, number, name, shift, deepest cut, distance of the palm, of the five fingertips."""
    Z = np.load(NA_)
    with ProcessPoolExecutor(6) as ex:
        R = sorted(ex.map(_try, [(load, ev, name, k, i, shifts) for i in range(len(Z["R"]))], chunksize=4), key=lambda r: r[0])
    for r in R[:show]:
        print("%.1f" % r[0], r[1], str(Z["name"][r[1]]), *r[2:])
    return R


def few():
    """At most 26 skin points for every bone: enough to search with."""
    w, r = skin_of()[1], np.random.RandomState(1)
    o = np.zeros(len(w), bool)
    for n in sorted(set(w)):
        k = np.nonzero(w == n)[0]
        o[r.permutation(k)[:26]] = True
    return o


def _hold(q):
    load, ev, name, k, i, shifts, turns, want, thumb = q
    S = load()
    g = S.grips[name]
    N, Q, B = setting(S, g, ev, k)
    keep = few() & (True if thumb else np.char.find(skin_of()[1], "finger0") < 0)
    w = skin_of()[1][keep]
    s0 = skin(pose(Q, (0, 0, 0), hand_turns(N, i)))[keep]
    c0 = Q["bip01 l hand"][3, :3] * 1e3
    fing = np.char.find(w, "finger") >= 0
    tips = [w == "bip01 l finger" + n for n in ("12", "22", "32", "42") + (("01",) if thumb else ())]
    best = []
    for t in turns:
        s1, b = (s0 - c0) @ OC.turn(np.radians(t)) + c0, None
        for h in shifts:
            s = s1 + h
            d = g.solid(s)
            e = g.fixed((np.c_[s * 1e-3, np.ones(len(s))] @ B)[:, :3] * 1e3).min() if g.fixed else 9.0
            a = [abs(float(np.sort(d[m])[:4].mean())) for m in tips]
            c = 1.5 * max(0, -d.min()) + max(0, -e) + .5 * sum(a) + .4 * max(0, d[~fing].min()) + .03 * float(np.abs(t).sum()) + .02 * float(np.abs(h).sum())
            m = np.array([s[v].mean(0) for v in tips])
            c += want(m, s, w) if want else 0
            if b is None or c < b[0]:
                b = (round(float(c), 1), i, tuple(t), tuple(float(v) for v in h), round(float(max(0, -d.min())), 1), round(float(max(0, -e)), 1), round(float(d[~fing].min()), 1), [round(v, 1) for v in a], m.round(0).tolist())
        best.append(b)
    return sorted(best, key=lambda r: r[0])[:2]


def search_hold(load, ev, name, k, shifts, turns, want=None, thumb=False, show=12, hands=None):
    """Like search_hand, but the wrist turns too (degrees about the gun's x, y, z) and `want(tips, skin, bones)` says what the hold should look like as extra cost. Cheap solids only (formulas, no from_mesh). thumb: count the thumb as well;
    otherwise choose it afterwards (Grip.thumb_of, search_thumb_of). The Grip then gets hand=, foot = the shift, start = turn_of(...)."""
    Z = np.load(NA_)
    with ProcessPoolExecutor(6) as ex:
        R = sorted(sum(ex.map(_hold, [(load, ev, name, k, i, shifts, turns, want, thumb) for i in (hands or range(len(Z["R"])))], chunksize=4), []), key=lambda r: r[0])
    for r in R[:show]:
        print(*r, str(Z["name"][r[1]]))
    return R


def turn_of(S, name, ev, k, t):
    """Grip.start for a turn t (degrees about the gun's x, y, z)."""
    H = setting(S, S.grips[name], ev, k)[1]["bip01 l hand"][:3, :3]
    return tuple(rot(H @ OC.turn(np.radians(t)) @ H.T))


def search_thumb_of(load, ev, name, k, want, show=12):
    """Every thumb of the game's left hands on a hold whose fingers are settled: want(tip place, tip direction) = extra cost."""
    S = load()
    g = S.grips[name]
    N, Q0, B = setting(S, g, ev, k)
    Z, w = np.load(NA_), skin_of()[1]
    th, tip, R = np.char.find(w, "finger0") >= 0, w == "bip01 l finger01", []
    for i in range(len(Z["R"])):
        T = hand_turns(N, g.hand)
        t = hand_turns(N, i)
        T["0"], T["01"] = t["0"], t["01"]
        s = skin(pose(pose(Q0, (0, 0, 0), T), np.array(g.foot) * 1e-3, {"h": g.start}))
        d = g.solid(s)
        if g.fixed:
            d = np.minimum(d, g.fixed((np.c_[s * 1e-3, np.ones(len(s))] @ B)[:, :3] * 1e3))
        m, deep, touch = s[tip].mean(0), max(0, -d[th].min()), np.sort(d[tip])[:12].mean()
        R.append((round(float(1.3 * deep + abs(touch) + want(m, m - s[w == "bip01 l finger0"].mean(0))), 1), i, str(Z["name"][i]), round(float(deep), 1), round(float(touch), 1), m.round(0).tolist()))
    R.sort()
    for r in R[:show]:
        print(*r)
    return R


class Moves:
    def __init__(s, S, path, weights):
        s.S, s.w = S, weights
        s.I, s.T, s.P, s.C = np.linalg.inv(S.F)[:3, :3], {}, {}, {}
        s.L = {ev: {g: {int(k): np.array(v) for k, v in f.items()} for g, f in h.items()} for ev, h in json.loads(Path(path).read_text()).items()}
        s.x = functools.lru_cache(None)(s._x)
        s.N = functools.lru_cache(None)(lambda ev, f: wk.pose_clip(S.base + ev, f, models_dir=S.src)[0])

    def _x(s, ev, g, f):
        """The fit of that hold at this frame; events without one have the resting hand's."""
        q = s.L.get(ev, {}).get(g) or next(h[g] for h in s.L.values() if g in h)
        k = sorted(q)
        at = lambda u: np.array([np.interp(u, k, [q[i][n] for i in k]) for n in range(len(q[k[0]]))])
        return at(f) if len(k) == 1 or f <= k[0] or f >= k[-1] else .15 * at(f - 1) + .7 * at(f) + .15 * at(f + 1)

    def target(s, g):
        """Where a grip holds the hand (seated axes) and how its fingers lie, from its first fit."""
        if g not in s.T:
            ev, q = next((e, h[g]) for e, h in s.L.items() if g in h)
            k, G = min(q), s.S.grips[g]
            N, Q, _ = setting(s.S, G, ev, k)
            Q = pose(pose(Q, (0, 0, 0), chosen(N, G)), *split(q[k], G.foot))
            s.T[g] = Q["bip01 l hand"], {j: (Q["bip01 l finger" + j] @ np.linalg.inv(Q["bip01 l " + UP(j)]))[:3, :3] for j in ALLJ}
        return s.T[g]

    def pinned(s, ev, g, f):
        """(metres in the gun's axes, turns) that bring the clip's hand to that place."""
        if (ev, g, f) not in s.P:
            H, R = s.target(g)
            _, Q, B = setting(s.S, s.S.grips[g], ev, f)
            h = Q["bip01 l hand"]
            b = {j: rot(R[j] @ (Q["bip01 l finger" + j] @ np.linalg.inv(Q["bip01 l " + UP(j)]))[:3, :3].T) for j in ALLJ}
            b["h"] = rot(H[:3, :3] @ h[:3, :3].T)
            s.P[ev, g, f] = (H[3, :3] - h[3, :3]) @ B[:3, :3], b
        return s.P[ev, g, f]

    def left(s, ev, f, turned):
        o = np.zeros(3)
        if s.S.pin:
            return (sum((t * s.pinned(ev, g, f)[0] for g, t in s.w(ev, f).items() if t), o) + (s.C[ev][f] * 1e-3 if ev in s.C else 0)) @ s.I
        for g, t in s.w(ev, f).items():
            if t:
                v = split(s.x(ev, g, f), s.S.grips[g].foot)[0] @ s.I
                o = o + t * (v @ turned if s.S.grips[g].moves else v)
        return o

    def clear(s, events, grid=((-60, 60), (-60, 60), (-60, 60)), step=12, free=.6, cache=None, after=()):
        """Leads the hand round the gun in the frames of these events where it goes through something on its way from one hold to the next: the shortest detour for each frame, close to its neighbours', then smoothed.
        Solids: `fixed` and `solid` of all grips. Say it once before own_clips.make. Prints the depth before and after."""
        # cache: a file that keeps the detours; made anew when one of the files `after` is younger
        if cache and Path(cache).exists() and all(Path(a).stat().st_mtime < Path(cache).stat().st_mtime for a in after):
            s.C = {ev: np.array(v) for ev, v in json.loads(Path(cache).read_text()).items()}
            return
        G = np.stack(np.meshgrid(*[np.arange(a, b + 1, step) for a, b in grid], indexing="ij"), -1).reshape(-1, 3).astype(float)
        G = G[np.argsort((G ** 2).sum(1))]
        keep = few()
        for ev in events:
            _, mx = wk.pose_clip(s.S.base + ev, 0, models_dir=s.S.src)
            K = []
            for f in range(mx + 1):
                N, _ = wk.pose_clip(s.S.base + ev, f, models_dir=s.S.src)
                I = np.linalg.inv(N["fpv_weapon"]) @ s.S.F
                n = {k.lower(): v @ I for k, v in N.items()}
                back = np.linalg.inv(n["magazine"]) @ s.S.rest if "magazine" in n else np.eye(4)            # the MAS-36 has none
                o = s.left(ev, f, None) @ s.S.F[:3, :3]
                K.append((skin(pose(n, o, s.bend(ev, f)))[keep], back, {i: np.linalg.inv(g.place(ev, f)) for i, g in s.S.grips.items() if g.place}))

            def depth(f, o):
                q, back, by = K[f]
                q = q + o
                at = lambda m: (np.c_[q * 1e-3, np.ones(len(q))] @ m)[:, :3] * 1e3
                d = min(float(g.solid(at(back) if g.moves else at(by[i]) if g.place else q).min()) for i, g in s.S.grips.items())
                return -min(d, *(float(g.fixed(q).min()) for g in s.S.grips.values() if g.fixed))

            was = [depth(f, 0) for f in range(mx + 1)]
            hold = np.array([max(s.w(ev, f).values(), default=0) > .999 and was[f] <= free for f in range(mx + 1)])
            w, E = np.exp(-.5 * (np.arange(-3, 4) / 1.2) ** 2), np.zeros((mx + 1, 3))
            for turn_ in range(9):                                                                 # what still cuts gets a longer detour; then smoothed again
                D = np.zeros((mx + 1, 3))
                now = [depth(f, E[f]) if was[f] > free or E[f].any() else 0.0 for f in range(mx + 1)]
                if max(now) <= free:
                    break
                last = np.zeros(3)
                for f in np.argsort(now)[::-1]:
                    if now[f] <= free:
                        break
                    near = [D[k] for k in (f - 1, f + 1) if 0 <= k <= mx and D[k].any()]
                    last = np.mean(near, 0) if near else np.zeros(3)
                    best = None
                    for o in G:
                        c = .35 * np.linalg.norm(o + .5 * E[f]) + (.5 * np.linalg.norm(o - last) if near else 0)
                        if best is not None and c >= best[0]:
                            continue
                        c += 8 * max(0.0, depth(f, E[f] + o) + 1.0)
                        if best is None or c < best[0]:
                            best = (c, o)
                    D[f] = best[1]
                P_ = np.pad(D, ((4, 4), (0, 0)))                                                    # kept up a frame longer on both sides, so that smoothing leaves the peak
                n_ = np.linalg.norm(P_, axis=1)
                Q_ = np.array([P_[k - 1 + int(np.argmax(n_[k - 1:k + 2]))] for k in range(1, len(P_) - 1)])
                E = E + np.stack([np.convolve(Q_[:, i], w / w.sum(), "valid") for i in range(3)], -1)
                E[hold] = 0
            s.C[ev] = E
            print("%-9s deepest %.1f mm (frame %d) -> %.1f, detour up to %.0f mm" % (ev, max(was), int(np.argmax(was)), max(depth(f, E[f]) for f in range(mx + 1)), np.linalg.norm(E, axis=1).max()), flush=True)

        if cache:
            Path(cache).write_text(json.dumps({ev: v.round(2).tolist() for ev, v in s.C.items()}))

    def bend(s, ev, f):
        o = {}
        if s.S.pin:
            for g, t in s.w(ev, f).items():
                for k, v in s.pinned(ev, g, f)[1].items() if t else ():
                    o[k] = o.get(k, 0) + v * t
            return o
        for g, t in s.w(ev, f).items():
            if t:
                b, G = split(s.x(ev, g, f), (0, 0, 0))[1], s.S.grips[g]
                T = chosen(s.N(ev, f), G)
                for k, v in b.items():
                    v = np.array(v, float)
                    if k in T:                                                                  # first into the chosen thumb, then the small turn of the fit
                        v = rot(OC.turn(v) @ OC.turn(T[k]))
                    o[k] = o.get(k, 0) + v * t
        return o
