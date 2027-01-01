"""arisaka_clips.py : hands and clips of arisaka.py (items 12 and 16), under the game's names #FPVArisaka... Both rifles share the hold; the plain one fires and loads with Shot, AimShot, Reload, the Type 97 with OShot, OReload (AR_VARIANT=t97 for its `way`).
    arisaka_clips.py left | fit | way | make      left hand (left.json), right hand (fingers.json), the right hand's way round the stock (way.json, both variants), clips into the pack
Changed against the game's:
- both hands lie on our stock; the trigger turns about its pin and the finger goes with it;
- the bolt goes back 102 mm (the game's 139 to 143: it would hit the eye), its handle turns up 68.5 degrees; the hand is drawn to our knob, the bent one of the Type 97 too;
- sleeve, safety knob and extractor slide with the bolt without turning: the part `kulka`; all five rounds are `ammo`;
- the clip stands before the bridge, its rounds go down into the magazine, the empty clip flies off; else it is hidden in the butt; the empty case (`nabojnice`) comes out on the bolt's face;
- aimed, the rifle stands at the height of our sights, level, M.AHEAD mm further forward."""
import functools
import json
import os
import shutil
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
import left_grip
import left_hand as LH
import numpy as np
import outline as O
import own_clips as OC
import shapes as SH
import arisaka as M
import weapon_kit as wk

BASE = NAME = "#FPVArisaka"
ORIG = config.UNPACKED_MODELS_DIR
F = np.diag([-1.0, 1, -1, 1])                                                                     # from the clips' gun axes to the script's (metres): turned half round
FI = np.linalg.inv(F)
GLB = HERE / "work" / "ar_t38.glb"
PULL = 9.0
PIN = M.A4((1336, 452))
FILE = lambda n: HERE / (n + ".json")
load = lambda n, d: json.loads(FILE(n).read_text()) if FILE(n).exists() else d
AWAY = {"shot": [(13, 0), (18, 1), (40, 1), (45, 0)], "reload": [(0, 0), (4, 1), (75, 1), (80, 0)]}                                                  # the right hand is off the grip
KNOB_ = {"shot": [(19, 0), (22, 1), (39, 1), (43, 0)], "reload": [(5, 0), (8, 1), (16, 1), (18, 0), (60, 0), (64, 1), (71, 1), (75, 0)]}             # it has the knob
CLIP_ = [(24, 0), (27, 1), (52, 1), (57, 0)]                                                                                                          # it brings the clip
BACK = {"shot": [(25, 0), (26, .17), (27, .5), (28, 1), (34, 1), (35, .93), (36, .8), (37, .6), (38, .33), (39, 0)], "reload": [(12, 0), (13, .2), (14, .4), (15, .67), (16, 1), (64, 1), (65, .85), (66, .53), (67, .29), (68, .02), (69, 0)]}
TURN = {"shot": [(21, 0), (22, .55), (23, .85), (24, 1), (39, 1), (40, .45), (41, 0)], "reload": [(8, 0), (9, .38), (10, .56), (11, .76), (12, 1), (70, 1), (71, .82), (72, .38), (73, 0)]}
SHOTS, LOADS = ("shot", "aimshot", "oshot"), ("reload", "oreload")
for _d in (AWAY, KNOB_, BACK, TURN):
    _d["aimshot"] = _d["oshot"] = _d["shot"]
    _d["oreload"] = _d["reload"]
ROUND = load("way", {})


def ease(f, k):
    t = float(np.interp(f, *zip(*k)))
    return t * t * (3 - 2 * t)


back = lambda k, f: float(np.interp(f, *zip(*BACK[k]))) * M.TRAVEL if k in BACK else 0.0          # mm
turned = lambda k, f: float(np.interp(f, *zip(*TURN[k]))) * M.OPEN if k in TURN else 0.0                   # degrees
G = lambda p: (np.r_[np.array(p, float) * 1e-3, 1.0] @ FI)[:3]                                    # a place on our gun (mm) in the clips' gun axes

# ---- right hand
SKIP = ("inner", "case", "case_stack", "bullet_stack", "clip", "screw", "lens")
LO, HI = (-44.0 if M.T97 else -32.0, -30.0, -40.0), (32.0, 122.0, 230.0)


