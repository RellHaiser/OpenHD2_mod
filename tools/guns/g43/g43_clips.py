"""g43_clips.py : hands and clips of g43.py (item 262), under the game's names d_#FPVG43...
    g43_clips.py left | fit | make      left hand on fore-end and magazine (left.json), right hand (fingers.json), clips into the pack
Changed against the game's:
- both hands lie on our stock, the left one also on our magazine; the trigger turns about its pin (the game's never moves) and the finger goes with it;
- the bolt carrier goes back 92 mm (the game's 46 to 67), also with an aimed shot (the game's stands still then); the left hand is led to our knob and goes back with it;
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
import left_hand as LH
import numpy as np
import outline as O
import own_clips as OC
import shapes as SH
import g43 as M
import weapon_kit as wk

BASE = NAME = "d_#FPVG43"
ORIG = config.UNPACKED_MODELS_DIR
F = np.diag([-1.0, 1, -1, 1])                                                                     # from the clips' gun axes to the script's: turned half round
FI = np.linalg.inv(F)
GLB = HERE / "work" / "g43.glb"
PULL = 9.0
PIN = M.A((948, 322))
FILE = lambda n: HERE / (n + ".json")
load = lambda n, d: json.loads(FILE(n).read_text()) if FILE(n).exists() else d
BACK = {"shot": [(1, 0), (2, .55), (3, 1), (4, .5), (5, 0)], "aimsht": [(0, 0), (1, .55), (2, 1), (3, .5), (4, 0)], "reload": [(58, 0), (59, .8), (60, 1), (61, 0)], "arm": [(47, 0), (48, .5), (49, 1), (50, .5), (51, 0)]}
KNOB_ = {"reload": [(53, 0), (57, 1), (61, 1), (64, 0)], "arm": [(41, 0), (46, 1), (50, 1), (54, 0)]}                                                  # the left hand has the knob
MORE = {"reload": [(58, 0), (59, 28), (60, 48), (61, 24), (62, 0)], "arm": [(47, 0), (48, 10), (49, 25), (50, 12), (51, 0)]}                           # mm it goes back further than the game's
SHOTS = ("shot", "aimsht")


def ease(f, k):
    t = float(np.interp(f, *zip(*k)))
    return t * t * (3 - 2 * t)


back = lambda k, f: float(np.interp(f, *zip(*BACK[k]))) * M.TRAVEL if k in BACK else 0.0          # mm
G = lambda p: (np.r_[np.array(p, float) * 1e-3, 1.0] @ FI)[:3]                                    # a place on our gun (mm) in the clips' gun axes

# ---- right hand
SKIP = ("inner", "case", "bullet", "screw", "carrier", "knob", "bolt")
LO, HI = (-34.0, -62.0, -190.0), (34.0, 70.0, 130.0)


@functools.lru_cache(None)
def spec():
    solids = HF.from_mesh(HERE / "work" / (M.TAG + ".glb"), SKIP + ("trigger",), LO, HI)
    p = np.array(O.smooth(M.GUARD, 1))
    g = np.gradient(p, axis=0)
    n = np.stack([-g[:, 1], g[:, 0]], -1) / np.linalg.norm(g, axis=1)[:, None]
    band = np.vstack([p + n * 1.4, (p - n * 1.4)[::-1]])
    trig = np.array(SH.simp(O.soft(M.TRIG, .5, 2, 2), .2))
    return HF.Spec(BASE, solids, trig, PIN, PULL, shot=0, touch_y=M.A((941, 366))[1], thumb_x=-17.0, wrap=13.0, thumb_down=(.0, .60), half=3.7, flip=F, guard=(band, 6.6), lo=LO, hi=HI,
                   starts=((16, 8, -8), (18, 14, -4), (14, 14, -14), (18, 4, -12), (20, 12, 2), (16, 18, 6)))


# ---- left hand
FLO, FHI = (-38.0, -52.0, 120.0), (38.0, 72.0, 420.0)


@functools.lru_cache(None)
def fore_():
    return HF.from_mesh(HERE / "work" / (M.TAG + ".glb"), ("inner", "case", "bullet", "screw", "trigger", "guard", "safety", "mag"), FLO, FHI)


MAGP = np.array([M.A(u) for u in ((M.MR(205), 205), (M.MF(205), 205), (M.MF(401), 401), (M.MR(434), 434))], float)
mag = lambda q: HF.plate(MAGP, q, -12.8, 12.8, 1.2)
gun = lambda q: fore_()(q)
fore = lambda q: np.minimum(gun(q), mag(q))
HOLDS = load("holds", {"fore": {}, "mag": {}})


def held():
    rest = wk.rel_pose(BASE + "Idle1", 0, models_dir=ORIG)[0]["magazine"] @ F
    g = {k: {a: tuple(b) if isinstance(b, list) else b for a, b in v.items()} for k, v in HOLDS.items()}
    return LH.Held(BASE, str(ORIG), F, rest, grips={"fore": LH.Grip(fore, fore, **g["fore"]), "aim": LH.Grip(fore, fore, **g.get("aim", {})), "mag": LH.Grip(mag, gun, moves=True, **g["mag"])},
                   holds={"Idle1": {"fore": [0]}, "AimSht": {"aim": [0]}, "Reload": {"mag": [36]}}, pin=True)


def weights(ev, f):
    if ev == "Reload":
        return {"fore": max(ease(f, [(0, 1), (5, 0)]), ease(f, [(61, 0), (66, 1)])), "mag": ease(f, [(3, 0), (8, 1), (40, 1), (44, 0)])}
    if ev == "Arm":
        return {"fore": max(ease(f, [(36, 1), (41, 0)]), ease(f, [(54, 0), (60, 1)]))}
    if ev in ("Aim", "DisAim", "AimSht"):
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


Z0 = float((_r["gunlock"] @ F)[3, 2] * 1e3)
REST = {"gunlock": place(np.eye(3), (0, M.AX, Z0)), "cock": place(np.eye(3), (0, PIN[1], PIN[0])), "safety": place(np.eye(3), (0, M.Y(209), M.Z(838)))}
HK = np.array(M.HOOK) - [-17.0, 55.0, 122.0]                                                      # our knob against the game's
quat = lambda r: np.array(wk.quat(r), float)


SIGN = 1 if (np.array([0, -1.0, 0]) @ OC.turn((.1, 0, 0)))[2] < 0 else -1                         # the trigger's tip goes back
PULLED = [(0, 0), (1, 1), (3, 1), (7, 0)]


def events():
    for f5 in sorted(Path(ORIG).glob("*.5DS")):
        if f5.name.lower().startswith(BASE.lower()):
            ev = f5.name[len(BASE):-4]
            yield ev, ev.lower(), wk.rel_pose(BASE + ev, 0, models_dir=ORIG)[2]


def tracks():
    t, one_ = {}, quat(np.eye(3))
    for ev, k, n in events():
        fr = range(n + 1)
        t[ev, "gunlock", "pos"] = [(f, G((0, M.AX, Z0 - back(k, f)))) for f in fr]
        t[ev, "safety", "pos"] = [(0, REST["safety"][3, :3])]
        for part in ("gunlock", "safety"):
            t[ev, part, "rot"] = [(0, one_), (n, one_)]
        a = [PULL * float(np.interp(f, *zip(*PULLED))) if k in SHOTS else 0.0 for f in fr]
        t[ev, "cock", "rot"] = [(f, quat(OC.turn((SIGN * np.radians(v), 0, 0)))) for f, v in enumerate(a)]
    return t


# ---- aiming: the game's aimed rifle may point a little up and its eye sits at the height of its own sights; ours is level, with the eye behind our sights
EYE_Z = 103.8                                                                                     # the eye when the game's rifle is aimed, on the gun (mm)
_a = wk.pose_clip(BASE + "Aim", wk.rel_pose(BASE + "Aim", 0, models_dir=ORIG)[2], models_dir=ORIG)[0]["fpv_weapon"]
_d = np.array([0, 0, 1.0]) @ FI[:3, :3] @ norm(_a)
LEVEL = np.cross(_d, [0, 0, 1.0])
LEVEL = LEVEL / max(np.linalg.norm(LEVEL), 1e-9) * np.arcsin(min(np.linalg.norm(LEVEL), 1.0))
if (_d @ OC.turn(LEVEL))[2] < (_d @ OC.turn(-LEVEL))[2]:
    LEVEL = -LEVEL
AIMED = -(np.r_[np.array([0, M.SIGHT, EYE_Z - M.AHEAD]) * 1e-3, 1.0] @ FI)[:3] @ norm(_a) @ OC.turn(LEVEL) - _a[3, :3]
_n = {e: wk.rel_pose(BASE + e, 0, models_dir=ORIG)[2] for e in ("Aim", "DisAim")}


def aimed(ev, f):
    """0 to 1: how far the rifle is at the eye."""
    t = min(max({"Aim": f / _n["Aim"], "AimSht": 1.0, "DisAim": 1 - f / _n["DisAim"]}.get(ev, 0.0), 0.0), 1.0)
    return t * t * (3 - 2 * t)


def make(out):
    left = {}
    if FILE("left").exists():
        m = LH.Moves(held(), FILE("left"), weights)
        m.clear(("Arm", "Reload", "Aim", "DisAim"), cache=HERE / "work" / "detours.json", after=(FILE("left"), __file__))

        def at_knob(ev, f, turned):
            k = ev.lower()
            t = ease(f, KNOB_[k]) if k in KNOB_ else 0.0
            o = (HK + np.array(HOLDS.get("knob", (0, 0, 0)))) * t - np.array([0, 0, float(np.interp(f, *zip(*MORE[k]))) if k in MORE else 0.0])
            return m.left(ev, f, turned) + o * 1e-3 @ m.I

        left = dict(left=at_knob, left_bend=m.bend)
    tr = tracks()
    for ev, _, n in events():
        if ev in ("Aim", "AimSht", "DisAim"):
            tr[ev, "fpv_weapon", "rot"] = list(enumerate(OC.steady(quat(norm(wk.pose_clip(BASE + ev, f, models_dir=ORIG)[0]["fpv_weapon"]) @ OC.turn(LEVEL * aimed(ev, f))) for f in range(n + 1))))
    shift = lambda ev, f: AIMED * aimed(ev, f)
    pull = [(0, .6), (1, 1), (3, 1), (7, 0)]
    fj = FILE("fingers")
    tmp = HERE / "work" / "made"
    shutil.rmtree(tmp, ignore_errors=True)
    tmp.mkdir(parents=True)
    done = OC.make(tmp, BASE, {"cock": REST["cock"][3, :3]}, pull=(None, 1.0, 1), squeeze={e: pull for e in ("Shot", "AimSht")}, fingers=fj if fj.exists() else None, flip=F, grip=(0, -.015, -.100), firm=True, still=2.5,
                   tracks=tr, shift=shift, src=ORIG, **left)
    raw = Path(out).name.startswith("noway")                                                      # for right_way.py: under the game's name
    for f in tmp.iterdir():
        shutil.copyfile(f, Path(out) / ((BASE if raw else NAME) + f.name[len(BASE):]))
    return done


if __name__ == "__main__":
    if "left" in sys.argv:
        LH.fit(held, FILE("left"))
    if "fit" in sys.argv:
        HF.fit(spec, FILE("fingers"))
    if "make" in sys.argv:
        print(*make(config.BUILD_PACK_DIR / "Models"))
