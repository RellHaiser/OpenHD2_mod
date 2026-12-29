"""breda30_clips.py : the first-person animations of breda30.py (item 438), #FPVBreda30...
How the gun moves when it is drawn, raised to the eye and fired comes from our ZB vz. 26 (mods/Light_Machine_Guns); hands and arms are laid on this gun (breda30_hands.py), and the reload is its own.

The reload is the real drill. The magazine never leaves the gun: its catch is pressed and it swings forward about the pin at its front corner until it lies along the gun with its mouth to the rear. The right hand
brings a charger of twenty cartridges, pushes them in from behind, bullets first to the gun, and draws the empty charger out; the magazine is swung shut and the cocking handle pulled back and let go. The left hand
keeps the gun the whole time; only its fingers make room for the open magazine.

Moving parts, direct children of fpv_weapon: gunlock (cocking handle), cock (trigger), magbox (the magazine), rounds (its cartridges); `magazine` (the charger) lies beside it. Cartridges and charger that are not to be
seen are shrunk to nothing where they are, so that the game's blend between two clips never throws them across the picture.
Places in metres, x right, y up, z forward; rows are vectors. 25 frames a second."""
import copy
import functools
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.dont_write_bytecode = True
sys.path[:0] = [str(HERE), str(ROOT)]
import breda30 as M
import breda30_hands as BH
import hd2_4ds as h4
import hd2_5ds as h5
import numpy as np
import own_clips as OC
import weapon_kit as wk
from own_clips import turn

BASE, FROM = "#FPVBreda30", "#FPVZb26"
DONOR = BH.SEEDS                                                          # folder of the clips we begin with
mm = lambda *v: np.array(v, float) * 1e-3
PIVOT = {"gunlock": mm(30, 32, M.HZ), "cock": mm(0, 4, 42.0), "magbox": mm(*M.HINGE), "rounds": mm(96, 58, 311), "magazine": mm(60, 58, 311)}
REST = {k: wk.trs(tuple(v), (0, 0, 0, 1)) for k, v in PIVOT.items()}
PULL, CLIP_PULL = 13.0, 10.0                                              # degrees our trigger turns, and the donor's
HIP, AIM = np.array([-.012, -.004, .035]), np.array([0, -M.SL * 1e-3, .215])  # our gun against the donor's when held low; its place when aimed: the line of sight through the eye
NONE = 1e-3                                                               # the size of what is not to be seen
BONES = {s: ["bip01 %s %s" % (s, n) for n in ("clavicle", "upperarm", "forearm", "hand")] + ["bip01 %s finger%s" % (s, j) for j in BH.J] for s in "lr"}


# --------------------------------------------------------------------------- small mathematics

def smooth(t):
    t = np.clip(t, 0, 1); return t * t * (3 - 2 * t)


def curve(keys):
    """Smooth way through (frame, values...) that never overshoots a key (monotone in every value)."""
    k = np.array(keys, float); x, y = k[:, 0], k[:, 1:]; h = np.diff(x)[:, None]; d = np.diff(y, axis=0) / h; m = np.zeros_like(y)
    for i in range(1, len(x) - 1):
        a, b = d[i - 1], d[i]; w1, w2 = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]; m[i] = np.where(a * b > 0, (w1 + w2) / (w1 / np.where(a == 0, 1, a) + w2 / np.where(b == 0, 1, b)), 0)

    def at(f):
        if f <= x[0]: return y[0].copy()
        if f >= x[-1]: return y[-1].copy()
        i = int(np.searchsorted(x, f, "right") - 1); t = (f - x[i]) / h[i, 0]
        return y[i] * (1 + 2 * t) * (1 - t) ** 2 + m[i] * h[i, 0] * t * (1 - t) ** 2 + y[i + 1] * t * t * (3 - 2 * t) + m[i + 1] * h[i, 0] * t * t * (t - 1)
    return at


def mix(A, B, t):
    """Between two places: straight, and turning the short way."""
    o = np.eye(4); o[:3, :3] = turn(BH.vec(B[:3, :3] @ A[:3, :3].T) * t) @ A[:3, :3]; o[3, :3] = A[3, :3] * (1 - t) + B[3, :3] * t; return o


def about(R, at):
    o = np.eye(4); o[:3, :3] = R; o[3, :3] = at - at @ R; return o


def shifted(v):
    o = np.eye(4); o[3, :3] = v; return o


