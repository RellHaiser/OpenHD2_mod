"""gammon82_clips.py OUT : the first-person animations of the Gammon bomb, #FPVGammon82..., from the game's own of the No. 69 (#FPVGnew69...).
How the bomb is drawn, held, thrown and put away is as there. The right hand is laid round the bag, which is far wider (gammon82_hands.py). In the throw the left hand now does what it only seems to do in the game:
it unscrews the cap and takes it away, so that the fuze and its linen tape are seen. A cap that is gone is shrunk to nothing where it is, so that the game's blend between two clips never throws it across the picture.
Metres, the eye's axes: x right, y up, z ahead; rows are vectors. 25 frames a second."""
import copy
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path[:0] = [str(HERE), str(HERE.parent / "breda30"), str(HERE.parents[1])]
import config

config.setup_sys_path()
import breda30_clips as BC
import breda30_hands as BH
import gammon82_hands  # noqa: F401 (its folder for the holds)
import hd2_4ds as h4
import hd2_5ds as h5
import numpy as np
import own_clips as OC
import weapon_kit as wk
from breda30_clips import BONES, NONE, curve, mix, shifted, smooth
from own_clips import turn

BASE, FROM = "#FPVGammon82", "#FPVGnew69"
EVENTS = ("Idle1", "Arm", "Disarm", "Shot", "ShotLST")
SRC = config.UNPACKED_MODELS_DIR
BAG, BAG_F, _ = BH.load("bag")
CAP, CAP_F, _ = BH.load("cap")
UP = np.array([0, .012, .010])                              # the bomb is held this much higher and farther than the No. 69: it is larger


def source(ev):
    n = wk.pose_clip(FROM + ev, 0, models_dir=SRC)[1]; return [{k.lower(): v for k, v in wk.pose_clip(FROM + ev, f, models_dir=SRC)[0].items()} for f in range(n + 1)]


def fingers(N, s): return np.array([BH.vec((N["bip01 %s finger%s" % (s, j)] @ np.linalg.inv(N["bip01 %s %s" % (s, BH.UP[j])]))[:3, :3]) for j in BH.J])


def arm(N, s, H, F):
    """The arm's bones for the hand at H with the finger turns F. The elbow stays on the side where it is in the source pose N; what the arm is too short for the shoulder gives."""
    c, u, f, h = (N[b] for b in BONES[s][:4]); un = lambda v: v / np.linalg.norm(v); s0, e0, w0, w = u[3, :3], f[3, :3], h[3, :3], H[3, :3]; a, b = np.linalg.norm(e0 - s0), np.linalg.norm(w0 - e0)
    S = s0.copy(); d = np.linalg.norm(w - S); far = max(0.0, d - (a + b) * .975); S = S + (w - S) / d * far; d = np.linalg.norm(w - S); e = (w - S) / d
    x = (a * a - b * b + d * d) / (2 * d); y = np.sqrt(max(a * a - x * x, 1e-9)); e_ = un(w0 - s0); p = (e0 - s0) - e_ * ((e0 - s0) @ e_); p = un(p) if np.linalg.norm(p) > 5e-3 else np.array([0, -1.0, 0]); p = un(p - e * (p @ e)); E = S + e * x + p * y

    def frame(d0, n0, d1, n1):
        q = lambda d, n: np.array([d, un(n - d * (n @ d)), np.cross(d, un(n - d * (n @ d)))]); return q(d0, n0).T @ q(d1, n1)
    n0, n1 = np.cross(e0 - s0, w0 - e0), np.cross(E - S, w - E); U, A = np.eye(4), np.eye(4)
    U[:3, :3] = u[:3, :3] @ frame(un(e0 - s0), n0, un(E - S), n1); U[3, :3] = S; A[:3, :3] = f[:3, :3] @ frame(un(w0 - e0), n0, un(w - E), n1); A[3, :3] = E
    r = BH.vec((h[:3, :3] @ f[:3, :3].T).T @ (H[:3, :3] @ A[:3, :3].T)); A[:3, :3] = turn(np.array([r[0] * .5, 0, 0])) @ A[:3, :3]       # the forearm takes half of the hand's roll
    C = c.copy(); C[3, :3] += S - s0; W = dict(zip(BONES[s], [C, U, A, H])); B = BH.bones(s, H, F)
    for j, m in zip(BH.J, B[1:]): W["bip01 %s finger%s" % (s, j)] = m
    return W


# --------------------------------------------------------------------------- the throw: frames of the left hand on the cap

ON, OFF, LIFT, GONE_ = 6, 13, 17, 25                         # it has the cap; the thread is free; the cap is off the fuze; out of the picture
TURN = curve([(0, -40), (ON, -34), (OFF, 38), (LIFT, 46), (GONE_, 52)])                 # degrees about the bomb's axis, against the clock seen from above
RISE = curve([(0, 0), (ON, 0), (OFF, 3.5), (LIFT, 36), (20, 52)])                       # mm along it
AWAY = curve([(LIFT - 1, 0, 0, 0), (20, -.075, -.010, -.010), (GONE_, -.17, -.33, -.04), (40, -.17, -.36, -.04)])        # metres, the eye's axes
VIA = (-.060, .095, -.030)                                   # the left hand comes over the cap from above, with open fingers: past the cup, not through it


def cap(f):
    """The cap's move in the bomb's axes."""
    a = np.radians(TURN(max(f, ON))[0] - TURN(ON)[0]); return cap_turn(a) @ shifted((0, RISE(f)[0] * 1e-3, 0))


