"""m3_clips.py : hands and clips of m3.py, set #FPVM3GG, made from the game's PPS-43's with our PPS-43's right hand (tools/guns/pps43/work/clips_grip), as for the MAS-38 (tools/guns/french/mas38_clips.py).
    m3_clips.py donor | left | fit | way | make      the clips with our magazine's way (work/clips_m3), left hand (left_m3.json), right hand (fingers_m3.json, started from our PPS-43's), its way (way_m3.json), clips into the pack
The magazine goes straight down out of its housing; the left hand holds it below the housing, in every clip.
The crank (`safe`) lies at the front; the right hand turns it M.SWING degrees over the top to the rear, the bolt (`gunlock`) goes back with it and stays, the crank springs back to the front. Firing, only the bolt moves."""
import functools
import json
import os
import shutil
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1"); os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
GUN = lambda n: next(p for p in (HERE.parent / n, HERE.parents[1] / "base_game" / n) if p.exists())      # another gun's folder
sys.dont_write_bytecode = True
sys.path[:0] = [str(HERE), str(ROOT)]
sys.path += [str(GUN("japan")), str(GUN("french"))]
import config

config.setup_sys_path()
import borrow as B
import hand_fit as HF
import handfit
import hands as HD
import left_hand as LH
import m3 as M
import numpy as np
import outline as O
import own_clips as OC
import shapes as SH
import weapon_kit as wk

GAME = BASE = "#FPVPps43"
NAME = "#FPVM3GG"
STOCK = config.UNPACKED_MODELS_DIR
CLIPS = HERE / "work" / "clips_m3"
F = np.diag([-1.0, 1.0, -1.0, 1.0])
F[3, 0] = M.XC
FI = np.linalg.inv(F)
PULL = 8.0
FJ, LJ, WJ = HERE / "fingers_m3.json", HERE / "left_m3.json", HERE / "way_m3.json"
GLB = HERE / "work" / "m3.glb"


def ease(f, k):
    t = float(np.interp(f, *zip(*k)))
    return t * t * (3 - 2 * t)


# ---- the magazine's way
MID = np.array([0, M.Y(620), M.Z(1126)])                                   # its middle, ours (mm)
DOWN = np.array([0, -1.0, 0.0])                   # along it, out of the gun


def donor():
    """work/clips_m3: our PPS-43's clips; the magazine leaves along its own line, then follows the game's, turning about its middle."""
    src = GUN("pps43") / "work" / "clips_grip"
    if not src.exists():                                                  # its script makes them when it starts
        import subprocess
        subprocess.run([sys.executable, str(GUN("pps43") / "pps43_clips.py")], check=True)
    CLIPS.mkdir(parents=True, exist_ok=True)
    c, way = (np.r_[MID * 1e-3, 1] @ FI)[:3], DOWN @ FI[:3, :3]
    rest = wk.rel_pose(BASE + "Idle1", 0, models_dir=src)[0]["magazine"][3, :3]
    t_ = {}
    for p in sorted(src.glob("*.5DS")):
        ev = p.name[len(BASE):-4]
        pos, rot = [], []
        for f in range(wk.rel_pose(BASE + ev, 0, models_dir=src)[2] + 1):
            r, w, _ = wk.rel_pose(BASE + ev, f, models_dir=src)
            g, d = {k.lower(): v for k, v in w.items()}["fpv_weapon"], r["magazine"][3, :3] - rest
            n = np.linalg.norm(d)
            u = 1 - OC.ease(n, .070, .150)                                # 0: still in its housing, 1: free
            q0, q1 = np.array(wk.quat(np.eye(3)), float), np.array(wk.quat(r["magazine"][:3, :3]), float)
            q = q0 * (1 - u) + (q1 if q0 @ q1 >= 0 else -q1) * u
            Rm = OC.mat(q / np.linalg.norm(q))
            v = way * (n if n > .004 else 0) * (1 - u) + d * u if ev.startswith("Rel") else d * 0
            x = (rest - c) @ Rm + c + v                                   # the frame's origin, so that the middle goes by v and nothing else
            pos.append((f, (np.r_[x, 1.0] @ g)[:3]))
            rot.append(np.array(wk.quat(Rm @ (g[:3, :3] / np.linalg.norm(g[:3, :3], axis=1)[:, None])), float))
        t_[ev, "magazine", "pos"], t_[ev, "magazine", "rot"] = pos, list(enumerate(OC.steady(rot)))
    OC.make(CLIPS, BASE, {}, flip=F, tracks=t_, src=src)