def swing(deg):
    """The magazine about its pin: 0 shut, 90 open."""
    a = np.radians(deg); return about(np.array([[np.cos(a), 0, np.sin(a)], [0, 1, 0], [-np.sin(a), 0, np.cos(a)]]), PIVOT["magbox"])


# --------------------------------------------------------------------------- arms

@functools.lru_cache(None)
def source(ev):
    N = [{k.lower(): v for k, v in wk.pose_clip(FROM + ev, f, models_dir=DONOR)[0].items()} for f in range(wk.pose_clip(FROM + ev, 0, models_dir=DONOR)[1] + 1)]; return N


FOLLOW, ELBOW = np.array([1.2, -.3, 0]), 1.2                          # where the shoulder goes when it follows, and how far out the elbow points then (.45 else)
REACH = {"l": (.282, .243), "r": (.282, .238)}


def arm(N, s, H, F):
    """The arm's bones for the hand at H (4 x 4, the eye's axes) with the finger turns F. Its elbow bends to the side it does in the source pose N; if the hand is too far away the shoulder follows, low and out of the picture."""
    c, u, f, h = (N[b] for b in BONES[s][:4]); a, b = REACH[s]; S, w = u[3, :3].copy(), H[3, :3]; d = np.linalg.norm(w - S); far = max(0.0, d - (a + b) * .955)
    if far: S = S + (w - S) / d * far + far * np.array([1 if s == "r" else -1, 1, 1]) * FOLLOW; d = np.linalg.norm(w - S); S = w + (S - w) * min(1, (a + b) * .985 / d)
    d = np.linalg.norm(w - S); e = (w - S) / d; x = (a * a - b * b + d * d) / (2 * d); y = np.sqrt(max(a * a - x * x, 1e-8))
    out_ = .45 + (ELBOW - .45) * smooth(far / .10); pole = np.array([out_ if s == "r" else -out_, -1.0, -.10]); p = pole - e * (pole @ e); p /= np.linalg.norm(p); E = S + e * x + p * y

    def frame(d0, n0, d1, n1):                      # the turn that takes one bone's direction and bending plane to another's
        q = lambda d, n: np.array([d, (n - d * (n @ d)) / np.linalg.norm(n - d * (n @ d)), np.cross(d, (n - d * (n @ d)) / np.linalg.norm(n - d * (n @ d)))])
        return q(d0, n0).T @ q(d1, n1)
    un = lambda v: v / np.linalg.norm(v)
    s0, e0, w0 = u[3, :3], f[3, :3], h[3, :3]; n0, n1 = np.cross(e0 - s0, w0 - e0), np.cross(E - S, w - E); o = {}
    U, A = np.eye(4), np.eye(4); U[:3, :3] = u[:3, :3] @ frame(un(e0 - s0), n0, un(E - S), n1); U[3, :3] = S; A[:3, :3] = f[:3, :3] @ frame(un(w0 - e0), n0, un(w - E), n1); A[3, :3] = E
    # the forearm takes half of the hand's roll, as a real one does
    k = un(w - E); r = BH.vec((h[:3, :3] @ f[:3, :3].T).T @ (H[:3, :3] @ A[:3, :3].T)); A[:3, :3] = turn(np.array([r[0] * .5, 0, 0])) @ A[:3, :3]
    C = c.copy(); C[3, :3] += S - s0; W = dict(zip(BONES[s], [C, U, A, H])); B = BH.bones(s, H, F)
    for j, m in zip(BH.J, B[1:]): W["bip01 %s finger%s" % (s, j)] = m
    return W


# --------------------------------------------------------------------------- one frame -> the clip's tracks