@functools.lru_cache(None)
def spec():
    solids = HF.from_mesh(HERE / "work" / (M.TAG + ".glb"), SKIP + ("trigger", "handle"), LO, HI)
    p = np.array(O.smooth(M.GUARD, 1))
    g = np.gradient(p, axis=0)
    n = np.stack([-g[:, 1], g[:, 0]], -1) / np.linalg.norm(g, axis=1)[:, None]
    band = np.vstack([p + n * 1.5, (p - n * 1.5)[::-1]])
    trig = np.array(SH.simp(O.soft(M.TRIG, .5, 2, 2), .2))
    return HF.Spec(BASE, solids, trig, PIN, PULL, shot=0, touch_y=M.A4((1302, 506))[1], thumb_x=-20.5, wrap=14.0, thumb_down=(.0, .60), half=3.7, flip=F, guard=(band, 6.6), lo=LO, hi=HI,
                   starts=((12, 2, -8), (14, -4, -12), (12, 6, -14), (16, -2, -6), (10, 4, -20), (14, 8, -10)))


# ---- left hand
FLO, FHI = (-38.0, -20.0, 226.0), (38.0, 112.0, 470.0)


@functools.lru_cache(None)
def fore_():
    return HF.from_mesh(HERE / "work" / (M.TAG + ".glb"), SKIP, FLO, FHI)


def fore(q):
    return fore_()(q)


HOLDS = load("holds", {"fore": {}})


def held():
    rest = wk.rel_pose(BASE + "Idle1", 0, models_dir=ORIG)[0]["magazine"] @ F
    g = {k: {a: tuple(b) if isinstance(b, list) else b for a, b in v.items()} for k, v in HOLDS.items()}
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


def place(rot, p):
    m = np.eye(4)
    m[:3, :3], m[3, :3] = rot, G(p)
    return m


Z0 = float((_r["gunlock"] @ F)[3, 2] * 1e3)
SEAT = np.array([0.0, M.TOP, M.ZR + 21.0])                                                        # the pivot of the rounds in the magazine; clip and empty case are moved by the same point
REST = {"gunlock": place(np.eye(3), (0, M.AX, Z0)), "kulka": place(np.eye(3), (0, M.AX, Z0)), "cock": place(np.eye(3), (0, PIN[1], PIN[0])), **{k: place(np.eye(3), SEAT) for k in ("ammo", "nabojnice", "ramecek")}}
BUTT = np.array([0.0, 14.0, -130.0])                                                              # hidden inside the butt
GSEAT, GFRAME = np.array([0.0, 58.3, 215.0]), np.array([0.0, 38.4, 183.0])                        # the game's rounds and clip at rest, while it loads
GUIDE = M.ZA1 + 1.8 - M.ZR                                                                        # the clip stands just before the bridge
CL = SEAT + [0, 0, GUIDE] - GSEAT + [0, M.PITCH * -2 + 10, -21]                                   # so the hand goes there: middle of our clip against the game's
quat = lambda r: np.array(wk.quat(r), float)


def lathe(a):
    """Turn by a degrees about the bore, as the handle is raised, in the clips' gun axes."""
    c, s = np.cos(np.radians(a)), np.sin(np.radians(a))
    t = np.array([[c, s, 0], [-s, c, 0], [0, 0, 1.0]])                                           # row vectors, script's axes
    return F[:3, :3] @ t @ FI[:3, :3]


def knob_at(k, f):
    a = np.radians(turned(k, f))
    n = M.KNOBS["t97" if k[0] == "o" else "t38"]
    x, y = n[0], n[1] - M.AX
    return np.array([x * np.cos(a) - y * np.sin(a), M.AX + x * np.sin(a) + y * np.cos(a), n[2] - back(k, f)])


SIGN = 1 if (np.array([0, -1.0, 0]) @ OC.turn((.1, 0, 0)))[2] < 0 else -1                         # the trigger's tip goes back
PULLED = [(0, 0), (1, 1), (3, 1), (7, 0)]


def events():
    for f5 in sorted(Path(ORIG).glob("*.5DS")):
        if f5.name.lower().startswith(BASE.lower()):
            ev = f5.name[len(BASE):-4]
            yield ev, ev.lower(), wk.rel_pose(BASE + ev, 0, models_dir=ORIG)[2]


