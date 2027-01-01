"""bar_clips.py : hands and clips of bar.py (item 28), under the game's names #FPVBar...
    bar_clips.py left | fit | make      left hand on fore-end and magazine (left.json), right hand (fingers.json), clips into the pack
Changed against the game's: both hands lie on our stock, fore-end and magazine; the trigger moves with a shot; the cocking handle goes straight back 140 mm as the game's, the left hand is led to our hook;
aimed, one looks through the small ring of the folded rear sight, the rifle level and AHEAD mm further away."""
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
import bar as M
import hand_fit as HF
import hands as HD
import hd2_4ds as h4
import hd2_5ds as h5
import left_grip
import left_hand as LH
import numpy as np
import outline as O
import own_clips as OC
import shapes as SH
import weapon_kit as wk

GAME = BASE = "#FPVBar"
ORIG = config.UNPACKED_MODELS_DIR
SOURCE = ORIG
FROM = ("Idle1", "Shot", "Arm", "Disarm", "Aim", "AimShot", "Daim", "Reload", "Jammed")
CLIPS = HERE / "work" / "clips_held"
PULL, AHEAD = 10.0, float(os.environ.get("BAR_AHEAD", 40))                 # degrees the trigger turns; mm the gun lies further from the eye when aimed
F = np.eye(4)
LO, HI = (-34.0, -60.0, -120.0), (34.0, 90.0, 150.0)


def ease(f, k):
    t = float(np.interp(f, *zip(*k)))
    return t * t * (3 - 2 * t)


def held_clips(out):
    """The game's clips; at rest and going to aim its right hand hangs beside the stock in a pose of its own: there it gets the arm it fires with."""
    out.mkdir(parents=True, exist_ok=True)
    N = {k.lower(): v for k, v in wk.pose_clip(GAME + "Shot", 0, models_dir=ORIG)[0].items()}
    for f5 in sorted(ORIG.glob(GAME + "*.5DS")):
        ev = f5.name[len(GAME):-4]
        shutil.copy2(str(f5)[:-4] + ".4ds", out / (f5.name[:-4] + ".4ds"))
        if ev not in ("Idle1", "Aim", "Daim"):
            shutil.copy2(f5, out / f5.name)
            continue
        m, a = h4.load(str(f5)[:-4] + ".4ds"), h5.load(str(f5))
        mx, up = a["frames"], {q["name"].lower(): (m["frames"][q["parent"] - 1]["name"].lower() if q["parent"] else None) for q in m["frames"]}
        W = [{k.lower(): v for k, v in wk.pose_clip(GAME + ev, f, models_dir=ORIG)[0].items()} for f in range(mx + 1)]
        ob, names = {o["name"].lower(): OC.keys_of(a, o) for o in a["objects"]}, {o["name"].lower(): o["name"] for o in a["objects"]}
        for b in [k for k in N if k.startswith("bip01 r ")]:
            want = [N[b] @ np.linalg.inv(N["fpv_weapon"]) @ w["fpv_weapon"] @ np.linalg.inv(w[up[b]]) if b.endswith("clavicle") else N[b] @ np.linalg.inv(N[up[b]]) for w in W]
            k = ob.setdefault(b, {})
            names.setdefault(b, next(q["name"] for q in m["frames"] if q["name"].lower() == b))
            k["rot"] = [(f, tuple(map(float, q))) for f, q in enumerate(OC.steady(np.array(wk.quat(x[:3, :3]), float) for x in want))]
            if b.endswith("clavicle"):
                k["pos"] = [(f, tuple(map(float, x[3, :3]))) for f, x in enumerate(want)]
        (out / f5.name).write_bytes(OC.build(mx, [(names[n], k) for n, k in ob.items()], a["raw"][6:14]))


if not (CLIPS / (GAME + "Shot.5DS")).exists():
    held_clips(CLIPS)
config.UNPACKED_MODELS_DIR = CLIPS                                       # hand_fit reads the clips there
GLB = HERE / "work" / "bar.glb"
SKIP = ("trigger", "inner", "mag", "round", "handle", "pin", "bolt", "swivel")


@functools.lru_cache(None)
def spec():
    solids = HF.from_mesh(GLB, SKIP, LO, HI)
    p = np.array(O.smooth(M.GUARD_IN, 1))
    g = np.gradient(p, axis=0)
    n = np.stack([-g[:, 1], g[:, 0]], -1) / np.linalg.norm(g, axis=1)[:, None]
    band = np.vstack([p + n * 2.6, (p + n * .2)[::-1]])
    # a new fit lays the thumb over the receiver; fingers.json has it along the right side (new_thumb.py), out of the line of sight
    return HF.Spec(GAME, solids, np.array(SH.simp(O.soft(M.TRIG, .5, 2, 2), .2)), M.PIN, PULL, shot=0, half=3.4, flip=F, guard=(band, 7.4), touch_y=M.A((476, 326))[1], thumb=(-22.0, 40.0, 4.0), thumb_pull=1.0, wrap=17.0, lo=LO, hi=HI, thumb_down=(-.30, .35),
                   starts=((6, 24, 0), (14, 30, -8), (18, 36, 4), (10, 40, -4), (20, 26, 8), (12, 34, 10)))


# ---- left hand: on the fore-end, on the magazine
FLO, FHI = (-38.0, -20.0, 280.0), (38.0, 90.0, 500.0)
MLO, MHI = (-38.0, -100.0, 90.0), (38.0, 90.0, 330.0)


@functools.lru_cache(None)
def _mesh(lo, hi):
    return HF.from_mesh(GLB, SKIP, lo, hi)


def under(q):
    return _mesh(FLO, FHI)(q)


def body(q):
    """The rifle, for the hand on the magazine."""
    return _mesh(MLO, MHI)(q)