def write(out, ev, donor_ev, frames):
    """frames: per frame {gun: 4x4, r: (hand, fingers), l: (hand, fingers), src: the source pose, part: (4x4 it moves by in the gun, size)}."""
    m = h4.load(str(DONOR / (FROM + donor_ev + ".4ds"))); raw = h5.load(str(DONOR / (FROM + donor_ev + ".5DS")))["raw"][6:14]; fr = m["frames"]; low = [f["name"].lower() for f in fr]
    i = low.index("gunlock01"); fr[i]["name"] = "rounds"; q = copy.deepcopy(fr[low.index("gunlock")]); q["name"] = "magbox"; fr.append(q); low = [f["name"].lower() for f in fr]; K = {n: {"rot": [], "pos": []} for n in low}
    for f, p in enumerate(frames):
        W = {"a": p["src"]["a"], "fpv_weapon": p["gun"], **arm(p["src"], "r", *p["r"]), **arm(p["src"], "l", *p["l"])}
        for part in REST:
            X, size = p.get(part, (np.eye(4), 1.0)); L = REST[part] @ X; W[part] = L @ p["gun"]
            if part in ("rounds", "magazine"): K[part].setdefault("scale", []).append((f, (size,) * 3))
        for d in ("blsdum", "shdum", "cardum"): W[d] = p["src"][d] @ np.linalg.inv(p["src"]["fpv_weapon"]) @ p["gun"]
        for n, q in zip(low, fr):
            L = W[n] if not q["parent"] else W[n] @ np.linalg.inv(W[low[q["parent"] - 1]]); K[n]["rot"].append(wk.quat(L[:3, :3])); K[n]["pos"].append((f, tuple(map(float, L[3, :3]))))
    ob = []
    for n, q in zip(low, fr):
        k = {"rot": [(f, tuple(map(float, v))) for f, v in enumerate(OC.steady(K[n]["rot"]))], "pos": K[n]["pos"], **({"scale": K[n]["scale"]} if "scale" in K[n] else {})}
        for t in k:                                                       # what stands still needs one key
            if np.ptp(np.array([v for _, v in k[t]]), axis=0).max() < 1e-6: k[t] = k[t][:1]
        ob.append((q["name"], k)); q["pos"], q["rot"], q["scale"] = k["pos"][0][1], k["rot"][0][1], k.get("scale", [(0, (1.0, 1.0, 1.0))])[0][1]
    (out / (BASE + ev + ".5DS")).write_bytes(OC.build(len(frames) - 1, ob, raw)); h4.save(m, str(out / (BASE + ev + ".4ds")))


# --------------------------------------------------------------------------- the clips made from the ZB's

GRIP, GRIP_F, _ = BH.load("grip")
LEFT, LEFT_F, _ = BH.load("left")
UNDER, UNDER_F, _ = BH.load("under")                                     # the left hand while the magazine is open: its fingertips are not where the magazine swings to
FULL, EMPTY, GONE = (np.eye(4), 1.0), (np.eye(4), NONE), (np.eye(4), NONE)
G0, G1 = source("Idle1")[0]["fpv_weapon"], source("AimShot")[0]["fpv_weapon"]


def ours(g):
    """Our gun's place for the donor's: lower or higher by HIP, and as it rises to the eye exactly on our own line of sight."""
    t = float(np.clip((g[3, :3] - G0[3, :3]) @ (G1[3, :3] - G0[3, :3]) / ((G1[3, :3] - G0[3, :3]) @ (G1[3, :3] - G0[3, :3])), 0, 1)) if np.abs(g[:3, :3] - np.eye(3)).max() < .03 else 0.0
    o = np.eye(4); o[:3, :3] = turn(-BH.vec(G1[:3, :3]) * smooth(t)) @ g[:3, :3]; o[3, :3] = g[3, :3] + HIP * (1 - t) + (AIM - G1[3, :3]) * t; return o


def trigger(N):
    c = N["cock"] @ np.linalg.inv(N["fpv_weapon"]); return float(np.clip(np.degrees(np.arctan2(c[1, 2], c[1, 1])) / CLIP_PULL, 0, 1))


def squeezed(F, t):
    F = F.copy(); i = BH.J.index("1"); F[i, 1] -= .06 * t; F[i + 1, 1] -= .13 * t; F[i + 2, 1] -= .10 * t; return F


def simple(ev, rounds=lambda f: 1.0):
    o = []
    for f, N in enumerate(source(ev)):
        g, t = ours(N["fpv_weapon"]), trigger(N) if "Shot" in ev else 0.0
        o.append({"src": N, "gun": g, "r": (GRIP @ g, squeezed(GRIP_F, t)), "l": (LEFT @ g, LEFT_F), "cock": (about(turn(np.radians([PULL * t, 0, 0])), PIVOT["cock"]), 1.0), "rounds": (np.eye(4), rounds(f)), "magazine": GONE})
    return o


# --------------------------------------------------------------------------- the reload