if not (CLIPS / (BASE + "Reload.5DS")).exists() or "donor" in sys.argv:
    donor()
config.UNPACKED_MODELS_DIR = CLIPS                                       # hand_fit reads the clips there
EVENTS = [(p.name[len(BASE):-4], wk.rel_pose(BASE + p.name[len(BASE):-4], 0, models_dir=CLIPS)[2]) for p in sorted(CLIPS.glob("*.5DS"))]

# ---- right hand
LO, HI = (-30.0, -114.0, -140.0), (34.0, 46.0, 16.0)
SKIP = ("trigger", "inner", "mag", "case", "bullet", "bolt", "crank", "stock", "cover", "felt", "loop", "oiler", "pin")


@functools.lru_cache(None)
def spec():
    solids = HF.from_mesh(GLB, SKIP, LO, HI)
    p = np.array([M.R(q) for q in M.GUARD])
    p = np.array(SH.simp([tuple(v) for v in p], .1))
    g = np.gradient(p, axis=0)
    n = np.stack([-g[:, 1], g[:, 0]], -1) / np.linalg.norm(g, axis=1)[:, None]
    return HF.Spec(BASE, solids, np.array(SH.simp(O.soft(M.TRIG, 1.0, 3, 2), .2)), M.PIN, PULL, shot=0, half=4.6, flip=F, guard=(np.vstack([p + n * 1.1, (p - n * 1.1)[::-1]]), 5.4), touch_y=M.Y(422), thumb_x=-(M.GW + 6.5), wrap=M.GW, lo=LO, hi=HI, thumb_down=(.10, .55))


# ---- left hand on the magazine
MAGP = np.array([M.R(q) for q in ((1066, 235), (1066, 1008), (1185, 1008), (1185, 235))])
MLO, MHI = (-46.0, -150.0, 60.0), (46.0, 40.0, 225.0)
FLO, FHI = MLO, MHI


@functools.lru_cache(None)
def _mesh():
    return HF.from_mesh(GLB, ("mag", "case", "bullet", "inner", "bolt", "stock", "cover", "felt"), MLO, MHI)


mag = lambda q: HF.plate(MAGP, q, -M.MW - .3, M.MW + .3, 1.4)
gun = lambda q: np.where(((q > np.array(MLO) + 1) & (q < np.array(MHI) - 2)).all(1), _mesh()(q), 12.0)
body = under = gun                                                       # for the check


def _left(q):
    """A finished left hand of ours on a magazine from below, laid on this one: (cost ...), name, turns."""
    n, base, ev, fr, FF, yaw, pitch, roll = q
    w = LH.skin_of()[1]
    pack = config.BUILD_PACK_DIR / "Models"
    h = B.hand(base, FF, ev, fr)
    c = h["bip01 l finger2"][3, :3]
    h = B.moved(h, B.turn((pitch, yaw, roll), c))
    s = LH.skin(h)
    m = np.mean([s[w == "bip01 l finger" + k].mean(0) for k in ("12", "22", "32", "42", "01")], 0)
    solid = lambda u: np.minimum(mag(u), gun(u))

    def cost(p):
        r = B.score(p, solid, w)
        return (r[0] + .5 * max(abs(v) for v in r[3]), *r[1:])

    best = None
    for y in (530, 555, 580, 610):
        for x in range(-9, 10, 6):
            for z in range(-14, 15, 7):
                v = np.array([x - m[0], M.Y(y) - m[1], M.Z(1126) + z - m[2]])
                k = cost(s + v)
                if best is None or k[0] < best[0][0]:
                    best = (k, v)
    k, v = best
    for st in (3.0, 1.5, 1.0):
        k, v = min(((cost(s + v + np.array(d) * st), v + np.array(d) * st) for d in [(a, b, c_) for a in (-1, 0, 1) for b in (-1, 0, 1) for c_ in (-1, 0, 1)]), key=lambda e: e[0][0])
    return k, n, (yaw, pitch, roll), {b: x.round(7).tolist() for b, x in B.moved(h, B.shift(v * 1e-3)).items() if " l " in b}