MAGP = np.array([M.A(u) for u in ((597, 290), (597, 446.4), (723, 418.6), (723, 290))], float)


def mag(q):
    return HF.plate(MAGP, q, -12.0, 12.0, 1.0)


HOLDS = json.loads((HERE / "holds.json").read_text()) if (HERE / "holds.json").exists() else {"fore": {}, "aim": {}, "mag": {"foot": [0, 18, -14]}}


def held():
    rest = wk.rel_pose(GAME + "Idle1", 0, models_dir=CLIPS)[0]["magazine"] @ F
    G = {k: {a: tuple(b) if isinstance(b, list) else b for a, b in v.items()} for k, v in HOLDS.items()}
    return LH.Held(GAME, str(CLIPS), F, rest, grips={"under": LH.Grip(under, under, **G["fore"]), "mag": LH.Grip(mag, body, moves=True, **G["mag"])}, holds={"Idle1": {"under": [0]}, "Reload": {"mag": [36]}}, pin=True)


def weights(ev, f):
    if ev == "Reload":
        return {"under": max(ease(f, [(0, 1), (4, 0)]), ease(f, [(59, 0), (65, 1)])), "mag": max(ease(f, [(6, 0), (10, 1), (24, 1), (27, 0)]), ease(f, [(27, 0), (30, 1), (39, 1), (42, 0)]))}
    if ev in ("Arm", "Disarm"):
        return {"under": ease(f, [(51, 0), (58, 1)] if ev == "Arm" else [(1, 1), (10, 0)])}
    return {"under": 1.0}


R0 = wk.rel_pose(GAME + "Idle1", 0, models_dir=CLIPS)[0]
REST = {"cock": np.array([[1.0, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [0, M.PIN[1] * 1e-3, M.PIN[0] * 1e-3, 1]]), "gunlock": np.array([[1.0, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [*R0["gunlock"][3, :3], 1]])}
HAS = {"Reload": [(46, 0), (50, 1), (53, 1), (56, 0)], "Arm": [(38, 0), (42, 1), (48, 1), (52, 0)]}                # the left hand has the cocking handle
HOOK = np.array(HOLDS.get("hook", (-6, -13, 0)), float) * 1e-3            # our handle against the game's


# ---- aiming: gun and arms turned together until our line of sight is the eye's
norm = lambda a: a[:3, :3] / np.linalg.norm(a[:3, :3], axis=1)[:, None]
EYE_Z = -48.7                                                            # the eye when the game's gun is aimed, on the gun (mm)
_a = np.array(wk.pose_clip(GAME + "Aim", wk.rel_pose(GAME + "Aim", 0, models_dir=CLIPS)[2], models_dir=CLIPS)[0]["fpv_weapon"])
_s = np.array([0, M.line(100.0) - M.line(0.0), 100.0]); _s = _s / np.linalg.norm(_s)
_d = _s @ norm(_a)
LEVEL = np.cross(_d, [0, 0, 1.0])
LEVEL = LEVEL / max(np.linalg.norm(LEVEL), 1e-9) * np.arcsin(min(np.linalg.norm(LEVEL), 1.0))
if (_d @ OC.turn(LEVEL))[2] < (_d @ OC.turn(-LEVEL))[2]:
    LEVEL = -LEVEL
AIMED = -np.array([M.OFF(0), M.line(EYE_Z - AHEAD), EYE_Z - AHEAD]) * 1e-3 @ norm(_a) @ OC.turn(LEVEL) - _a[3, :3]
_n = {e: wk.rel_pose(GAME + e, 0, models_dir=CLIPS)[2] for e in ("Aim", "Daim")}


def aimed(ev, f):
    """0 to 1: how far the gun is at the eye."""
    t = min(max({"Aim": f / _n["Aim"], "AimShot": 1.0, "Daim": 1 - f / _n["Daim"]}.get(ev, 0.0), 0.0), 1.0)
    return t * t * (3 - 2 * t)


def tilt(ev, f):
    t = aimed(ev, f)
    return None if not t else (LEVEL * t, wk.pose_clip(GAME + ev, f, models_dir=CLIPS)[0]["fpv_weapon"][3, :3] + AIMED * t)


def make(out):
    m = LH.Moves(held(), HERE / "left.json", weights)
    m.clear(("Reload", "Arm", "Disarm"), cache=HERE / "work" / "detours.json", after=(HERE / "left.json", __file__))
    pull = [(0, 1), (3, 1), (7, 0)]
    fj = HERE / "fingers.json"
    tmp = HERE / "work" / "made"
    shutil.rmtree(tmp, ignore_errors=True)
    tmp.mkdir(parents=True)
    done = OC.make(tmp, GAME, {"cock": (0, M.PIN[1] * 1e-3, M.PIN[0] * 1e-3)}, pull=(PULL, 1.0, 1), squeeze={e: pull for e in ("Shot", "AimShot")}, left=lambda ev, f, turned: m.left(ev, f, turned) + (HOOK * ease(f, HAS[ev]) if ev in HAS else 0), left_bend=m.bend, fingers=fj if fj.exists() else None, flip=F,
                   grip=(0, .010, -.015), firm=True, still=1.0, shift=lambda ev, f: AIMED * aimed(ev, f), tilt=tilt, src=CLIPS)
    for f in tmp.iterdir():
        shutil.copy2(f, Path(out) / f.name)
    left_grip.closed(out, GAME, HERE / "grip.json")
    return done


if __name__ == "__main__":
    if "left" in sys.argv:
        LH.fit(held, HERE / "left.json")
    if "fit" in sys.argv:
        HF.fit(spec, HERE / "fingers.json")
    if "make" in sys.argv:
        print(*make(config.BUILD_PACK_DIR / "Models"))
