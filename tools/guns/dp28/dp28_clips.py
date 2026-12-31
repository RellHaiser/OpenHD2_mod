"""dp28_clips.py : hands and clips of dp28.py (item 31), under names of their own, #FPVDp28...
    dp28_clips.py left | fit | make      left hand (left.json), right hand (fingers.json), clips into the pack
The game's are #FPVDekt; the MG 34 and MG 42 with a drum (items 309, 362) borrow them, so they have to stay as they are.
The game holds it with one hand; ours has the left one under the receiver, as our Bren and ZB 26 (arm_pose). Changing the drum is the game's, moved to our drum; there its right hand leaves the gun and does not come back: ours stays on the stock.
The trigger moves; aimed, the gun lies M's line of sight before the eye, AHEAD mm further away than the game's."""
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
import dp28 as M
import hand_fit as HF
import hands as HD
import hd2_4ds as h4
import hd2_5ds as h5
import left_hand as LH
import numpy as np
import outline as O
import own_clips as OC
import shapes as SH
import weapon_kit as wk

GAME = BASE = "#FPVDp28"
ORIG = config.UNPACKED_MODELS_DIR
SOURCE = HERE / "work" / "source"                                        # the game's clips under our name
FROM = ("Idle1", "Shot", "Arm", "Disarm", "Aim", "AimShot", "Daim", "Reload")
CLIPS = HERE / "work" / "clips_held"
PULL, AHEAD = 10.0, float(os.environ.get("DP_AHEAD", 60))                 # degrees the trigger turns; mm the gun lies further from the eye when aimed
F = np.eye(4)
LO, HI = (-34.0, -100.0, -330.0), (34.0, 40.0, -50.0)
ON = {**{e: [(0, 1), (99, 1)] for e in ("Idle1", "Shot", "Aim", "AimShot", "Daim", "Arm", "Disarm")}, "Reload": [(0, 1), (6, 0), (66, 0), (74, 1)]}                # when the left hand is under the gun
if not SOURCE.exists():
    SOURCE.mkdir(parents=True)
    for e in FROM:
        for x in (".4ds", ".5DS"):
            shutil.copy2(wk._find_ci(ORIG, "#FPVDekt" + e + x), SOURCE / (GAME + e + x))


def ease(f, k):
    t = float(np.interp(f, *zip(*k)))
    return t * t * (3 - 2 * t)


DONOR = "#FPVThomIdle1"                                                  # our Thompson's left hand: palm up under a fore-end, four fingers up its right side, the thumb on the left
DROP, PALM = (0.0, -64.0), 105.0                                                             # where along the gun the middle of its knuckles lies


def arm_pose():
    """The left arm in the gun's axes: the Thompson's whole arm, moved until its hand lies under the receiver's front."""
    N = {k.lower(): v for k, v in wk.pose_clip(DONOR, 0, models_dir=config.BUILD_PACK_DIR / "Models")[0].items()}
    I = np.linalg.inv(N["fpv_weapon"])
    N = {k: v @ I for k, v in N.items()}
    c = np.mean([N["bip01 l finger" + j][3, :3] for j in "1234"], 0)
    T = np.eye(4)
    T[3, :3] = np.array([c[0] + DROP[0] * 1e-3, (M.AX + DROP[1]) * 1e-3, PALM * 1e-3]) - c
    return {k: v @ T for k, v in N.items() if k.startswith("bip01 l ")}


def held_clips(out):
    """The game's clips with the left arm of arm_pose() while it is at the carrying handle."""
    out.mkdir(parents=True, exist_ok=True)
    P = {**arm_pose(), "fpv_weapon": np.eye(4)}
    arm = [k for k in P if k.startswith("bip01 l ")]
    for f5 in sorted(SOURCE.glob(GAME + "*.5DS")):
        ev = f5.name[len(GAME):-4]
        m, a = h4.load(str(f5)[:-4] + ".4ds"), h5.load(str(f5))
        mx, up = a["frames"], {q["name"].lower(): (m["frames"][q["parent"] - 1]["name"].lower() if q["parent"] else None) for q in m["frames"]}
        W = [{k.lower(): v for k, v in wk.pose_clip(GAME + ev, f, models_dir=SOURCE)[0].items()} for f in range(mx + 1)]
        ob = {o["name"].lower(): OC.keys_of(a, o) for o in a["objects"]}
        names = {o["name"].lower(): o["name"] for o in a["objects"]}
        for b in arm:
            r, p = [], []
            for f, w in enumerate(W):
                t = ease(f, ON[ev]) if ev in ON else 0.0
                if b.endswith("clavicle"):
                    want = P[b] @ np.linalg.inv(P["fpv_weapon"]) @ w["fpv_weapon"] @ np.linalg.inv(w[up[b]])
                else:
                    want = P[b] @ np.linalg.inv(P[up[b]])
                here = w[b] @ np.linalg.inv(w[up[b]])
                q0, q1 = np.array(wk.quat(here[:3, :3]), float), np.array(wk.quat(want[:3, :3]), float)
                q = q0 * (1 - t) + (q1 if q0 @ q1 >= 0 else -q1) * t
                r.append(q / np.linalg.norm(q))
                p.append((f, tuple(here[3, :3] * (1 - t) + want[3, :3] * t)))
            k = ob.setdefault(b, {})
            names.setdefault(b, next(q["name"] for q in m["frames"] if q["name"].lower() == b))
            k["rot"] = [(f, tuple(map(float, q))) for f, q in enumerate(OC.steady(r))]
            if b.endswith("clavicle"):
                k["pos"] = p
        (out / f5.name).write_bytes(OC.build(mx, [(names[n], k) for n, k in ob.items()], a["raw"][6:14]))
        shutil.copy2(str(f5)[:-4] + ".4ds", out / (f5.name[:-4] + ".4ds"))