def left_hand():
    T = np.eye(4)
    FP = np.diag([-1.0, 1, -1, 1])
    D = [("pps", "#FPVPps43", "Idle1", 0, FP), ("sten", "#FPVSten", "Idle1", 0, FP), ("thom", "#FPVThom", "Rel", 44, T), ("mp40", "#FPVMp40", "Idle1", 0, FP), ("ber", "#FPVBer38", "Reload", 20, T)]
    have = {p.name.lower() for p in (config.BUILD_PACK_DIR / "Models").iterdir()}
    D = [d for d in D if (d[1] + d[2] + ".5ds").lower() in have]
    print("donors", [d[0] for d in D])
    with ProcessPoolExecutor(6) as ex:
        R = sorted(ex.map(_left, [(*d, y, p, r) for d in D for y in (-15, 0, 15) for p in (0, 9) for r in (0,)]), key=lambda r: r[0][0])
    for r in R[:6]:
        print(r[1], r[2], np.round(r[0][0], 1), r[0][1:])
    LJ.write_text(json.dumps({"mag": R[0][3]}))


def held():
    rest = wk.rel_pose(BASE + "Idle1", 0, models_dir=CLIPS)[0]["magazine"] @ F
    return LH.Held(BASE, str(CLIPS), F, rest, grips={"mag": LH.Grip(mag, gun, moves=True)}, holds={"Idle1": {"mag": [0]}}, pin=True)


def weights(ev, f):
    return {"mag": {"Arm": lambda: ease(f, [(16, 0), (30, 1)]), "Disarm": lambda: ease(f, [(1, 1), (10, 0)])}.get(ev, lambda: 1.0)()}


def moves():
    L = {k: {b: np.array(v) for b, v in h.items()} for k, h in json.loads(LJ.read_text()).items()}
    p = HERE / "work" / "left_none.json"
    p.write_text("{}")
    m = LH.Moves(held(), p, weights)
    m.T = {g: (h["bip01 l hand"], {j: (h["bip01 l finger" + j] @ np.linalg.inv(h["bip01 l " + LH.UP(j)]))[:3, :3] for j in LH.ALLJ}) for g, h in L.items()}
    return m


