"""mp40_clips.py : hands and clips of mp40.py.   fit = the right hand on the grip (fingers.json, about 40 s), left = the left hand on the magazine (left.json); make(OUT) writes our copy of the game's #FPVTMP40 clips.
Changed against the game's: both hands lie on our gun; the magazine is 17 mm further back and the left hand with it; when it cocks the gun (Reload, Arm) it follows our handle, 18 mm further forward; the trigger turns when a shot goes off."""
import functools
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.dont_write_bytecode = True
sys.path[:0] = [str(HERE), str(ROOT)]
import config

config.setup_sys_path()
import hand_fit as HF
import hands as HD
import mp40 as M
import numpy as np
import outline as O
import own_clips as OC
import shapes as SH
import weapon_kit as wk

BASE, PULL = "#FPVTMP40", 13.0
PIN = (57.6, 45.2)                                                      # the game's trigger pin (z, y)
LO, HI = (-26.0, -84.0, -84.0), (26.0, 62.0, 84.0)
F = np.diag([-1.0, 1.0, -1.0, 1.0])
F[3, 0] = M.XC
FOOT = np.array([0.0, 0.0, 301.6 - 318.8])                              # our magazine against the game's, mm in our axes
KNOB = np.array([-4.0, -6.0, 18.0])                                     # our cocking handle against the game's
KEYS = {"Reload": [(0, 0), (41, 0), (47, 1), (55, 1), (62, 0), (66, 0)], "Arm": [(0, 0), (39, 0), (44, 1), (50, 1), (56, 0), (60, 0)]}       # when the left hand is at the handle
REST = wk.rel_pose(BASE + "Idle1", 0, models_dir=config.UNPACKED_MODELS_DIR)[0]["magazine"] @ F                       # the magazine in our axes, seated
ROUND = {"Reload": [(0, (0, 0, 0)), (38, (0, 0, 0)), (40, (0, -8, 0)), (41, (-18, -24, -4)), (42, (-36, -34, -6)), (43, (-40, -28, -6)), (45, (-30, -14, -4)), (49, (0, 0, 0)), (66, (0, 0, 0))]}     # the left hand goes round the wide housing on its way to the handle
THUMB = 48                                                                              # the left thumb closes round the back of the magazine: a pose of the game's own hands (tools/natural_left.npz)
WRAP = {"Reload": [(0, 1), (40, 1), (43, 0), (59, 0), (63, 1), (66, 1)], "Arm": [(0, 0), (52, 0), (58, 1), (60, 1)], "Disarm": [(0, 1), (1, 1), (7, 0), (20, 0)]}      # how far, by frame; all other clips: always
HELD = ("Shot", "AmShot", "Idle1", "Aim", "Daim", "Jammed")                                     # it stays on the magazine
SQUEEZE = {"Shot": [(0, 1), (3, 1), (7, 0)], "AmShot": [(0, 1), (3, 1), (7, 0)]}


@functools.lru_cache(None)                                               # the solid is built once in every process, not for every packet of points
def spec():
    solids = HF.from_mesh(HERE / "work" / "mp40.glb", ("trigger", "inner", "mag", "round", "bolt", "handle", "guide", "butt"), LO, HI)
    gu = np.array(SH.simp(M.soft(M.GUARD_I, .5, 2, 2), .3))[:, :2]
    out = [M.G(q) for q in ((1047, 268), (1066, 305), (1083, 335), (1098, 344), (1120, 348), (1180, 344), (1196, 344), (1196, 300))]           # guard: strip below and before the hole
    inn = [M.G(q) for q in ((1189, 301), (1186, 319), (1176, 332), (1162, 338.5), (1108, 338.5), (1091, 333), (1080, 319), (1076.5, 303), (1080, 286), (1090, 270))]
    return HF.Spec(BASE, solids, np.array(SH.simp(O.soft(M.TRIG, .5, 2, 2), .2)), PIN, PULL, half=2.9, flip=F, touch_y=M.Y(306), thumb_x=-(M.GW + 6.5), wrap=M.GW, guard=(np.array(out + inn), M.WF), lo=LO, hi=HI,
                   starts=((0, 0, 0), (0, -3, -3), (0, 3, -3), (-1, 0, 3), (1, -5, 0), (0, 4, 2)))


# ---- the left hand on the magazine: a small fit of its own (moved as a whole, fingers bent)
J = ("1", "11", "12", "2", "21", "22", "3", "31", "32", "4", "41", "42")


def wrap(ev, f):
    k = WRAP.get(ev)
    t = float(np.interp(f, *zip(*k))) if k else 1.0
    return t * t * (3 - 2 * t)


