"""grip_fit.py : lays the game's right hand on revolver.py's gun and writes fingers.json for clips.py.
The hand stands still against the gun in all eight clips; only the index finger moves. Found by least squares: how far the hand moves, and small turns of the finger joints, so that no skin lies
in the gun, the thumb touches the frame's side and the last joint of the index lies on the trigger's front, at rest and pulled. Turns are in each joint's own axes, before the clip's own turn.
Made in two steps 12-27: the whole hand (NO2_HAND, NO2_THUMB as below), then with NO2_KEEP=that file the index alone, from several NO2_START; fingers.json is the result. Argument: where to write (else fingers.json)."""
import json
import os
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.dont_write_bytecode = True
sys.path[:0] = [str(HERE), str(ROOT)]
import config

config.setup_sys_path()
import clips
import hands as HD
import outline as O
import revolver as R
import shapes as SH
import weapon_kit as wk

HANDS = str(wk._find_ci(config.UNPACKED_MODELS_DIR, "FPV_hands.4ds"))
J = ["bip01 r finger" + s for s in ("0", "01", "1", "11", "12", "2", "21", "22", "3", "31", "32", "4", "41", "42")]
KIDS = {"0": ["01"], "1": ["11", "12"], "11": ["12"], "2": ["21", "22"], "21": ["22"], "3": ["31", "32"], "31": ["32"], "4": ["41", "42"], "41": ["42"]}


def turn(v):
    a = np.linalg.norm(v)
    M = np.eye(4)
    if a > 1e-9:
        k = np.array(v) / a
        X = np.array([[0, k[2], -k[1]], [-k[2], 0, k[0]], [k[1], -k[0], 0]])
        M[:3, :3] = np.eye(3) + np.sin(a) * X + (1 - np.cos(a)) * X @ X
    return M


def poly(P, q):
    """Signed distance of the points q (z, y) to the polygon P, minus inside."""
    a, b = P, np.roll(P, -1, 0)
    e, w = b - a, q[:, None] - a[None]
    t = np.clip((w * e).sum(-1) / (e * e).sum(-1), 0, 1)
    d = np.sqrt(((w - e[None] * t[..., None]) ** 2).sum(-1).min(1))
    c = (a[None, :, 1] <= q[:, None, 1]) != (b[None, :, 1] <= q[:, None, 1])
    x = a[None, :, 0] + (q[:, None, 1] - a[None, :, 1]) * e[None, :, 0] / np.where(e[:, 1] == 0, 1e-9, e[:, 1])[None]
    return np.where((c & (q[:, None, 0] < x)).sum(1) % 2 == 1, -d, d)


def plate(P, q, x0, x1, r=0.0):
    """The same for the outline P between x0 and x1 (mm), its edges rounded with r."""
    d = np.stack([poly(P, q[:, [2, 1]]) + r, np.abs(q[:, 0] - (x0 + x1) / 2) - (x1 - x0) / 2 + r], -1)
    return np.minimum(d.max(1), 0) + np.linalg.norm(np.maximum(d, 0), axis=1) - r


G = lambda q: np.array([R.G(u) for u in q])
FR, GR, TR = G(R.FRAME), G([(x, min(y, 640)) for x, y in R.GRIP if y < 660] + [(288, 640)]), np.array(O.soft(R.TRIG, .6, 2, 2))
UP = G([q for q in R.FRAME if not (q[0] < 385 and q[1] > 306)])                                             # the wide part of the frame, without the grip's strap
GU = G(R.GUARD)
FR, GR, UP, TR = (np.array(SH.simp([tuple(v) for v in q], .25)) for q in (FR, GR, UP, TR))
PIN = np.array(R.G(R.TRIGGER))


def pulled(a):
    c, s = np.cos(a), np.sin(a)
    q = TR - PIN
    return PIN + np.stack([q[:, 0] * c + q[:, 1] * s, -q[:, 0] * s + q[:, 1] * c], -1)                       # (z, y), as the clips turn it


def still(q):
    """Distance of the points to the gun without its trigger."""
    h = np.interp(q[:, 2], *zip(*sorted(R.TAIL)))                                                             # the frame's tapered tail
    up = np.stack([poly(UP, q[:, [2, 1]]) + .8, np.abs(q[:, 0]) - h + .8], -1)
    up = np.minimum(up.max(1), 0) + np.linalg.norm(np.maximum(up, 0), axis=1) - .8
    s = [up, plate(FR, q, -6.2, 6.2, .3), plate(GR, q, 6.0, R.GW, 5.0), plate(GR, q, -R.GWL, -6.0, 5.0)]
    i = np.minimum.reduce([np.linalg.norm(q[:, [2, 1]] - (g0 + (g1 - g0) * np.clip(((q[:, [2, 1]] - g0) @ (g1 - g0)) / ((g1 - g0) @ (g1 - g0)), 0, 1)[:, None]), axis=1) for g0, g1 in zip(GU[:-1], GU[1:])]) - 1.05
    return np.minimum.reduce(s + [np.maximum(i, np.abs(q[:, 0]) - 5.2)])


