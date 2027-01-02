"""carcano_clips.py : hands and clips of carcano.py, copies of the game's #FPVK98 clips under a name of their own, #FPVCarc...
    carcano_clips.py left | fit | way | make      left hand (left.json), right hand (fingers.json), the right hand's way round the stock (way.json), clips into the pack
Changed against the game's:
- both hands lie on our stock; the trigger turns about its pin and the finger goes with it;
- the bolt goes back 92 mm (the game's 77), handle and hand with it; cocking piece and safety (`gunllock01`) slide back and do not turn;
- clip and rounds go into the rifle together and the clip stays there. The game's soldier then takes the empty clip and throws it away: frames 57 to 73 of the reload are taken out, his hand goes from the rounds straight to the bolt (donor());
- the sniper's rifle (CAR_VARIANT=amigues, #FPVCarS...) has the same shot and reload under the names of the scoped Kar 98k (OShot, OReload): its telescope lies beside the action, so the clip goes in as well; hands and way round the stock are shared, the reload is held further forward and left (LOADING);
- the empty case comes out on the bolt's face and is thrown to the right;
- the long rifle M91 (CAR_VARIANT=m91 #FPVCarL..., m91sn #FPVCarT...) has the same movements with its own hands and ways (*_91.json): its handle stands out straight and is turned up from there;
- aimed, the rifle stands at the height of our sights, AHEAD mm further forward, and is tipped by 0.75 degrees: the real sights' line slopes."""
import functools
import json
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.dont_write_bytecode = True
sys.path[:0] = [str(HERE), str(ROOT)]
import config

config.setup_sys_path()
import bolt_hand
import carcano as M
import hand_fit as HF
import hands as HD
import hd2_5ds as h5
import left_grip
import left_hand as LH
import numpy as np
import outline as O
import own_clips as OC
import shapes as SH
import weapon_kit as wk

BASE, NAME = "#FPVK98", {"m38": "#FPVCarc", "amigues": "#FPVCarS", "m91": "#FPVCarL", "m91sn": "#FPVCarT"}[M.VAR]
GAME = config.UNPACKED_MODELS_DIR
ORIG = HERE / "work" / ("clips_sn" if M.SN else "clips")                                                                    # the game's clips that a rifle without a telescope uses, the reload without the thrown clip
EVENTS = ("Arm", "Disarm", "Idle1", "Jammed", "Oaim", "ODaim", "OReload", "OShot") if M.SN else ("Aim", "AimShot", "Arm", "Daim", "Disarm", "Idle1", "Jammed", "Reload", "Shot")
FROM = {"OReload": "Reload", "OShot": "Shot"}
CUT = (57, 74)
F = FI = np.eye(4)
GLB = HERE / "work" / (M.TAG + ".glb")
PULL, AHEAD = 9.0, 100.0                                                                          # degrees the trigger turns; mm the rifle lies further forward when aimed
PIN = M.A(M.PIN_AT)
FILE = lambda n: HERE / (n + ("_91" if M.L else "") + ".json")                                   # the long rifle has its own hands
load = lambda n, d: json.loads(FILE(n).read_text()) if FILE(n).exists() else d
AWAY = {"shot": [(3, 0), (8, 1), (29, 1), (34, 0)], "reload": [(0, 0), (5, 1), (84, 1), (90, 0)]}  # the right hand is off the grip
KNOB_ = {"shot": [(8, 0), (12, 1), (28, 1), (31, 0)], "reload": [(5, 0), (9, 1), (17, 1), (21, 0), (68, 0), (75, 1), (83, 1), (87, 0)]}      # it has the knob
CLIP_ = [(24, 0), (30, 1), (57, 1), (66, 0)]                                                       # it has the clip
SHOTS, LOADS = ("shot", "aimshot", "oshot"), ("reload", "oreload")
for _d in (AWAY, KNOB_):
    _d["aimshot"] = _d["oshot"] = _d["shot"]
    _d["oreload"] = _d["reload"]
ROUND = {q: v for k, v in {**load("way", {}), **(load("way_sn", {}) if M.SN else {})}.items() for q in {"shot": ("shot", "oshot"), "reload": ("reload", "oreload")}.get(k, (k,))}


