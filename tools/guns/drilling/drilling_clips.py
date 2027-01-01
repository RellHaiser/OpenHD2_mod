"""drilling_clips.py : hands and clips of drilling.py (item 23), under the game's names #FPVSBS...
    drilling_clips.py left | fit | make      left hand (left.json), right hand (fingers.json), clips into the pack
Changed against the game's:
- both hands lie on our stock; the front trigger turns about its pin with a shot (the game's never moved) and the finger goes with it;
- the barrels turn about our hinge pin (the game's lies 70 mm further back), as far as the game's; the left hand keeps the fore-end meanwhile (the game's lets go and takes the barrels from above);
- the top lever stays turned as long as the gun is open and springs back when it is closed;
- the shells lie in our barrels and turn with them, else they fly and are brought as in the game, moved to our breech; the hand that brings them goes with them;
- aimed, the gun stands at the height of our bead, level, M.AHEAD mm further forward."""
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
import drilling as M
import weapon_kit as wk

BASE = NAME = "#FPVSBS"
ORIG = config.UNPACKED_MODELS_DIR
F = np.diag([-1.0, 1, -1, 1])                                                                     # from the clips' gun axes to the script's (metres): turned half round
FI = np.linalg.inv(F)
GLB = HERE / "work" / "dri.glb"
PULL = 9.0
PIN = M.PINS[0]
FILE = lambda n: HERE / (n + ".json")
load = lambda n, d: json.loads(FILE(n).read_text()) if FILE(n).exists() else d
SHOTS = ("shot", "aimshot")
LEVER = [(10, 0), (11, .7), (12, 1), (59, 1), (60, .5), (61, 0)]                                  # the top lever while it is loaded
TURNED = 24.0                                                                                     # degrees it turns
OFF = [(20, 1), (26, 0), (53, 0), (58, 1)]                                                        # the left hand has the fore-end
BRING = [(29, 0), (33, 1), (52, 1), (56, 0)]                                                      # it brings the shells

PRESS = [(34, 1), (35, .2), (36, .2), (37, 1), (47, 1), (48, .2), (49, .2), (50, 1)]               # how far above the breech the hand is kept: while it presses the shells in


def ease(f, k):
    t = float(np.interp(f, *zip(*k)))
    return t * t * (3 - 2 * t)


G = lambda p: (np.r_[np.array(p, float) * 1e-3, 1.0] @ FI)[:3]                                    # a place on our gun (mm) in the clips' gun axes
norm = lambda m: m[:3, :3] / np.linalg.norm(m[:3, :3], axis=1)[:, None]
quat = lambda r: np.array(wk.quat(r), float)
_r = wk.rel_pose(BASE + "Idle1", 0, models_dir=ORIG)[0]
HINGE = np.array([0.0, M.PIVOT[1], M.PIVOT[0]])
SEAT = {"shell01": np.array([-M.SX, M.AX, M.ZB + M.CH]), "shell02": np.array([M.SX, M.AX, M.ZB + M.CH])}


@functools.lru_cache(None)
def rel(ev, f):
    return wk.rel_pose(BASE + ev, f, models_dir=ORIG)[0]


@functools.lru_cache(None)
def opened(ev, f):
    """The turn of the barrels, script's axes (rows)."""
    return FI[:3, :3] @ norm(_r["barrel"]).T @ norm(rel(ev, f)["barrel"]) @ F[:3, :3]


def swung(ev, f):
    """How the barrels have moved from their seated place (metres, script's axes)."""
    m = np.eye(4)
    m[:3, :3] = opened(ev, f)
    m[3, :3] = (HINGE - HINGE @ m[:3, :3]) * 1e-3
    return m


# ---- right hand
SKIP = ("inner", "inner_b", "shell_a", "shell_b", "head_a", "head_b", "round", "screw")
LO, HI = (-34.0, -84.0, -120.0), (34.0, 78.0, 130.0)


@functools.lru_cache(None)
def spec():
    solids = HF.from_mesh(GLB, SKIP + ("trig1",), LO, HI)
    p = np.array(O.smooth(M.GUARD, 1))
    g = np.gradient(p, axis=0)
    n = np.stack([-g[:, 1], g[:, 0]], -1) / np.linalg.norm(g, axis=1)[:, None]
    band = np.vstack([p + n * 1.3, (p - n * 1.3)[::-1]])
    trig = np.array(SH.simp(O.soft(M.TRIG1, .4, 2, 2), .2))
    return HF.Spec(BASE, solids, trig, PIN, PULL, shot=0, touch_y=M.A((864, 246))[1], thumb_x=-17.0, wrap=13.0, thumb_down=(.0, .60), half=3.4, flip=F, guard=(band, 5.4), lo=LO, hi=HI,
                   starts=((0, 0, 0), (4, 8, 4), (0, 12, -8), (6, 2, 10), (-4, 8, 14), (2, -8, 4)))


# ---- left hand
FLO, FHI = (-38.0, -30.0, 90.0), (38.0, 78.0, 420.0)                                             # what breaks open
RLO, RHI = (-38.0, -84.0, -60.0), (38.0, 78.0, 250.0)                                             # and the rest of the gun
SOLID = lambda t: tuple(n for n in M.TEXEL if (n in M.BARREL) != t) + SKIP