BOX, PULL_, LOOP, COCK = (BH.load(n)[:2] for n in ("box", "pull", "loop", "cock"))
END = 122
PRESS, OPEN, IN, DRAWN, SHUT, BACK, HOME = 14, 23, 62, 74, 98, 108, 111    # frames of what is heard: catch, magazine open, cartridges in, charger out, magazine shut, handle back, handle home
# the gun, held up and turned so that its right side is seen: right, up, ahead of its place when held low; muzzle up, to the right (minus: left), top to the left
GUN = curve([(0, 0, 0, 0, 0, 0, 0), (11, -.066, .062, -.005, 5, -13, 17), (OPEN, -.082, .060, -.055, 6, -14, 19), (36, -.076, .052, -.050, 4, -12, 16), (52, -.074, .066, -.010, 6, -15, 20), (DRAWN, -.074, .064, -.012, 6, -14, 19),
             (90, -.082, .060, -.055, 5, -13, 17), (95, -.092, .064, -.045, 5, -13.5, 18), (101, -.112, .078, .030, 6, -17, 22), (111, -.110, .080, .032, 6, -16, 23), (END - 1, 0, 0, 0, 0, 0, 0), (END, 0, 0, 0, 0, 0, 0)])
KICKS = ((PRESS, .4, (.001, -.001, 0), (.3, 0, .4)), (OPEN, 1, (0, -.002, .005), (-.9, .8, -1.2)), (IN, 1, (0, .001, .006), (.7, .9, .6)), (DRAWN - 7, .5, (0, 0, -.004), (-.4, -.5, 0)), (SHUT, 1, (-.004, -.001, -.003), (.5, -1.2, 1.6)),
         (BACK, 1, (.002, -.002, -.008), (1.3, .5, -.8)), (HOME, 1, (0, 0, .005), (-.8, 0, .4)))
DOOR = curve([(0, 0), (PRESS, 0), (17, 9), (OPEN - 1, 84), (OPEN, 90), (90, 90), (93, 74), (SHUT - 1, 7), (SHUT, 0), (END, 0)])
HANDLE = curve([(0, 0), (104, 0), (106, .45), (BACK, 1), (BACK + 1, 1), (HOME, 0), (END, 0)])
SLIDE_IN, SLIDE_OUT = curve([(52, 152), (54, 140), (58, 70), (IN, 0)]), curve([(66, 0), (68, 14), (DRAWN, 152)])  # mm between the charger and its place in the open magazine
POUCH = np.eye(4); POUCH[:3, :3] = BH.base(dict(x=(-.10, -.55, .83), z=(-.95, .25, .05))); POUCH[3, :3] = (.25, -.46, .10)      # the right hand at the belt, out of sight


def gun(f):
    g = source("Idle1")[0]["fpv_weapon"]; v = GUN(f); p, r = v[:3].copy(), v[3:].copy()
    for at, k, dp, dr in KICKS:
        t = f - at
        if t >= -1: w = k * (1 if t == 0 else .5 if t < 0 else np.exp(-t / 2.2) * np.cos(t * 1.15)); p += w * np.array(dp); r += w * np.array(dr)
    a, b, c = np.radians(r); o = ours(g); R = turn((0, 0, c)) @ turn((-a, 0, 0)) @ turn((0, b, 0)); X = np.eye(4); X[:3, :3] = R; at = np.array([0, .057, .10])
    Y = shifted(-at) @ X @ shifted(at) @ o; Y[3, :3] += p; return Y


def charger(f):
    """How far the charger stands behind the open magazine: its move in the gun."""
    d = SLIDE_IN(f)[0] if f < 64 else SLIDE_OUT(f)[0]; return swing(90) @ shifted((0, 0, -d * 1e-3))


# the right hand: (from frame, to frame, what it leaves, what it goes to, by way of (right, up, ahead; the eye's axes))
def hold(name, f):
    if name == "grip": return GRIP @ gun(f), GRIP_F
    if name == "box": return BOX[0] @ swing(DOOR(f)[0]) @ gun(f), BOX[1]
    if name == "pull": return PULL_[0] @ swing(DOOR(f)[0]) @ gun(f), PULL_[1]
    if name == "loop": return LOOP[0] @ charger(f) @ gun(f), LOOP[1]
    if name == "cock": return COCK[0] @ shifted((0, 0, -HANDLE(f)[0] * M.TRAVEL * 1e-3)) @ gun(f), COCK[1]
    if name == "pouch": return POUCH, LOOP[1]
    return POUCH, GRIP_F