def ease(f, k):
    t = float(np.interp(f, *zip(*k)))
    return t * t * (3 - 2 * t)


def donor():
    """work/clips: everything between the frames CUT of the reload becomes one smooth movement."""
    ORIG.mkdir(parents=True, exist_ok=True)
    for ev in {*EVENTS, "Aim", "AimShot", "Daim"}:
        for x in (".4ds", ".5DS"):
            shutil.copyfile(wk._find_ci(GAME, BASE + FROM.get(ev, ev) + x), ORIG / (BASE + ev + x))
    p = ORIG / (BASE + ("OReload" if M.SN else "Reload") + ".5DS")
    a = h5.load(str(p))
    a0, a1 = CUT
    objs = []
    for o in a["objects"]:
        ks = OC.keys_of(a, o)
        for k, v in ks.items():
            u, w = OC.key_at(v, a0), OC.key_at(v, a1)
            if k == "rot" and u @ w < 0:
                w = -w
            mid = []
            for f in range(a0, a1 + 1):
                t = ease(f, [(a0, 0), (a1, 1)])
                q = u * (1 - t) + w * t
                mid.append((f, tuple(float(e) for e in (q / np.linalg.norm(q) if k == "rot" else q))))
            ks[k] = [q for q in v if q[0] < a0] + mid + [q for q in v if q[0] > a1]
        objs.append((o["name"], ks))
    p.write_bytes(OC.build(a["frames"], objs, a["raw"][6:14]))


if not (ORIG / (BASE + ("OShot" if M.SN else "Shot") + ".5DS")).exists():
    donor()
config.UNPACKED_MODELS_DIR = ORIG                                                                 # hand_fit reads the clips there

# ---- right hand
SKIP = ("lens", "inner", "case", "bullet", "case_stack", "bullet_stack", "clip", "screw", "bolt_catch")
LO, HI = (-46.0 if M.SN else -30.0, -62.0, -390.0), (30.0, 126.0 if M.SN else 78.0, -150.0)


@functools.lru_cache(None)
def spec():
    solids = HF.from_mesh(GLB, SKIP + ("trigger", "handle"), LO, HI)
    p = np.array(O.smooth(M.GUARD, 1))
    g = np.gradient(p, axis=0)
    n = np.stack([-g[:, 1], g[:, 0]], -1) / np.linalg.norm(g, axis=1)[:, None]
    band = np.vstack([p + n * 1.9, (p - n * 1.9)[::-1]])
    trig = np.array(SH.simp(O.soft(M.TRIG, .5, 2, 2), .2))
    return HF.Spec(BASE, solids, trig, PIN, PULL, touch_y=M.A((1240, 642))[1], thumb=(-17.5, 36.0, -302.0), wrap=13.0, thumb_down=(.0, .60), half=3.5, flip=F, guard=(band, 9.7), lo=LO, hi=HI,
                   starts=((8, -4, 0), (8, -10, 2), (10, -14, 4), (6, -8, 6), (8, -12, -4), (12, -6, 4)))


# ---- left hand
FLO, FHI = (-34.0, -14.0, 20.0), (34.0, 86.0, 240.0)


@functools.lru_cache(None)
def fore_():
    return HF.from_mesh(GLB, SKIP, FLO, FHI)


def fore(q):
    return fore_()(q)


HOLDS = load("holds", {"fore": {}})


def held():
    rest = wk.rel_pose(BASE + "Idle1", 0, models_dir=ORIG)[0]["magazine"] @ F
    g = {k: {a: tuple(b) if isinstance(b, list) else b for a, b in v.items()} for k, v in HOLDS.items() if k == "fore"}
    return LH.Held(BASE, str(ORIG), F, rest, grips={"fore": LH.Grip(fore, fore, **g["fore"])}, holds={"Idle1": {"fore": [0]}}, pin=True)


def weights(ev, f):
    if ev == "Disarm":
        return {"fore": ease(f, [(1, 1), (12, 0)])}
    if ev == "Arm":
        return {"fore": ease(f, [(38, 0), (54, 1)])}
    return {"fore": 1.0}