def tracks():
    t = {}
    for ev, k, n in events():
        fr = range(n + 1)
        for part in ("gunlock", "kulka"):
            t[ev, part, "pos"] = [(f, G((0, M.AX, Z0 - back(k, f)))) for f in fr]
        t[ev, "gunlock", "rot"] = list(enumerate(OC.steady(quat(REST["gunlock"][:3, :3] @ lathe(turned(k, f))) for f in fr)))
        t[ev, "kulka", "rot"] = [(0, quat(np.eye(3))), (n, quat(np.eye(3)))]
        a = [PULL * float(np.interp(f, *zip(*PULLED))) if k in SHOTS else 0.0 for f in fr]
        t[ev, "cock", "rot"] = [(f, quat(OC.turn((SIGN * np.radians(v), 0, 0)))) for f, v in enumerate(a)]
        rel = [wk.rel_pose(BASE + ev, f, models_dir=ORIG)[0] for f in fr] if k in SHOTS + LOADS else None
        turn_of = lambda f, part: norm(_r[part]).T @ norm(rel[f][part])                           # how the game turns that part
        for part in ("ammo", "nabojnice", "ramecek"):
            p, r = [], []
            for f in fr:
                q, w = SEAT if part == "ammo" else BUTT, np.eye(3)
                if k in SHOTS and part == "nabojnice" and 25 <= f <= 33:
                    if f <= 29:                                                                   # on the bolt's face
                        q = np.array([0, M.AX, M.FACE - 1.2 + 21 - back(k, f)])
                    else:                                                                         # thrown out to the right
                        q = np.array([(30, 88, 188), (90, 132, 180), (200, 160, 150), (340, 150, 110)][f - 30], float)
                        w = turn_of(f, part)
                elif k in LOADS and part != "nabojnice":
                    at = lambda g: (rel[g]["ammo"] @ F)[3, :3] * 1e3 - GSEAT
                    if f < 26:
                        q = BUTT
                    elif part == "ammo":
                        q = SEAT if f >= 53 else SEAT + at(f) + [0, 0, GUIDE if f <= 49 else {50: GUIDE - 2, 51: GUIDE - 5, 52: 1.0}[f]]
                        w = turn_of(f, part)
                    elif f <= 55:
                        if f <= 51:                                                               # exactly with the rounds; while they are pushed down it stands in its guide
                            q, w = SEAT + at(min(f, 49)) + [0, 0, GUIDE], turn_of(min(f, 49), "ammo")
                        else:
                            q, w = SEAT + (rel[f]["ramecek"] @ F)[3, :3] * 1e3 - GFRAME + [0, 0, GUIDE + 2], turn_of(f, part)
                p.append((f, G(q)))
                r.append(quat(w))
            t[ev, part, "pos"], t[ev, part, "rot"] = p, list(enumerate(OC.steady(r)))
    return t


# ---- the hand on the knob
@functools.lru_cache(None)
def to_knob(ev):
    """For each frame: how the game's hand must move (mm, script's axes) for its nearest skin to lie on our knob."""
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
        I = np.linalg.inv(N["fpv_weapon"]) @ F
        q = {a.lower(): N[a] @ I for a in N}
        A = np.array([np.eye(4)] + [inv[i] @ q[a] for i, a in enumerate(low)])
        s = np.einsum("ni,nij->nj", P, A[j] * (1 - wt)[:, None, None] + A[np.r_[0, par][j]] * wt[:, None, None])[:, :3] * 1e3
        d = knob_at(ev.lower(), f) - s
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
        o = o + (CL + np.array(HOLDS.get("clip", (0, 0, 0)))) * ease(f, CLIP_)
    if k in ROUND:
        o = o + np.array(ROUND[k][f]) / t
    return t, (o * 1e-3) @ FI[:3, :3]