if not (CLIPS / (GAME + "Aim.5DS")).exists() or (CLIPS / (GAME + "Aim.5DS")).stat().st_mtime < Path(__file__).stat().st_mtime:
    held_clips(CLIPS)
config.UNPACKED_MODELS_DIR = CLIPS                                       # hand_fit reads the clips there
GLB = HERE / "work" / "dp.glb"
SKIP = ("trigger", "inner", "drum", "drum2", "dpin", "pin")


@functools.lru_cache(None)
def spec():
    solids = HF.from_mesh(GLB, SKIP, LO, HI)
    p = np.array(O.smooth(M.GUARD, 1))
    g = np.gradient(p, axis=0)
    n = np.stack([-g[:, 1], g[:, 0]], -1) / np.linalg.norm(g, axis=1)[:, None]
    band = np.vstack([p + n * 1.8, (p - n * 1.8)[::-1]])
    return HF.Spec(GAME, solids, np.array(SH.simp(O.soft(M.TRIG, .5, 2, 2), .2)), M.PIN, PULL, shot=0, half=3.4, flip=F, guard=(band, 7.6), touch_y=M.A((645, 367))[1], thumb_x=-21.0, wrap=14.0, lo=LO, hi=HI, thumb_down=(.0, .60),
                   starts=((0, 0, 0), (0, -8, 8), (4, -14, -8), (4, 8, 4), (-4, -4, 14), (0, -20, 4)))


# ---- left hand: under the receiver
FLO, FHI = (-38.0, -60.0, -20.0), (38.0, 40.0, 260.0)


@functools.lru_cache(None)
def _mesh(lo, hi):
    return HF.from_mesh(GLB, SKIP, lo, hi)


def under(q):
    return _mesh(FLO, FHI)(q)


HOLDS = json.loads((HERE / "holds.json").read_text()) if (HERE / "holds.json").exists() else {"under": {}}


def held():
    G = {k: {a: tuple(b) if isinstance(b, list) else b for a, b in v.items()} for k, v in HOLDS.items()}
    return LH.Held(GAME, str(CLIPS), F, np.eye(4), grips={"under": LH.Grip(under, under, **G["under"])}, holds={"Idle1": {"under": [0]}}, pin=True)


def weights(ev, f):
    return {"under": ease(f, ON[ev]) if ev in ON else 0.0}


REST = {"cock": np.array([[1.0, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [0, M.PIN[1] * 1e-3, M.PIN[0] * 1e-3, 1]])}
DRUM = np.array([-3.0, -5.0, M.DZ - 96.5]) * 1e-3                           # our drum against the game's: hand and drum move by that much
MAG = [(3, 0), (8, 1), (66, 1), (72, 0)]


# ---- aiming: gun and arms turned together until our line of sight is the eye's
norm = lambda a: a[:3, :3] / np.linalg.norm(a[:3, :3], axis=1)[:, None]
EYE_Z = -205.4                                                            # the eye when the game's gun is aimed, on the gun (mm)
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
    m.clear(("Reload",), grid=((-96, 24), (-96, 60), (-72, 60)), cache=HERE / "work" / "detours.json", after=(HERE / "left.json", __file__))
    pull = [(0, 1), (3, 1), (7, 0)]
    fj = HERE / "fingers.json"
    tmp = HERE / "work" / "made"
    shutil.rmtree(tmp, ignore_errors=True)
    tmp.mkdir(parents=True)
    done = OC.make(tmp, GAME, {"cock": (0, M.PIN[1] * 1e-3, M.PIN[0] * 1e-3)}, pull=(PULL, 1.0, 1), squeeze={e: pull for e in ("Shot", "AimShot")}, left=lambda ev, f, turned: m.left(ev, f, turned) + (DRUM * ease(f, MAG) if ev == "Reload" else 0), left_bend=m.bend, fingers=fj if fj.exists() else None, flip=F,
                   grip=(0, -.026, -.250), firm=True, still=1.0, shift=lambda ev, f: AIMED * aimed(ev, f), tilt=tilt, src=CLIPS)
    for f in tmp.iterdir():
        shutil.copy2(f, Path(out) / f.name)
    return done


if __name__ == "__main__":
    if "left" in sys.argv:
        LH.fit(held, HERE / "left.json")
    if "fit" in sys.argv:
        HF.fit(spec, HERE / "fingers.json")
    if "make" in sys.argv:
        print(*make(config.BUILD_PACK_DIR / "Models"))