# ---- where our moving parts are
_r = wk.rel_pose(BASE + "Idle1", 0, models_dir=ORIG)[0]
norm = lambda m: m[:3, :3] / np.linalg.norm(m[:3, :3], axis=1)[:, None]
quat = lambda r: np.array(wk.quat(r), float)
G = lambda p: np.array(p, float) * 1e-3


def place(p):
    m = np.eye(4)
    m[3, :3] = G(p)
    return m


SEAT = np.array([0.0, M.TOP, M.ZR + 27.0])                                                        # pivot of clip, rounds and empty case
BLOCK = ("ammo", "nabojnice", "kulka", "ramecek")
REST = {"gunlock": place((0, M.AX, _r["gunlock"][3, 2] * 1e3)), "gunllock01": place((0, M.AX, _r["gunllock01"][3, 2] * 1e3)), "cock": place((0, PIN[1], PIN[0])), **{k: place(SEAT) for k in BLOCK}}
BUTT = np.array([0.0, -20.0, -440.0])                                                             # hidden inside the butt
GTOP = np.array([0.0, 48.9, -138.4])                                                              # the same point of the game's uppermost round
GAME_TRAVEL = 77.0


@functools.lru_cache(None)
def bolt_at(ev, f):
    """How far our bolt is back at that frame (mm) and how far it is turned (radians): the game's timing, our way."""
    g = wk.rel_pose(BASE + ev, f, models_dir=ORIG)[0]["gunlock"]
    b = max(0.0, float(_r["gunlock"][3, 2] - g[3, 2]) * 1e3) * M.TRAVEL / GAME_TRAVEL
    a = float(np.arctan2(g[0, 1], g[0, 0])) / np.radians(88.0) * np.radians(M.OPEN)
    return min(b, M.TRAVEL), min(max(a, 0.0), np.radians(M.OPEN))


def knob_at(ev, f):
    b, a = bolt_at(ev, f)
    x, y = M.KNOB[0], M.KNOB[1] - M.AX
    return np.array([x * np.cos(a) - y * np.sin(a), M.AX + x * np.sin(a) + y * np.cos(a), M.KNOB[2] - b])


def lathe(a):
    c, s = np.cos(a), np.sin(a)
    return np.array([[c, s, 0], [-s, c, 0], [0, 0, 1.0]])


def events():
    for ev in EVENTS:
        yield ev, ev.lower(), wk.rel_pose(BASE + ev, 0, models_dir=ORIG)[2]


SIGN = 1 if (np.array([0, -1.0, 0]) @ OC.turn((.1, 0, 0)))[2] < 0 else -1                         # the trigger's tip goes back
PULLED = [(0, 0), (1, 1), (3, 1), (7, 0)]


def tracks():
    t = {}
    for ev, k, n in events():
        fr = range(n + 1)
        B = [bolt_at(ev, f) if k in AWAY else (0.0, 0.0) for f in fr]
        t[ev, "gunlock", "pos"] = [(f, REST["gunlock"][3, :3] - [0, 0, b * 1e-3]) for f, (b, _) in enumerate(B)]
        t[ev, "gunlock", "rot"] = list(enumerate(OC.steady(quat(lathe(a)) for _, a in B)))
        t[ev, "gunllock01", "pos"] = [(f, REST["gunllock01"][3, :3] - [0, 0, b * 1e-3]) for f, (b, _) in enumerate(B)]
        t[ev, "gunllock01", "rot"] = [(0, quat(np.eye(3))), (n, quat(np.eye(3)))]
        a = [PULL * float(np.interp(f, *zip(*PULLED))) if k in SHOTS else 0.0 for f in fr]
        t[ev, "cock", "rot"] = [(f, quat(OC.turn((SIGN * np.radians(v), 0, 0)))) for f, v in enumerate(a)]
        rel = [wk.rel_pose(BASE + ev, f, models_dir=ORIG)[0] for f in fr] if k in SHOTS + LOADS else None
        for part in BLOCK:
            p, r = [], []
            for f in fr:
                q, w = SEAT, np.eye(3)
                if k in LOADS and 5 <= f < 52:
                    if f < 28:                                                                    # nothing in the rifle until the hand brings the new clip
                        q = BUTT
                    else:
                        d = (rel[f]["ammo"][3, :3] - _r["ammo"][3, :3]) * 1e3
                        q, w = SEAT + d if f < 50 else SEAT + np.maximum(d, 0), norm(_r["ammo"]).T @ norm(rel[f]["ammo"])
                elif k in SHOTS and part in ("nabojnice", "kulka") and 12 <= f <= 23:
                    q = BUTT
                    if part == "nabojnice" and f <= 18:                                             # the empty case on the bolt's face
                        q = np.array([0.0, M.AX, M.FACE + 27.4 - B[f][0]])
                    elif part == "nabojnice" and f <= 22:                                           # thrown out to the right
                        q = np.array([0.0, M.AX, M.FACE + 27.4 - M.TRAVEL]) + [(30, 26, 6), (92, 66, 4), (160, 64, 0), (226, 20, 0)][f - 19]
                        w = OC.turn(np.radians([20.0, 50.0, -30.0]) * (f - 18))
                p.append((f, G(q)))
                r.append(quat(w))
            t[ev, part, "pos"], t[ev, part, "rot"] = p, list(enumerate(OC.steady(r)))
    return t