# ---- bolt, cocking plate, cocking hand. 1 = at the rear
COCK = {"Reload": [(44, 0), (48, 1), (57, 1), (64, 0)], "Arm": [(31, 0), (36, 1), (50, 1), (60, 0)]}      # the right hand is off the grip
AWAY = {k.lower(): v for k, v in COCK.items()}
KNOB_ = {"reload": [(45, 0), (48, 1), (56, 1), (59, 0)], "arm": [(32, 0), (36, 1), (44, 1), (48, 0)]}     # it has the knob
TURN = {"Reload": [(0, 0), (50, 0), (54, 1), (57, 1), (59, 0)], "Arm": [(0, 0), (36, 0), (40, 1), (45, 1), (47, 0)]}     # the crank: 1 = at the rear
BOLT = {"Reload": [(0, 0), (50, 0), (54, 1)], "Arm": [(0, 0), (36, 0), (40, 1)]}
FIRE = {0: 1.0, 1: .45, 2: 0.0, 3: .55}
SHOTS = ("Shot", "AimSh")
turn_at = lambda ev, f: float(np.interp(f, *zip(*TURN[ev]))) if ev in TURN else 0.0
bolt_at = lambda ev, f: float(np.interp(f, *zip(*BOLT[ev]))) if ev in BOLT else FIRE.get(f, 1.0) if ev in SHOTS else 1.0
ROUND = json.loads(WJ.read_text()) if WJ.exists() else {}
R0 = wk.rel_pose(BASE + "Idle1", 0, models_dir=CLIPS)[0]
at_ = lambda p: np.array([[1.0, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [*p, 1]])
AXIS = np.array([0, M.CRANK[1], M.CRANK[0]])                             # the crank's axis runs across the gun here
REST = {"gunlock": at_(R0["gunlock"][3, :3]), "safe": at_((np.r_[AXIS * 1e-3, 1] @ FI)[:3])}


def swung(t):
    """Turned to the rear by the share t, over the top: rows, our axes."""
    a = np.radians(M.SWING * t); c, s = np.cos(a), np.sin(a)
    return np.array([[1.0, 0, 0], [0, c, -s], [0, s, c]])


LINE = M.BACK @ FI[:3, :3]                                                # to the rear, the clip's axes
GK0 = np.array([31.0, 15.0, 118.0])                                       # the game's handle, closed (mm, our axes): its hand goes for it


def tracks():
    t = {}
    f3 = F[:3, :3]
    for ev, n in EVENTS:
        t[ev, "gunlock", "pos"] = [(f, REST["gunlock"][3, :3] - LINE * (1 - bolt_at(ev, f)) * M.TRAVEL * 1e-3) for f in range(n + 1)]      # drawn at the rear
        t[ev, "gunlock", "rot"] = [(0, np.array(wk.quat(np.eye(3)), float))]
        t[ev, "safe", "pos"] = [(0, REST["safe"][3, :3])]
        t[ev, "safe", "rot"] = [(f, np.array(wk.quat(f3 @ swung(turn_at(ev, f)) @ f3), float)) for f in (range(n + 1) if ev in TURN else (0,))]
    return t


@functools.lru_cache(None)
def to_knob(ev):
    """For each frame: how the game's right hand must move (mm, our axes) for the skin that has the game's handle to lie on our knob."""
    v, _, _, par, inv, vj, names, _ = HD.load(HF.HANDS)
    low = [n.lower() for n in names]
    w = np.array(["" if j == 0 else low[j - 1] for j in vj[:, 0]])
    R = np.nonzero(np.char.find(w, " r finger") >= 0)[0]
    j, wt, P = vj[R, 0], vj[R, 1] / 256.0, np.c_[v[R, :3], np.ones(len(R))]
    S, G = [], []
    for f in range(wk.rel_pose(BASE + ev, 0, models_dir=CLIPS)[2] + 1):
        N = wk.pose_clip(BASE + ev, f, models_dir=CLIPS)[0]
        I = np.linalg.inv(N["fpv_weapon"]) @ F
        q = {a.lower(): N[a] @ I for a in N}
        A = np.array([np.eye(4)] + [inv[i] @ q[a] for i, a in enumerate(low)])
        S.append(np.einsum("ni,nij->nj", P, A[j] * (1 - wt)[:, None, None] + A[np.r_[0, par][j]] * wt[:, None, None])[:, :3] * 1e3)
        G.append((N["gunlock"] @ I)[3, :3] * 1e3)
    k = KNOB_[ev.lower()]
    lead = k[1][0]                                                        # that skin is chosen once, when the hand has just closed round the game's handle
    g = G[lead] + (GK0 - [15.0, 15.0, 118.0])
    i = np.argsort(np.linalg.norm(S[lead] - g, axis=1))[:25]
    o = []
    for f, s in enumerate(S):
        u = min(max(f, k[1][0]), k[2][0])
        want = AXIS + (M.KNOB - AXIS) @ swung(turn_at(ev, u))
        o.append(want + GRAB - S[u][i].mean(0))
    return np.array(o)


GRAB = np.array([6.0, 0.0, -6.0])


def free(ev, f):
    if ev not in COCK:
        return 0.0, np.zeros(3)
    t = max(ease(f, COCK[ev]), 1e-3)
    o = to_knob(ev)[f] * ease(f, KNOB_[ev.lower()])
    if ev.lower() in ROUND:
        o = o + np.array(ROUND[ev.lower()][f]) / t
    return t, o * 1e-3 @ FI[:3, :3]


# ---- aiming: gun and arms turned together until our line of sight is the eye's
norm = lambda a: a[:3, :3] / np.linalg.norm(a[:3, :3], axis=1)[:, None]
EYE_Z = M._r[0] - float(os.environ.get("M3_EYE", 215))                   # the eye on the gun when it is aimed (mm)
_n = {e: wk.rel_pose(BASE + e, 0, models_dir=CLIPS)[2] for e in ("Aim", "Daim")}
_a = np.array(wk.pose_clip(BASE + "Aim", _n["Aim"], models_dir=CLIPS)[0]["fpv_weapon"])
_v = np.array([0, M.line(100.0) - M.line(0.0), 100.0]); _v = _v / np.linalg.norm(_v)
_d = _v @ FI[:3, :3] @ norm(_a)
LEVEL = np.cross(_d, [0, 0, 1.0])
LEVEL = LEVEL / max(np.linalg.norm(LEVEL), 1e-9) * np.arcsin(min(np.linalg.norm(LEVEL), 1.0))
if (_d @ OC.turn(LEVEL))[2] < (_d @ OC.turn(-LEVEL))[2]:
    LEVEL = -LEVEL
AIMED = -(np.r_[np.array([M.OFF(0), M.line(EYE_Z), EYE_Z]) * 1e-3, 1] @ FI)[:3] @ norm(_a) @ OC.turn(LEVEL) - _a[3, :3]


def aimed(ev, f):
    t = min(max({"Aim": f / _n["Aim"], "AimSh": 1.0, "Daim": 1 - f / _n["Daim"]}.get(ev, 0.0), 0.0), 1.0)
    return t * t * (3 - 2 * t)


def tilt(ev, f):
    t = aimed(ev, f)
    return None if not t else (LEVEL * t, wk.pose_clip(BASE + ev, f, models_dir=CLIPS)[0]["fpv_weapon"][3, :3] + AIMED * t)


def make(out):
    m = moves()
    m.clear(("Arm", "Disarm", "Reload"), cache=HERE / "work" / "detours_m3.json", after=(LJ, HERE / "m3.py", __file__))
    raw = Path(out).name.startswith("noway")
    tmp = HERE / "work" / ("made_m3_raw" if raw else "made_m3")
    shutil.rmtree(tmp, ignore_errors=True)
    tmp.mkdir(parents=True)
    pull = [(0, 1), (3, 1), (7, 0)]
    done = OC.make(tmp, BASE, {"cock": (M.XC, M.PIN[1] * 1e-3, -M.PIN[0] * 1e-3)}, pull=(PULL, 1.0, -1), squeeze={e: pull for e in SHOTS}, left=m.left, left_bend=m.bend, fingers=FJ, flip=F,
                   grip=(0, M.Y(500) * 1e-3, M.Z(395) * 1e-3), firm=True, free=free, tracks=tracks(), shift=lambda ev, f: AIMED * aimed(ev, f), tilt=tilt, src=CLIPS)
    for f in tmp.iterdir():
        shutil.copy2(f, Path(out) / ((BASE if raw else NAME) + f.name[len(BASE):]))
    return done


if __name__ == "__main__":
    if "left" in sys.argv:
        left_hand()
    if "fit" in sys.argv:
        Z = GUN("pps43") / "fingers.json"
        handfit.fit(spec, GLB, FJ, [(Z, d, st) for d, st in (((0, 0, 0), 0), ((0, -5, 3), 0), ((0, 4, 5), .1), ((0, 0, -6), .1), ((1, 5, -3), 0), ((-1, -4, -5), 0))])
    if "way" in sys.argv:
        import right_way
        right_way.find("m3_clips", ("Reload", "Arm"), WJ, HERE / "work" / "noway_m3")
    if "make" in sys.argv:
        print(NAME, *make(config.BUILD_PACK_DIR / "Models"), "aimed: moved", (AIMED * 1e3).round(1), "turned", np.degrees(LEVEL).round(2))