def thumb_turns(N, t):
    """What turns the clip's left thumb (pose N) into THUMB, t of the way: {"0": vector, "01": vector}, as left_bend wants them."""
    Z = np.load(ROOT / "natural_left.npz")
    N, o = {k.lower(): v for k, v in N.items()}, {}
    for j, up, key in (("0", "hand", "R0"), ("01", "finger0", "R01")):
        now = (N["bip01 l finger" + j] @ np.linalg.inv(N["bip01 l " + up]))[:3, :3]
        R = Z[key][THUMB] @ now.T
        a = np.arccos(np.clip((np.trace(R) - 1) / 2, -1, 1))
        w = np.array([R[1, 2] - R[2, 1], R[2, 0] - R[0, 2], R[0, 1] - R[1, 0]])
        v = a * w / (np.linalg.norm(w) + 1e-12)
        if np.abs(OC.turn(v) - R).max() > 1e-3:
            v = -v
        assert np.abs(OC.turn(v) - R).max() < 1e-3
        o[j] = v * t
    return o


def both(a, b):
    """One turn that does a, then b on top of it."""
    R = OC.turn(b) @ OC.turn(a)
    c = np.arccos(np.clip((np.trace(R) - 1) / 2, -1, 1))
    w = np.array([R[1, 2] - R[2, 1], R[2, 0] - R[0, 2], R[0, 1] - R[1, 0]])
    v = c * w / (np.linalg.norm(w) + 1e-12)
    return v if np.abs(OC.turn(v) - R).max() < np.abs(OC.turn(-v) - R).max() else -v


def left_pose(N, off, bend):
    N = {k.lower(): v for k, v in N.items()}
    D = np.eye(4); D[3, :3] = off
    for n in N:
        if " l " in n:
            N[n] = N[n] @ D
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


_rect = lambda a, b, c, d: np.array([(a, c), (b, c), (b, d), (a, d)], float)


def mag_solid(q):
    return HF.plate(_rect(M.Z(656.6), M.Z(579.6), -152, 80), q, -11.4, 11.4, 1.0)


def housing_solid(q):
    return np.minimum(HF.plate(_rect(M.Z(667), M.Z(557), M.Y(300.5), 60), q, -15.3, 15.3, .8), HF.plate(_rect(M.Z(722), M.Z(566), 52, 90), q, -14, 14, .8))


def left_solid(q):
    return np.minimum(mag_solid(q), housing_solid(q))


@functools.lru_cache(None)
def left_skin():
    v, f, _, par, inv, vj, names, _ = HD.load(HF.HANDS)
    low = [n.lower() for n in names]
    w = np.array(["" if j == 0 else low[j - 1] for j in vj[:, 0]])
    own = np.nonzero((np.char.find(w, " l finger") >= 0) | (np.char.find(w, "l hand") >= 0))[0]
    return low, w[own], np.c_[v[own, :3], np.ones(len(own))], vj[own, 0], vj[own, 1] / 256.0, np.r_[0, par], inv


def left_one(q):
    """One frame: moves the hand and bends its fingers until the skin lies on the magazine. All in the seated magazine's axes, so it holds while the magazine moves and turns; the housing stays with the gun."""
    ev, k, near = (*q, None)[:3]                                                               # near: where the frames beside it are, to stay close to
    low, w, P0, j, wt, par, inv = left_skin()
    N, _ = wk.pose_clip(BASE + ev, k, models_dir=config.UNPACKED_MODELS_DIR)
    I = np.linalg.inv(N["fpv_weapon"]) @ F
    T = np.linalg.inv(N["magazine"] @ I) @ REST                                                  # gun -> seated magazine
    Q = left_pose({n: N[n] @ I @ T for n in N}, (0, 0, 0), thumb_turns(N, 1.0))
    B = np.linalg.inv(T)
    tips = [np.nonzero(w == "bip01 l finger" + n)[0] for n in ("12", "22", "32", "42", "01")]
    fing = np.char.find(w, "finger") >= 0

    def skin(x):
        o, b = left_split(x)
        n_ = left_pose(Q, o, b)
        A = np.array([np.eye(4)] + [inv[i] @ n_[n] for i, n in enumerate(low)])
        return np.einsum("ni,nij->nj", P0, A[j] * (1 - wt)[:, None, None] + A[par[j]] * wt[:, None, None])[:, :3] * 1e3

    def dist(x):
        s = skin(x)
        return np.minimum(mag_solid(s), housing_solid((np.c_[s * 1e-3, np.ones(len(s))] @ B)[:, :3] * 1e3))

    def res(x):
        d = dist(x)
        r = [np.maximum(0, .2 - d) * np.where(fing, .30, .12)] + [[(np.sort(d[t])[:12].mean() - .1) * .6] for t in tips]
        return np.concatenate([np.ravel(v) for v in r + [x / SIG * (.6 if near is None else .15)] + ([] if near is None else [(x - near) / SIG * 2.2])])

    x, lam = np.zeros(19) if near is None else np.array(near, float), 1.0
    r = res(x)
    st = np.r_[np.full(3, .05), np.full(16, .004)]
    for _ in range(25 if near is None else 10):
        A = np.stack([(res(x + st * (np.arange(19) == i)) - r) / st[i] for i in range(19)], -1)
        H, g, ok = A.T @ A, A.T @ r, False
        for _ in range(6):
            dx = -np.linalg.solve(H + lam * np.diag(np.diag(H) + 1e-3), g)
            v = res(x + dx)
            if v @ v < r @ r:
                ok = r @ r - v @ v > 1e-4 * (r @ r)
                x, r, lam = x + dx, v, lam * .4
                break
            lam *= 3
        if not ok:
            break
    return ev, k, x, float(max(0, -dist(np.zeros(19))[fing].min())), float(max(0, -dist(x)[fing].min()))