# ---- aiming: the game's aimed rifle may point a little up and its eye sits at the height of its own sights; ours is level, with the eye behind our sights
EYE_Z = 36.9                                                                                      # the eye when the game's rifle is aimed, on the gun (mm)
_a = wk.pose_clip(BASE + "Aim", wk.rel_pose(BASE + "Aim", 0, models_dir=ORIG)[2], models_dir=ORIG)[0]["fpv_weapon"]
_d = np.array([0, 0, 1.0]) @ FI[:3, :3] @ norm(_a)
LEVEL = np.cross(_d, [0, 0, 1.0])
LEVEL = LEVEL / max(np.linalg.norm(LEVEL), 1e-9) * np.arcsin(min(np.linalg.norm(LEVEL), 1.0))
if (_d @ OC.turn(LEVEL))[2] < (_d @ OC.turn(-LEVEL))[2]:
    LEVEL = -LEVEL
AIMED = -(np.r_[np.array([0, M.SIGHT, EYE_Z - M.AHEAD]) * 1e-3, 1.0] @ FI)[:3] @ norm(_a) @ OC.turn(LEVEL) - _a[3, :3]
_n = {e: wk.rel_pose(BASE + e, 0, models_dir=ORIG)[2] for e in ("Aim", "Daim")}


LOADING = {"reload": np.array([-.006, .008, .030]), "oreload": np.array([-.056, -.012, .085])}     # while it is loaded the rifle is held further forward (metres, the eye's axes), the scoped one further left too: else its eyepiece hides the clip


def aimed(ev, f):
    """0 to 1: how far the rifle is at the eye."""
    t = min(max({"Aim": f / _n["Aim"], "AimShot": 1.0, "AShot": 1.0, "Daim": 1 - f / _n["Daim"]}.get(ev, 0.0), 0.0), 1.0)
    return t * t * (3 - 2 * t)


def make(out):
    left = {}
    if FILE("left").exists():
        m = LH.Moves(held(), FILE("left"), weights)
        m.clear(("Arm", "Disarm", "OAim", "ODaim"), cache=HERE / "work" / "detours.json", after=(FILE("left"), __file__))
        left = dict(left=m.left, left_bend=m.bend)
    tr = tracks()
    for ev, _, n in events():
        if ev in ("Aim", "AimShot", "AShot", "Daim"):
            tr[ev, "fpv_weapon", "rot"] = list(enumerate(OC.steady(quat(norm(wk.pose_clip(BASE + ev, f, models_dir=ORIG)[0]["fpv_weapon"]) @ OC.turn(LEVEL * aimed(ev, f))) for f in range(n + 1))))
    shift = lambda ev, f: AIMED * aimed(ev, f) + (LOADING[ev.lower()] * ease(f, [(4, 0), (14, 1), (68, 1), (79, 0)]) if ev.lower() in LOADS else 0.0)
    pull = [(0, .6), (1, 1), (3, 1), (7, 0)]
    fj = FILE("fingers")
    tmp = HERE / "work" / ("made_" + M.VAR)
    shutil.rmtree(tmp, ignore_errors=True)
    tmp.mkdir(parents=True)
    done = OC.make(tmp, BASE, {"cock": REST["cock"][3, :3]}, pull=(None, 1.0, 1), squeeze={e: pull for e in ("Shot", "AimShot", "OShot")}, fingers=fj if fj.exists() else None, flip=F, grip=(0, .046, .050), firm=True, still=2.5,
                   free=free, tracks=tr, shift=shift, src=ORIG, **left)
    raw = Path(out).name.startswith("noway")                                                      # for right_way.py: under the game's name
    for f in tmp.iterdir():
        shutil.copyfile(f, Path(out) / ((BASE if raw else NAME) + f.name[len(BASE):]))
    left_grip.closed(out, BASE, HERE / "grip.json")
    return done


if __name__ == "__main__":
    if "left" in sys.argv:
        LH.fit(held, FILE("left"))
    if "fit" in sys.argv:
        HF.fit(spec, FILE("fingers"))
    if "way" in sys.argv:
        import right_way
        new = HERE / "work" / ("way_%s.json" % M.VAR)
        right_way.find("arisaka_clips", ("OShot", "OReload") if M.T97 else ("Shot", "AimShot", "Reload"), new, HERE / "work" / ("noway_" + M.VAR))
        FILE("way").write_text(json.dumps({**load("way", {}), **json.loads(new.read_text())}))
    if "make" in sys.argv:
        print(*make(config.BUILD_PACK_DIR / "Models"))