def cap_turn(a): o = np.eye(4); o[:3, :3] = [[np.cos(a), 0, np.sin(a)], [0, 1, 0], [-np.sin(a), 0, np.cos(a)]]; return o


def shot(S):
    o = []; t0 = 18
    for f, N in enumerate(S):
        k = f
        if t0 <= f <= 26: k = t0 + (26 - t0) * ((f - t0) / (26 - t0)) ** 1.6           # sinks a little later, and is where it was when the arm goes back
        i = int(k); u = k - i; g = mix(S[i]["fpv_weapon"], S[min(i + 1, 40)]["fpv_weapon"], u) if f <= 36 else N["fpv_weapon"].copy()
        thrown = f >= 38; q = g.copy(); q[3, :3] += UP
        if thrown: q[:3, :3] = S[37]["fpv_weapon"][:3, :3]
        r = (BAG @ q, BAG_F)
        if thrown: t = float(smooth((f - 36.5) / 3)); r = (N["bip01 r hand"], BAG_F * (1 - t) + fingers(N, "r") * t)       # it has left the hand, which opens
        # the left hand: to the cap, turns it, takes it off and down to the left
        hold = CAP @ cap_turn(np.radians(TURN(f)[0])) @ shifted((0, RISE(f)[0] * 1e-3, 0)) @ q; m = cap(f) @ q; F = CAP_F.copy()
        if f < ON:
            t = float(smooth(f / ON)); l0 = N["bip01 l hand"] if f == 0 else mix(S[0]["bip01 l hand"], hold, t); l0 = l0.copy(); l0[3, :3] += np.array(VIA) * 27 / 4 * t * t * (1 - t); hold = l0; F = fingers(S[0], "l") * (1 - t) + F * t; F[2:, 1] *= 1 - .30 * 27 / 4 * t * t * (1 - t)
        if f > LIFT - 1:
            v = shifted(AWAY(f)); base = LAST if f > 20 else q; hold = CAP @ cap_turn(np.radians(TURN(f)[0])) @ shifted((0, RISE(f)[0] * 1e-3, 0)) @ base @ v; m = cap(f) @ base @ v
        if f == 20: LAST = q
        o.append({"src": N, "gun": q, "size": NONE if thrown else 1.0, "r": r, "l": (hold, F), "cap": (m, 1.0 if f < GONE_ else NONE)})
    return o


def plain(ev, S):
    o = []; n = len(S)
    for f, N in enumerate(S):
        g = N["fpv_weapon"].copy(); thrown = ev == "ShotLST" and f >= 13; q = g.copy(); q[3, :3] += UP; r = (BAG @ q, BAG_F)
        if thrown: q[:3, :3] = S[12]["fpv_weapon"][:3, :3]
        if thrown: t = float(smooth((f - 11.5) / 3)); a = SHOT[f + 24]; r = (a["bip01 r hand"], BAG_F * (1 - t) + fingers(a, "r") * t)
        o.append({"src": N, "gun": q, "size": NONE if thrown else 1.0, "r": r, "l": (N["bip01 l hand"], fingers(N, "l")), "cap": (q, NONE if ev == "ShotLST" else 1.0)})
    return o


def write(out, ev, frames):
    m = h4.load(str(SRC / (FROM + ev + ".4ds"))); raw = h5.load(str(SRC / (FROM + ev + ".5DS")))["raw"][6:14]; fr = m["frames"]; low = [f["name"].lower() for f in fr]; K = {n: {"rot": [], "pos": [], "scale": []} for n in low}
    for f, p in enumerate(frames):
        W = {"a": p["src"]["a"], "fpv_weapon": p["gun"], "safety": p["cap"][0], **arm(p["src"], "r", *p["r"]), **arm(p["src"], "l", *p["l"])}
        for n, q in zip(low, fr):
            L = W[n] if not q["parent"] else W[n] @ np.linalg.inv(W[low[q["parent"] - 1]]); K[n]["rot"].append(wk.quat(L[:3, :3])); K[n]["pos"].append((f, tuple(map(float, L[3, :3])))); K[n]["scale"].append((f, (float({"fpv_weapon": p["size"], "safety": p["cap"][1]}.get(n, 1.0)),) * 3))
    ob = []
    for n, q in zip(low, fr):
        k = {"rot": [(f, tuple(map(float, v))) for f, v in enumerate(OC.steady(K[n]["rot"]))], "pos": K[n]["pos"], **({"scale": K[n]["scale"]} if n in ("fpv_weapon", "safety") else {})}
        for t in k:
            if np.ptp(np.array([v for _, v in k[t]]), axis=0).max() < 1e-6: k[t] = k[t][:1]
        ob.append((q["name"], k)); q["pos"], q["rot"], q["scale"] = k["pos"][0][1], k["rot"][0][1], k.get("scale", [(0, (1.0, 1.0, 1.0))])[0][1]
    (out / (BASE + ev + ".5DS")).write_bytes(OC.build(len(frames) - 1, ob, raw)); h4.save(m, str(out / (BASE + ev + ".4ds")))


SHOT = source("Shot")


def make(out):
    out = Path(out); out.mkdir(parents=True, exist_ok=True)
    for ev in EVENTS: write(out, ev, shot(SHOT) if ev == "Shot" else plain(ev, source(ev)))
    return EVENTS


if __name__ == "__main__": print("CLIPS", *make(sys.argv[1]))