@functools.lru_cache(None)
def fore_():
    return HF.from_mesh(GLB, SOLID(True), FLO, FHI)


@functools.lru_cache(None)
def rest_():
    return HF.from_mesh(GLB, SOLID(False), RLO, RHI)


def fore(q):
    return fore_()(q)


def frame(q):
    return rest_()(q)


HOLDS = load("holds", {"fore": {"foot": [0, 0, 66]}, "aim": {"foot": [0, 0, 66]}})


def held():
    g = {k: {a: tuple(b) if isinstance(b, list) else b for a, b in v.items()} for k, v in HOLDS.items() if k in ("fore", "aim")}
    grip = lambda n: LH.Grip(fore, frame, place=swung, **g[n])
    return LH.Held(BASE, str(ORIG), F, np.eye(4), grips={"fore": grip("fore"), "aim": grip("aim")}, holds={"Idle1": {"fore": [0]}, "AimShot": {"aim": [0]}}, pin=True)


def weights(ev, f):
    if ev == "Disarm":
        return {"fore": ease(f, [(1, 1), (10, 0)])}
    if ev == "Arm":
        return {"fore": ease(f, [(28, 0), (38, 1)])}
    if ev == "Reload":
        return {"fore": max(ease(f, OFF[:2]), ease(f, OFF[2:]))}
    if ev in ("Aim", "Daim", "AimShot"):
        t = aimed(ev, f)
        return {"fore": 1 - t, "aim": t}
    return {"fore": 1.0}


# ---- where our moving parts are
def place(rot, p):
    m = np.eye(4)
    m[:3, :3], m[3, :3] = rot, G(p)
    return m


REST = {"barrel": place(np.eye(3), HINGE), "gunlock": place(np.eye(3), (0, M.AX, M.LEVER)), "cock": place(np.eye(3), (0, PIN[1], PIN[0])), "cock1": place(np.eye(3), (0, M.PINS[1][1], M.PINS[1][0])),
        **{k: place(np.eye(3), v) for k, v in SEAT.items()}}
in_clip = lambda R: F[:3, :3] @ R @ FI[:3, :3]                                                     # a turn in the script's axes, in the clip's
SIGN = 1 if (np.array([0, -1.0, 0]) @ OC.turn((.1, 0, 0)))[2] < 0 else -1                         # the trigger's tip goes back
SIGN = -SIGN                                                                                      # the clip's gun axes are turned half round
PULLED = [(0, 0), (1, 1), (3, 1), (7, 0)]
HINGE0 = (_r["barrel"] @ F)[3, :3] * 1e3                                                          # the game's hinge
SHIFT = HINGE - HINGE0


@functools.lru_cache(None)
def shell(part, ev, f):
    """(place in mm, turn) of a shell in the script's axes: in the barrel it lies in ours; away from it, it moves as the game's, brought to our breech."""
    R0, R, B = _r[part] @ F, rel(ev, f)[part] @ F, opened(ev, f)
    seat = ((SEAT[part] - HINGE) @ B + HINGE)
    was = (R0[3, :3] * 1e3 - HINGE0) @ B + HINGE0                                                  # where the game's lies when it is in the barrel
    d = R[3, :3] * 1e3 - was
    W = norm(R0).T @ norm(R) @ np.eye(3)
    t = 1 - OC.ease(np.linalg.norm(d), 9.0, 60.0)                                                 # 0 in the barrel, 1 free
    n = np.linalg.norm(d)
    if n < 9.0:
        return seat, B
    way = B[2]                                                                                    # pointing along the barrels: comes out and goes in straight
    q0, q1 = quat(B), quat(W)
    q = q0 * (1 - t) + (q1 if q0 @ q1 >= 0 else -q1) * t
    along = (d @ way) * way
    return seat + along + (d - along) * t, OC.mat(q / np.linalg.norm(q))


def events():
    for f5 in sorted(Path(ORIG).glob("*.5DS")):
        if f5.name.lower().startswith(BASE.lower()):
            ev = f5.name[len(BASE):-4]
            yield ev, ev.lower(), wk.rel_pose(BASE + ev, 0, models_dir=ORIG)[2]


def tracks():
    t = {}
    for ev, k, n in events():
        fr = range(n + 1)
        for part in ("barrel", "gunlock", "cock", "cock1"):
            t[ev, part, "pos"] = [(0, REST[part][3, :3])]
        t[ev, "barrel", "rot"] = list(enumerate(OC.steady(quat(in_clip(opened(ev, f))) for f in fr)))
        a = [np.radians(TURNED * float(np.interp(f, *zip(*LEVER)))) if k == "reload" else 0.0 for f in fr]
        t[ev, "gunlock", "rot"] = list(enumerate(OC.steady(quat(in_clip(np.array([[np.cos(v), 0, np.sin(v)], [0, 1, 0], [-np.sin(v), 0, np.cos(v)]]).T if RIGHT else np.array([[np.cos(v), 0, np.sin(v)], [0, 1, 0], [-np.sin(v), 0, np.cos(v)]]))) for v in a)))
        a = [PULL * float(np.interp(f, *zip(*PULLED))) if k in SHOTS else 0.0 for f in fr]
        t[ev, "cock", "rot"] = [(f, quat(OC.turn((SIGN * np.radians(v), 0, 0)))) for f, v in enumerate(a)]
        t[ev, "cock1", "rot"] = [(0, quat(np.eye(3)))]
        for part in SEAT:
            s = [shell(part, ev, f) for f in fr]
            t[ev, part, "pos"] = [(f, G(p)) for f, (p, _) in enumerate(s)]
            t[ev, part, "rot"] = list(enumerate(OC.steady(quat(in_clip(w)) for _, w in s)))
    return t