LO, HI, ST = np.array([-24.0, -84.0, -84.0]), np.array([24.0, 56.0, 62.0]), 1.0
AXES = [np.arange(LO[i], HI[i] + .1, ST) for i in range(3)]
_g = np.stack(np.meshgrid(*AXES, indexing="ij"), -1).reshape(-1, 3)
FIELD = None if os.environ.get("NO2_SHAPE") else np.concatenate([still(c) for c in np.array_split(_g, 60)]).reshape([len(a) for a in AXES])


def gun(q, a, blade):
    """Distance to the gun from its grid (points outside count as far away); `blade`: the points that may meet the trigger, turned by a."""
    f = (q - LO) / ST
    ok = ((f >= 0) & (f < np.array(FIELD.shape) - 1.001)).all(1)
    f = np.where(ok[:, None], f, 0.0)
    i = f.astype(int)
    t = f - i
    d = 0.0
    for c in range(8):
        o = np.array([c & 1, c >> 1 & 1, c >> 2])
        d = d + FIELD[tuple((i + o).T)] * np.prod(np.where(o, t, 1 - t), 1)
    d = np.where(ok, d, 9.0)
    d[blade] = np.minimum(d[blade], plate(pulled(a), q[blade], -3.7, 3.7, .6))
    return d


class Hand:
    def __init__(s, ev, f):
        Q, _ = wk.pose_clip(clips.BASE + ev, f, models_dir=config.UNPACKED_MODELS_DIR)
        I = np.linalg.inv(Q["fpv_weapon"])
        s.N = {k.lower(): Q[k] @ I for k in Q}
        v, F, _, par, inv, vj, names, _ = HD.load(HANDS)
        s.low = [n.lower() for n in names]
        s.v, s.inv, s.vj, s.par = np.c_[v[:len(vj), :3], np.ones(len(vj))], inv, vj, par
        w = np.array(["" if j == 0 else s.low[j - 1] for j in vj[:, 0]])
        own = np.array([(" r finger" in n) or n.endswith("r hand") for n in w])
        T = F[(F < len(vj)).all(1)]
        T = T[own[T].any(1)]
        n = 3
        B = np.array([(i, j, n - i - j) for i in range(n + 1) for j in range(n + 1 - i)], float) / n
        s.T, s.B = T, B
        s.of = np.repeat(w[T[:, 0]], len(B))
        s.w = np.where(np.char.find(s.of, "finger") >= 0, 1.0, .7)
        s.m = {k: np.nonzero(np.char.endswith(s.of, k))[0] for k in ("finger01", "finger22", "finger32", "finger42", "finger12")}
        s.index = np.nonzero(np.char.find(s.of, "finger1") >= 0)[0]

    def pose(s, off, t):
        N = dict(s.N)
        D = np.eye(4)
        D[3, :3] = np.array(off) * 1e-3
        for n in N:
            if " r " in n:
                N[n] = N[n] @ D
        for k in ("0", "01", "1", "11", "12", "2", "21", "22", "3", "31", "32", "4", "41", "42"):
            if k in t and np.any(t[k]):
                b = "bip01 r finger" + k
                new = turn(t[k]) @ N[b]
                M = np.linalg.inv(N[b]) @ new
                N[b] = new
                for c in KIDS.get(k, ()):
                    N["bip01 r finger" + c] = N["bip01 r finger" + c] @ M
        return N

    def skin(s, N):
        M = np.array([np.eye(4)] + [s.inv[i] @ N[n] for i, n in enumerate(s.low)])
        j, w = s.vj[:, 0], s.vj[:, 1] / 256.0
        A = M[j] * (1 - w)[:, None, None] + M[np.r_[0, s.par][j]] * w[:, None, None]
        return np.einsum("ni,nij->nj", s.v, A)[:, :3] * 1e3

    def samples(s, N):
        return np.einsum("bk,fkd->fbd", s.B, s.skin(N)[s.T]).reshape(-1, 3)


PULLED = abs(np.radians(27.0)) * clips.PULL
# how far each may go (radians; about x = twist, y = sideways, z = bend; 0 = not at all); off in mm about BASE
THUMB = np.array([float(v) for v in os.environ.get("NO2_THUMB", "-15 34 -22").split()])
BASE = np.array([float(v) for v in os.environ.get("NO2_HAND", "3 5 -8").split()])
KEYS = [("off", (1.5, 2.0, 2.0)), ("0", (.12, .30, .30)), ("01", (0, .08, .40)), ("1", (.05, .16, .22)), ("11", (0, .05, .40)), ("12", (0, 0, .35)), ("s11", (0, .05, .40)), ("s12", (0, 0, .35)),
        ("2", (0, .05, .15)), ("21", (0, 0, .20)), ("3", (0, .05, .15)), ("31", (0, 0, .20)), ("4", (0, .05, .15)), ("41", (0, 0, .20))]
KEEP = json.loads(Path(os.environ["NO2_KEEP"]).read_text()) if os.environ.get("NO2_KEEP") else None       # an earlier fingers.json: only the index finger is fitted again
if KEEP:
    KEYS = [(k, {"1": (.08, .30, .30), "11": (0, .06, .60), "12": (0, 0, .45), "s11": (0, .06, .60), "s12": (0, 0, .45)}.get(k, (0, 0, 0))) for k, _ in KEYS]
