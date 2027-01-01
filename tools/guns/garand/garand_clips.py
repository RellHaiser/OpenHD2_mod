"""garand_clips.py : hands and clips of garand.py (item 10), under the game's names #FPVGarand...
    garand_clips.py left | fit | way | make      left hand (left.json), right hand (fingers.json), the right hand's way round the stock (way.json), clips into the pack
Changed against the game's:
- both hands lie on our stock; the trigger turns about its pin and the finger goes with it;
- operating rod (`gunlock`) and bolt (`closing`) go back together, 104 mm, the bolt sinking under the sight; the game's bolt turned over on the spot and its rod shot 100 mm past its place after an aimed shot;
- with the last round the action stays open and the empty clip flies out, as in the game, but the rounds are gone at once;
- loading: the full clip stands in the open action, the thumb pushes it down, the bolt runs forward; while they are not to be seen, rounds and clip are hidden in the butt;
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
import garand as M
import weapon_kit as wk

BASE = NAME = "#FPVGarand"
ORIG = config.UNPACKED_MODELS_DIR
F = np.eye(4)                                                                                     # the clips' gun axes are the script's
FI = np.linalg.inv(F)
GLB = HERE / "work" / "gar.glb"
PULL = 9.0
PIN = M.A3((424, 592))
FILE = lambda n: HERE / (n + ".json")
load = lambda n, d: json.loads(FILE(n).read_text()) if FILE(n).exists() else d
AWAY = {"reload": [(0, 0), (3, 1), (55, 1), (63, 0)]}                                               # the right hand is off the grip
CLIP_ = [(2, 0), (5, 1), (33, 1), (39, 0)]                                                        # it brings the clip and pushes it down
KNOB_ = [(35, 0), (39, 1), (47, 1), (53, 0)]                                                      # it is at the operating rod's hook
BACK = {"shot": [(1, 0), (2, .6), (3, 1), (4, .58), (5, 0)], "aisht": [(0, 0), (1, .6), (2, 1), (3, .58), (4, 0)], "shotlst": [(1, 0), (2, .6), (3, 1)], "aislt": [(1, 0), (2, .6), (3, 1)], "ashotlst": [(1, 0), (2, .6), (3, 1)],
        "idle1lst": [(0, 1)], "disarmlst": [(0, 1)], "reload": [(37, 1), (38, .56), (39, 0)]}
SHOTS, LAST, EMPTY = ("shot", "aisht", "shotlst", "aislt", "ashotlst"), ("shotlst", "aislt", "ashotlst"), ("idle1lst", "disarmlst")
ROUND = load("way", {})


def ease(f, k):
    t = float(np.interp(f, *zip(*k)))
    return t * t * (3 - 2 * t)


back = lambda k, f: float(np.interp(f, *zip(*BACK[k]))) * M.TRAVEL if k in BACK else 0.0          # mm
sink = lambda b: M.DROP * ease(b, [(55, 0), (76, 1)])                                             # mm the bolt lies lower when it is b mm back
G = lambda p: (np.r_[np.array(p, float) * 1e-3, 1.0] @ FI)[:3]                                    # a place on our gun (mm) in the clips' gun axes

# ---- right hand
SKIP = ("inner", "case", "bullet", "clip", "screw", "follower", "oprod", "bolt")
LO, HI = (-34.0, -48.0, -70.0), (34.0, 100.0, 250.0)


@functools.lru_cache(None)
def spec():
    solids = HF.from_mesh(HERE / "work" / (M.TAG + ".glb"), SKIP + ("trigger",), LO, HI)
    p = np.array(O.smooth(M.GUARD, 1))
    g = np.gradient(p, axis=0)
    n = np.stack([-g[:, 1], g[:, 0]], -1) / np.linalg.norm(g, axis=1)[:, None]
    band = np.vstack([p + n * 1.7, (p - n * 1.7)[::-1]])
    trig = np.array(SH.simp(O.soft(M.TRIG, .5, 2, 2), .2))
    return HF.Spec(BASE, solids, trig, PIN, PULL, shot=0, touch_y=M.A3((403, 632))[1], thumb_x=-17.0, wrap=13.0, thumb_down=(.0, .60), half=3.7, flip=F, guard=(band, 6.6), lo=LO, hi=HI,
                   starts=((16, 8, -8), (18, 14, -4), (14, 14, -14), (18, 4, -12), (20, 12, 2), (16, 18, 6)))


# ---- left hand
FLO, FHI = (-38.0, -40.0, 150.0), (38.0, 92.0, 400.0)


@functools.lru_cache(None)
def fore_():
    return HF.from_mesh(HERE / "work" / (M.TAG + ".glb"), SKIP, FLO, FHI)


def fore(q):
    return fore_()(q)


HOLDS = load("holds", {"fore": {}})


def held():
    rest = wk.rel_pose(BASE + "Idle1", 0, models_dir=ORIG)[0]["magazine"] @ F
    g = {k: {a: tuple(b) if isinstance(b, list) else b for a, b in v.items()} for k, v in HOLDS.items()}
    return LH.Held(BASE, str(ORIG), F, rest, grips={"fore": LH.Grip(fore, fore, **g["fore"]), "aim": LH.Grip(fore, fore, **g.get("aim", {}))}, holds={"Idle1": {"fore": [0]}, "AiSht": {"aim": [0]}}, pin=True)


def weights(ev, f):
    if ev in ("Disarm", "DisarmLST"):
        return {"fore": ease(f, [(1, 1), (12, 0)])}
    if ev == "Arm":
        return {"fore": ease(f, [(10, 0), (24, 1)])}
    if ev in ("Aim", "DAim", "AiSht", "AiSlt"):                                                     # aimed, the game's hand lies turned a little
        t = aimed(ev, f)
        return {"fore": 1 - t, "aim": t}
    return {"fore": 1.0}


# ---- where our moving parts are
_r = wk.rel_pose(BASE + "Idle1", 0, models_dir=ORIG)[0]
norm = lambda m: m[:3, :3] / np.linalg.norm(m[:3, :3], axis=1)[:, None]


def place(rot, p):
    m = np.eye(4)
    m[:3, :3], m[3, :3] = rot, G(p)
    return m


Z0 = {"gunlock": float(_r["gunlock"][3, 2] * 1e3), "closing": float(_r["closing"][3, 2] * 1e3)}
SEAT = np.array([0.0, 18.2, 170.0])                                                               # middle of the full clip in the magazine
REST = {"gunlock": place(np.eye(3), (0, M.AX, Z0["gunlock"])), "closing": place(np.eye(3), (0, M.AX, Z0["closing"])), "cock": place(np.eye(3), (0, PIN[1], PIN[0])), "ammo": place(np.eye(3), SEAT), "magazine1": place(np.eye(3), SEAT)}
BUTT = np.array([0.0, -8.0, -130.0])                                                              # hidden inside the butt
GSEAT = np.array([0.1, 24.8, 202.7])                                                              # middle of the game's rounds when they are in
CL = SEAT - GSEAT + [0, -8, -4]                                                                   # so the hand goes there
HK = np.array(M.HOOK) - [28.7, 47.6, 217.0]                                                       # our hook against the game's
quat = lambda r: np.array(wk.quat(r), float)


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
        one_ = quat(np.eye(3))
        t[ev, "gunlock", "pos"] = [(f, G((0, M.AX, Z0["gunlock"] - back(k, f)))) for f in fr]
        t[ev, "closing", "pos"] = [(f, G((0, M.AX - sink(back(k, f)), Z0["closing"] - back(k, f)))) for f in fr]
        for part in ("gunlock", "closing"):
            t[ev, part, "rot"] = [(0, one_), (n, one_)]
        a = [PULL * float(np.interp(f, *zip(*PULLED))) if k in SHOTS else 0.0 for f in fr]
        t[ev, "cock", "rot"] = [(f, quat(OC.turn((SIGN * np.radians(v), 0, 0)))) for f, v in enumerate(a)]
        rel = [wk.rel_pose(BASE + ev, f, models_dir=ORIG)[0] for f in fr] if k in LAST or k == "reload" else None
        for part in ("ammo", "magazine1"):
            p, r = [], []
            for f in fr:
                q, w = SEAT, np.eye(3)
                if k in EMPTY or (k in LAST and part == "ammo" and f >= 2):
                    q = BUTT
                elif k in LAST and f >= 3:
                    if f <= 12:                                                                   # thrown out, turning, on the game's way
                        q = SEAT + (rel[f]["magazine1"][3, :3] - _r["magazine1"][3, :3]) * 1e3 + [0, 0, 16]
                        w = norm(rel[f]["magazine1"])
                    else:
                        q = BUTT
                elif k == "reload" and f < 39:
                    q = BUTT
                    if f >= 5:
                        q = SEAT + rel[f]["ammo"][3, :3] * 1e3 - GSEAT
                        w = norm(rel[min(f, 33)]["magazine1"]) @ norm(rel[33]["magazine1"]).T      # brought by the hand, then upright
                p.append((f, G(q)))
                r.append(quat(w))
            t[ev, part, "pos"], t[ev, part, "rot"] = p, list(enumerate(OC.steady(r)))
    return t


def free(ev, f):
    """(how far the right hand is off the grip, where it goes instead of where the game's goes)."""
    k = ev.lower()
    if k not in AWAY:
        return 0.0, np.zeros(3)
    t = max(ease(f, AWAY[k]), 1e-3)
    o = (CL + np.array(HOLDS.get("clip", (0, 0, 0)))) * ease(f, CLIP_) + (HK + np.array(HOLDS.get("hook", (0, 0, 0)))) * ease(f, KNOB_)
    if k in ROUND:
        o = o + np.array(ROUND[k][f]) / t
    return t, (o * 1e-3) @ FI[:3, :3]


# ---- aiming: the game's aimed rifle may point a little up and its eye sits at the height of its own sights; ours is level, with the eye behind our sights
EYE_Z = -15.6                                                                                     # the eye when the game's rifle is aimed, on the gun (mm)
_a = wk.pose_clip(BASE + "Aim", wk.rel_pose(BASE + "Aim", 0, models_dir=ORIG)[2], models_dir=ORIG)[0]["fpv_weapon"]
_d = np.array([0, 0, 1.0]) @ FI[:3, :3] @ norm(_a)
LEVEL = np.cross(_d, [0, 0, 1.0])
LEVEL = LEVEL / max(np.linalg.norm(LEVEL), 1e-9) * np.arcsin(min(np.linalg.norm(LEVEL), 1.0))
if (_d @ OC.turn(LEVEL))[2] < (_d @ OC.turn(-LEVEL))[2]:
    LEVEL = -LEVEL
AIMED = -(np.r_[np.array([0, M.SIGHT, EYE_Z - M.AHEAD]) * 1e-3, 1.0] @ FI)[:3] @ norm(_a) @ OC.turn(LEVEL) - _a[3, :3]
_n = {e: wk.rel_pose(BASE + e, 0, models_dir=ORIG)[2] for e in ("Aim", "DAim")}


LOADING = np.array(json.loads(os.environ.get("GAR_LOAD", "[-0.06, -0.015, 0.11, 24, 12, 0]")), float)       # while it is loaded: metres the rifle is held away (the eye's axes: right, up, forward), degrees the muzzle goes up and to the left, degrees it rolls to the right: else its rear sight hides the action
HOLD_ = [(3, 0), (13, 1), (48, 1), (62, 0)]


def tilt(ev, f):
    if ev in ("Aim", "DAim", "AiSht", "AiSlt"):                                                     # rifle and arms are levelled together, or the hands would slip off it
        t = aimed(ev, f)
        return None if not t else (LEVEL * t, wk.pose_clip(BASE + ev, f, models_dir=ORIG)[0]["fpv_weapon"][3, :3] + AIMED * t)
    t = ease(f, HOLD_) if ev == "Reload" else 0.0
    if not t:
        return None
    g = wk.pose_clip(BASE + ev, f, models_dir=ORIG)[0]["fpv_weapon"]
    return np.radians(LOADING[3:] * [-1, -1, -1]) * t, (np.array([0, M.AX - 20, 120, 1e3]) * 1e-3 @ g)[:3] + LOADING[:3] * t


def aimed(ev, f):
    """0 to 1: how far the rifle is at the eye."""
    t = min(max({"Aim": f / _n["Aim"], "AiSht": 1.0, "AiSlt": 1.0, "DAim": 1 - f / _n["DAim"]}.get(ev, 0.0), 0.0), 1.0)
    return t * t * (3 - 2 * t)


def make(out):
    left = {}
    if FILE("left").exists():
        m = LH.Moves(held(), FILE("left"), weights)
        m.clear(("Arm", "Disarm", "DisarmLST"), cache=HERE / "work" / "detours.json", after=(FILE("left"), __file__))
        left = dict(left=m.left, left_bend=m.bend)
    tr = tracks()
    shift = lambda ev, f: AIMED * aimed(ev, f) + (LOADING[:3] * ease(f, HOLD_) if ev == "Reload" else 0.0)
    pull = [(0, .6), (1, 1), (3, 1), (7, 0)]
    fj = FILE("fingers")
    tmp = HERE / "work" / os.environ.get("GAR_MADE", "made")
    shutil.rmtree(tmp, ignore_errors=True)
    tmp.mkdir(parents=True)
    done = OC.make(tmp, BASE, {"cock": REST["cock"][3, :3]}, pull=(None, 1.0, 1), squeeze={e: pull for e in ("Shot", "AiSht", "ShotLST", "AiSlt", "AShotLST")}, fingers=fj if fj.exists() else None, flip=F, grip=(0, -.010, .010), firm=True, still=2.5,
                   free=free, tracks=tr, shift=shift, tilt=tilt, src=ORIG, **left)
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
        right_way.find("garand_clips", ("Reload",), FILE("way"), HERE / "work" / "noway")
    if "make" in sys.argv:
        print(*make(config.BUILD_PACK_DIR / "Models"))