# ---- the hand on the knob
@functools.lru_cache(None)
def to_knob(ev):
    """For each frame: how the game's hand must move (mm) for its nearest skin to lie on our knob."""
    v, _, _, par, inv, vj, names, _ = HD.load(HF.HANDS)
    low = [n.lower() for n in names]
    w = np.array(["" if j == 0 else low[j - 1] for j in vj[:, 0]])
    R = np.nonzero(np.char.find(w, " r finger") >= 0)[0]
    j, wt, P = vj[R, 0], vj[R, 1] / 256.0, np.c_[v[R, :3], np.ones(len(R))]
    o = []
    for f in range(wk.rel_pose(BASE + ev, 0, models_dir=ORIG)[2] + 1):
        if not ease(f, KNOB_[ev.lower()]):
            o.append(np.zeros(3))
            continue
        N = wk.pose_clip(BASE + ev, f, models_dir=ORIG)[0]
        I = np.linalg.inv(N["fpv_weapon"])
        q = {a.lower(): N[a] @ I for a in N}
        A = np.array([np.eye(4)] + [inv[i] @ q[a] for i, a in enumerate(low)])
        s = np.einsum("ni,nij->nj", P, A[j] * (1 - wt)[:, None, None] + A[np.r_[0, par][j]] * wt[:, None, None])[:, :3] * 1e3
        d = knob_at(ev, f) - s
        m = d[np.argsort(np.linalg.norm(d, axis=1))[:25]].mean(0)
        o.append(m * max(0.0, 1 - 10.0 / max(np.linalg.norm(m), 1e-6)))
    o = np.array(o)
    return np.array([o[max(0, i - 1):i + 2].mean(0) if np.any(o[i]) else o[i] for i in range(len(o))])


def free(ev, f):
    """(how far the right hand is off the grip, where it goes instead of where the game's goes)."""
    k = ev.lower()
    if k not in AWAY:
        return 0.0, np.zeros(3)
    t = max(ease(f, AWAY[k]), 1e-3)
    o = to_knob(ev)[f] * ease(f, KNOB_[k])
    if k in LOADS:
        o = o + (SEAT - GTOP + np.array(HOLDS.get("clip", (0, 0, 0)))) * ease(f, CLIP_)
    if k in ROUND:
        o = o + np.array(ROUND[k][f]) / t
    return t, o * 1e-3


# ---- aiming: eye behind our sights, their sloping line made level
_n = {e: wk.rel_pose(BASE + e, 0, models_dir=ORIG)[2] for e in ("Aim", "Daim")}
_a = wk.pose_clip(BASE + "AimShot", 0, models_dir=ORIG)[0]["fpv_weapon"]
EYE_Z = float((np.array([0, 0, 0, 1.0]) @ np.linalg.inv(_a))[2]) * 1e3 - AHEAD                     # the eye on the gun (mm)
_d = np.array([0, M.FRONT - M.REAR, M.ZP - M.ZN]) @ norm(_a)
_d /= np.linalg.norm(_d)
LEVEL = np.cross(_d, [0, 0, 1.0])
LEVEL = LEVEL / max(np.linalg.norm(LEVEL), 1e-9) * np.arcsin(min(np.linalg.norm(LEVEL), 1.0))
if (_d @ OC.turn(LEVEL))[2] < (_d @ OC.turn(-LEVEL))[2]:
    LEVEL = -LEVEL