SIG = np.r_[4, 4, 6, np.full(12, .30), np.full(3, .10), .25]
HOLDS = {"Idle1": [0], "Reload": list(range(0, 9)) + list(range(14, 41)) + [63, 64, 65, 66]}      # (9 to 13: the old magazine flies off, nothing to hold)                     # frames with the hand on the magazine


def left_split(x):
    return np.array(x[:3]) * 1e-3 + FOOT * 1e-3, {**{k: (0, x[3 + i], 0) for i, k in enumerate(J)}, "0": tuple(x[15:18]), "01": (0, x[18], 0)}


def left_fit():
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(6) as ex:
        R = list(ex.map(left_one, [(e, k) for e in HOLDS for k in HOLDS[e]], chunksize=2))
        for _ in range(3):                                                                       # again, each frame drawn to the middle of those beside it: a hand that moves smoothly
            X = {(e, k): x for e, k, x, _, _ in R}
            mid = lambda e, k: np.median([X[e, g] for g in range(k - 2, k + 3) if (e, g) in X], 0)
            R = list(ex.map(left_one, [(e, k, mid(e, k)) for e, k in X], chunksize=2))
    o = {}
    for ev, k, x, a, b in R:
        o.setdefault(ev, {})[k] = x.round(5).tolist()
        print("%s %2d  fingers in the metal %4.1f -> %.1f   moved %s   most bent %.0f degrees" % (ev, k, a, b, x[:3].round(1).tolist(), np.degrees(np.abs(x[3:]).max())), flush=True)
    (HERE / "left.json").write_text(json.dumps(o, indent=1))


def at_handle(ev, f):
    k = KEYS.get(ev)
    if not k:
        return 0.0
    t = float(np.interp(f, *zip(*k)))
    return t * t * (3 - 2 * t)


def make(out):
    L = json.loads((HERE / "left.json").read_text())
    I = np.linalg.inv(F)[:3, :3]

    @functools.lru_cache(None)
    def fitted(ev, f):
        """The fit at this frame, over the frames beside it; events without one have the resting hand's."""
        q = {int(k): np.array(v) for k, v in L.get(ev, L["Idle1"]).items()}
        k = sorted(q)
        at = lambda g: np.array([np.interp(g, k, [q[i][n] for i in k]) for n in range(19)])
        return left_split(sum(w * at(g) for g, w in ((f - 1, .15), (f, .7), (f + 1, .15))) if ev in L and 0 < f < k[-1] else at(f))

    @functools.lru_cache(None)
    def there(ev, f):
        return wk.rel_pose(BASE + ev, f, models_dir=config.UNPACKED_MODELS_DIR)[0]["bip01 l hand"][3, :3]

    def left(ev, f, turned):                                                                    # with the magazine, also when it is turned in the hand; at the handle: to our handle
        t = at_handle(ev, f)
        o = (fitted(ev, f)[0] @ I @ turned) * (1 - t) + (KNOB * 1e-3 @ I) * t
        if ev in HELD:
            o = o + there("Idle1", 0) - there(ev, f)
        if ev in ROUND:
            k, v = zip(*ROUND[ev])
            o = o + np.array([np.interp(f, k, [q[i] for q in v]) for i in range(3)]) * 1e-3 @ I
        return o

    def bends(ev, f):
        t = wrap(ev, f)
        N = wk.pose_clip(BASE + ev, f, models_dir=config.UNPACKED_MODELS_DIR)[0]
        o = {k: np.array(v) * (1 - at_handle(ev, f)) for k, v in fitted(ev, f)[1].items()}
        for k, v in thumb_turns(N, t).items():                                                  # first into THUMB, then the small turn of the fit
            o[k] = both(v, o[k] * t)
        return o

    p = np.array([M.XC, PIN[1] * 1e-3, -PIN[0] * 1e-3])
    fj = HERE / "fingers.json"
    return OC.make(out, BASE, {"cock": p}, pull=(PULL, 1.0, -1), squeeze=SQUEEZE, left=left, left_bend=bends, fingers=fj if fj.exists() else None, flip=F, grip=(M.XC, -.010, -.025), firm=True,
                   tracks=OC.open_bolt(BASE, wk.rel_pose(BASE + "Idle1", 0, models_dir=config.UNPACKED_MODELS_DIR)[0]["gunlock"][3, :3], 107.0, {"Reload": 53, "Arm": 47}))


if __name__ == "__main__":
    if "left" in sys.argv:
        left_fit()
    if "fit" in sys.argv:
        HF.fit(spec, HERE / "fingers.json")