WAY = [(2, 12, "grip", "box", (.05, .01, 0)), (16, OPEN, "box", "pull", (0, 0, 0)), (OPEN + 1, 35, "pull", "pouch", (.05, .02, 0)), (38, 51, "pouch", "loop", (.03, -.01, -.03)), (DRAWN, 82, "loop", "pouch", (.02, -.01, -.03)),
       (83, 90, "pouch", "pull", (.07, .02, .02)), (91, SHUT, "pull", "box", (0, 0, 0)), (SHUT + 1, 104, "box", "cock", (.045, .01, 0)), (BACK + 1, END - 2, "cock", "grip", (.03, -.02, 0))]


AWAY, SHIFT = .032, .020                                                 # metres off the magazine's outer end: on the way to and from it, and to change the hold on it
ROUND = {("to", "box"): (.06, 0, .05), ("from", "box"): (.03, 0, -.02), ("to", "pull"): (0, 0, -.02), ("from", "pull"): (.06, 0, .05)}      # the fingertips lie round its far edge: past that, not through it (right, up, ahead)


def right(f):
    now = "grip"
    for a, b, p, q, via in WAY:
        if f <= a: return hold(p, f)
        if f < b:
            A, B, t = hold(p, f), hold(q, f), float(smooth((f - a) / (b - a))); H = mix(A[0], B[0], t); k = 4 * t * (1 - t); H[3, :3] += np.array(via) * k; F = A[1] * (1 - t) + B[1] * t
            if via != (0, 0, 0): F[3:, 1] *= 1 - .35 * k                  # fingers open on the way
            out = sum(27 / 4 * u * u * (1 - u) for u, n in ((t, q), (1 - t, p)) if n in ("box", "pull"))       # to and from the magazine past its outer end, and off it a little to change the hold
            if out: H[3, :3] += (AWAY if via != (0, 0, 0) else SHIFT) * out * (swing(DOOR(f)[0]) @ gun(f))[0, :3]
            for u, v in ((t, ROUND.get(("to", q))), (1 - t, ROUND.get(("from", p)))):
                if v and via != (0, 0, 0): H[3, :3] += np.array(v) * 27 / 4 * u * u * (1 - u)
            return H, F
        now = q
    return hold(now, f)


def left(f):
    t = float(smooth((f - 3) / 11) - smooth((f - SHUT - 3) / 13)); k = 4 * t * (1 - t); H = mix(LEFT, UNDER, t); H[3, 1] -= .002 * k; F = LEFT_F * (1 - t) + UNDER_F * t; F[2:, 1] *= 1 - .10 * k
    return H, F


def reload():
    N = source("Idle1")[0]; o = []; carry = np.linalg.inv(LOOP[0])
    for f in range(END + 1):
        g = gun(f); r = right(f); X = carry @ r[0] @ np.linalg.inv(g); X = charger(f) if 51 <= f <= DRAWN else X
        seen = 37 <= f <= 83; box = swing(DOOR(f)[0])
        rounds = (X, 1.0) if 37 <= f < IN else (box, 1.0 if f >= IN else NONE)
        o.append({"src": N, "gun": g, "r": r, "l": (left(f)[0] @ g, left(f)[1]), "magbox": (box, 1.0), "rounds": rounds, "magazine": (X, 1.0) if seen else (np.eye(4), NONE), "gunlock": (shifted((0, 0, -HANDLE(f)[0] * M.TRAVEL * 1e-3)), 1.0)})
    return o


CLIPS = {"Idle1": ("Idle1", None), "Shot": ("Shot", None), "Aim": ("Aim", None), "AimShot": ("AimShot", None), "Daim": ("Daim", None), "Arm": ("Arm", None), "Disarm": ("Disarm", None),
         "IdleE": ("Idle1", lambda f: NONE), "ShotE": ("Shot", lambda f: 1.0 if f < 2 else NONE), "AimShotE": ("AimShot", lambda f: 1.0 if f < 2 else NONE), "DisarmE": ("Disarm", lambda f: NONE)}      # E: the last cartridge is gone


def make(out):
    out = Path(out)
    for ev, (src, rounds) in CLIPS.items(): write(out, ev, src, simple(src, rounds) if rounds else simple(src))
    write(out, "Reload", "Idle1", reload()); return [*CLIPS, "Reload"]


if __name__ == "__main__":
    d = Path(sys.argv[1]); d.mkdir(parents=True, exist_ok=True); print("CLIPS", *make(d))