AIMED = -(np.array([0, M.SIGHT_AT(EYE_Z), EYE_Z]) * 1e-3) @ norm(_a) @ OC.turn(LEVEL) - _a[3, :3]


def aimed(ev, f):
    """0 to 1: how far the rifle is at the eye."""
    t = min(max({"Aim": f / _n["Aim"], "AimShot": 1.0, "Daim": 1 - f / _n["Daim"]}.get(ev, 0.0), 0.0), 1.0)
    return t * t * (3 - 2 * t)


LOADING = np.array([-.050, -.012, .070]) if M.SN else np.zeros(3)                                # metres, the eye's axes: else the eyepiece hides the clip


def tilt(ev, f):
    t = aimed(ev, f)
    return None if not t else (LEVEL * t, wk.pose_clip(BASE + ev, f, models_dir=ORIG)[0]["fpv_weapon"][3, :3] + AIMED * t)


def make(out):
    left = {}
    if FILE("left").exists():
        m = LH.Moves(held(), FILE("left"), weights)
        m.clear(("Arm", "Disarm", "Oaim", "ODaim") if M.SN else ("Arm", "Disarm"), cache=HERE / "work" / ("detours_%s.json" % M.TAG), after=(FILE("left"), __file__))
        left = dict(left=m.left, left_bend=m.bend)
    pull = [(0, .6), (1, 1), (3, 1), (7, 0)]
    fj = FILE("fingers")
    raw = Path(out).name.startswith("noway")                                                      # for right_way.py: under the game's name
    tmp = HERE / "work" / (("made_raw" if raw else "made") + ("_91" if M.L else "") + ("_sn" if M.SN else ""))
    shutil.rmtree(tmp, ignore_errors=True)
    tmp.mkdir(parents=True)
    done = OC.make(tmp, BASE, {"cock": REST["cock"][3, :3]}, pull=(None, 1.0, 1), squeeze={e: pull for e in ("Shot", "AimShot", "OShot") if e in EVENTS}, fingers=fj if fj.exists() else None, flip=F, grip=(0, .002, -.290), firm=True, still=2.5,
                   free=free, tracks=tracks(), shift=lambda ev, f: AIMED * aimed(ev, f) + (LOADING * ease(f, [(4, 0), (14, 1), (74, 1), (88, 0)]) if ev.lower() in LOADS else 0.0), tilt=tilt, src=ORIG, **left)
    for f in tmp.iterdir():
        if not raw and f.stem[len(BASE):] not in EVENTS:                                          # Aim, AimShot, Daim: only measured, the sniper's rifle does not use them
            continue
        shutil.copyfile(f, Path(out) / ((BASE if raw else NAME) + f.name[len(BASE):]))
    if not raw:
        left_grip.closed(out, NAME, FILE("grip"))                                                 # the left hand closed round the fore-end
        bolt_hand.closed(out, NAME, FILE("bolt"))                                                 # the right one on the handle's ball as the Kar 98k's, which came through its back
    return done


if __name__ == "__main__":
    if "donor" in sys.argv:
        donor()
    if "left" in sys.argv:
        LH.fit(held, FILE("left"))
    if "fit" in sys.argv:
        HF.fit(spec, FILE("fingers"))
    if "way" in sys.argv:
        import right_way
        right_way.find("carcano_clips", ("OShot", "OReload") if M.SN else ("Shot", "AimShot", "Reload"), FILE("way_sn" if M.SN else "way"), HERE / "work" / ("noway" + ("_91" if M.L else "") + ("_sn" if M.SN else "")))
    if "make" in sys.argv:
        print(*make(config.BUILD_PACK_DIR / "Models"))