# the lever's thumb piece (behind its axis) goes to the right
_t = np.array([[np.cos(.3), 0, np.sin(.3)], [0, 1, 0], [-np.sin(.3), 0, np.cos(.3)]])
RIGHT = (np.array([0, 0, -1.0]) @ _t)[0] < 0


def bring(ev, f):
    """How the left hand goes with the shell it has (mm, script's axes), against the game's."""
    if ev != "Reload" or not ease(f, BRING):
        return np.zeros(3)
    d = {p: shell(p, ev, f)[0] - (rel(ev, f)[p] @ F)[3, :3] * 1e3 for p in SEAT}
    t = ease(f, [(40, 0), (45, 1)])
    return (d["shell01"] * (1 - t) + d["shell02"] * t + np.array(HOLDS.get("shell", (0, 0, 0))) * float(np.interp(f, *zip(*PRESS)))) * ease(f, BRING)


# ---- aiming: the game's aimed rifle may point a little up and its eye sits at the height of its own sights; ours is level, with the eye behind our sights
EYE_Z = -70.3                                                                                     # the eye when the game's rifle is aimed, on the gun (mm)
_a = wk.pose_clip(BASE + "Aim", wk.rel_pose(BASE + "Aim", 0, models_dir=ORIG)[2], models_dir=ORIG)[0]["fpv_weapon"]
_d = np.array([0, 0, 1.0]) @ FI[:3, :3] @ norm(_a)
LEVEL = np.cross(_d, [0, 0, 1.0])
LEVEL = LEVEL / max(np.linalg.norm(LEVEL), 1e-9) * np.arcsin(min(np.linalg.norm(LEVEL), 1.0))
if (_d @ OC.turn(LEVEL))[2] < (_d @ OC.turn(-LEVEL))[2]:
    LEVEL = -LEVEL
AIMED = -(np.r_[np.array([0, M.SIGHT, EYE_Z - M.AHEAD]) * 1e-3, 1.0] @ FI)[:3] @ norm(_a) @ OC.turn(LEVEL) - _a[3, :3]
_n = {e: wk.rel_pose(BASE + e, 0, models_dir=ORIG)[2] for e in ("Aim", "Daim")}


def tilt(ev, f):
    if ev in ("Aim", "Daim", "AimShot"):                                                          # gun and arms are levelled together, or the hands would slip off it
        t = aimed(ev, f)
        return None if not t else (LEVEL * t, wk.pose_clip(BASE + ev, f, models_dir=ORIG)[0]["fpv_weapon"][3, :3] + AIMED * t)


def aimed(ev, f):
    """0 to 1: how far the gun is at the eye."""
    t = min(max({"Aim": f / _n["Aim"], "AimShot": 1.0, "Daim": 1 - f / _n["Daim"]}.get(ev, 0.0), 0.0), 1.0)
    return t * t * (3 - 2 * t)


def make(out):
    left = {}
    if FILE("left").exists():
        m = LH.Moves(held(), FILE("left"), weights)
        m.clear(("Arm", "Disarm", "Reload", "Aim", "Daim"), cache=HERE / "work" / "detours.json", after=(FILE("left"), __file__))
        left = dict(left=lambda ev, f, turned: m.left(ev, f, turned) + bring(ev, f) * 1e-3 @ m.I, left_bend=m.bend)
    pull = [(0, .6), (1, 1), (3, 1), (7, 0)]
    fj = FILE("fingers")
    tmp = HERE / "work" / "made"
    shutil.rmtree(tmp, ignore_errors=True)
    tmp.mkdir(parents=True)
    done = OC.make(tmp, BASE, {}, pull=(None, 1.0, 1), squeeze={e: pull for e in ("shot", "AimShot")}, fingers=fj if fj.exists() else None, flip=F, grip=(0, -.007, .0), firm=True, still=2.5,
                   tracks=tracks(), shift=lambda ev, f: AIMED * aimed(ev, f), tilt=tilt, src=ORIG, **left)
    for f in tmp.iterdir():
        shutil.copyfile(f, Path(out) / (NAME + f.name[len(BASE):]))
    left_grip.closed(out, BASE, HERE / "grip.json")
    return done


if __name__ == "__main__":
    if "left" in sys.argv:
        LH.fit(held, FILE("left"))
    if "fit" in sys.argv:
        HF.fit(spec, FILE("fingers"))
    if "make" in sys.argv:
        print(*make(config.BUILD_PACK_DIR / "Models"))