SIG = np.array([v for _, q in KEYS for v in q])
FREE = np.nonzero(SIG)[0]


def split(x):
    f = np.zeros(len(SIG))
    f[FREE] = x
    o = {k: f[3 * i:3 * i + 3] for i, (k, _) in enumerate(KEYS)}
    o["off"] = o["off"] + BASE
    if KEEP:
        o.update({k: np.array(v) for k, v in KEEP.items() if k not in ("1", "11", "12", "s11", "s12")})
    return o


def shapes(x, H):
    o = split(x)
    rest = {k: v for k, v in o.items() if k not in ("off", "s11", "s12")}
    shot = {**rest, "11": o["s11"], "12": o["s12"]}
    return H[0].pose(o["off"], rest), H[1].pose(o["off"], shot)


def residual(x, H, detail=False):
    N = shapes(x, H)
    out, info = [], []
    for h, n, a, slack in zip(H, N, (0.0, PULLED), (.8, 0.0)):
        q = h.samples(n)
        of = h.of
        d = gun(q, a, h.index)
        w = h.w
        out.append(np.maximum(0, .15 - d) * w * .35)
        # touch: thumb on the side, three fingers on the grip
        for k, w_ in (("finger01", 1.2), ("finger22", .5), ("finger32", .5), ("finger42", .5)):
            m = h.m[k]
            out.append(np.array([(np.sort(d[m])[:6].mean() - .1) * w_]))
        th = q[h.m["finger01"]].mean(0)                                                                         # the thumb lies forward along the side
        out.append((th - THUMB) * (.10, .14, .22))
        # the last joint of the index before the trigger: its middle on the gun's middle line, its skin on the blade
        b0 = n["bip01 r finger12"][3, :3] * 1e3
        m = h.m["finger12"]
        p = q[m]
        mid = p.mean(0)
        T = pulled(a)
        front = T[(T[:, 1] < 3) & (T[:, 1] > -30)]
        zf = np.interp(mid[1], *zip(*sorted({round(y, 1): max(z for z, y2 in front if abs(y2 - y) < 1.6) for z, y in front}.items())))
        r = (np.percentile(p[:, 2], 95) - np.percentile(p[:, 2], 5)) / 2
        ax = mid - b0
        ax = ax / np.linalg.norm(ax)
        out.append(np.array([(mid[0] - (2.5 if slack else .5)) * .4, (mid[1] + 8.0) * .25, (np.sort(np.abs(plate(T, p, -3.7, 3.7, .6)))[:5].mean() - slack) * 1.5, min(0.0, mid[2] - zf - 4.5) * 2.5, max(0.0, ax[2] + .15) * 6.0]))
        info.append(dict(thumb=th.round(1).tolist(), deepest=round(float(-d.min()), 2), where=str(of[d.argmin()]), at=q[d.argmin()].round(1).tolist(), skin_in=int((d < -.5).sum()), index_mid=mid.round(1).tolist(), blade=round(float(zf), 1), axis=ax.round(2).tolist()))
    o = split(x)
    out.append(x / SIG[FREE] * .55)
    out.append((np.concatenate([o["s12"] - o["12"], o["s11"] - o["11"]])) * 1.5)
    return (np.concatenate(out), info) if detail else np.concatenate(out)


def fit(H, n=25):
    x = np.zeros(len(FREE))
    if KEEP and os.environ.get("NO2_START"):
        x[[1, 4, 7]] = [float(v) for v in os.environ["NO2_START"].split()]                                # sideways turn of joint 1, bend of 11 at rest and pulled
    st = np.where(FREE < 3, .02, .002)
    lam, r = 1.0, residual(x, H)
    for it in range(n):
        Jm = np.stack([residual(x + st * (np.arange(len(x)) == i), H) for i in range(len(x))], -1)
        Jm = (Jm - r[:, None]) / st
        A, g = Jm.T @ Jm, Jm.T @ r
        ok = False
        for _ in range(6):
            dx = -np.linalg.solve(A + lam * np.diag(np.diag(A) + 1e-3), g)
            q = residual(x + dx, H)
            if q @ q < r @ r:
                ok = (r @ r - q @ q) > 1e-4 * (r @ r)
                x, r, lam = x + dx, q, lam * .4
                break
            lam *= 3
        if not ok:
            break
    print("steps", it + 1, "left", round(float(r @ r), 2))
    return x


if __name__ == "__main__":
    H = Hand("Idle1", 0), Hand("Shot", 2)
    x = fit(H)
    info = residual(x, H, True)[1]
    print("after", info)
    o = split(x)
    print({k: (np.degrees(v) if k != "off" else v).round(1).tolist() for k, v in o.items()})
    Path(sys.argv[1] if len(sys.argv) > 1 else HERE / "fingers.json").write_text(json.dumps({k: np.round(v, 5).tolist() for k, v in o.items()}, indent=1))
