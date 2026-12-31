"""on_bren.py : lays the ZB 26's hands where our Bren Mk 1's are, so that both guns can share the Bren's clips, as the game's own FpvAnims.sav has it: the ZB 26 stands, fires, is drawn and put away with #FPVBrenIdle1up,
Shot, Arm and Disarm, and has clips of its own for aiming and reloading only (#FPVZ26Aim, AimShot, Daim, Reload). So it needs no table of ours.

    on_bren.py [MODELS]      into this folder with the Bren's finished clips and w_26ZBfpv.4ds (build/pack/Models if none is given): the ZB 26's four clips, the Bren's reload, the model's trigger

source/ has what it begins with: all eight clips of the ZB 26 in a hold of its own (zb26_clips.py make writes them; the Type 99 and the Breda 30 are made from them too), and the Bren's reload from when its left hand lay
112 mm further forward. Its middle, the way to the magazine and the handle, stays as it was; start and end are laid on the hold of now.

Both guns have the same bore, magazine and cocking handle in their clips. What differs: the hands (the Bren's hold fits the ZB 26 as it lies: bren_clips.py, `both`), and the trigger, whose frame lies 10 mm higher in the
Bren's clips: the mesh is moved the other way in it."""
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SOURCE = HERE / "source"
sys.dont_write_bytecode = True
sys.path[:0] = [str(ROOT)]
import config

config.setup_sys_path()
import hd2_4ds as h4
import hd2_5ds as h5
import numpy as np
import own_clips as OC
import weapon_kit as wk

ZB, BREN = "#FPVZ26", "#FPVBren"
MODEL = "w_26ZBfpv.4ds"
# how much a hand holds the gun, by frame; the rest is the clip's own way to the magazine and the handle
HOLDS = {"Reload": {"l": [(0, 1), (5, 0), (37, 0), (45, 1)], "r": [(34, 1), (35, 0), (53, 0), (54, 1)]}}
BREN_RELOAD = {"l": [(0, 1), (4, 0), (62, 0), (76, 1)]}
BREN_WAY = {"l": {1: (0, -17, 0), 2: (0, -24, 0), 3: (0, -17, 0), 4: (0, -6, 0)}}          # below the gun on its way to the magazine


def ease(f, k):
    t = float(np.interp(f, *zip(*k)))
    return t * t * (3 - 2 * t)


def world(folder, clip, f):
    return {k.lower(): v for k, v in wk.pose_clip(clip, f, models_dir=folder)[0].items()}


def quat(m):
    return np.array(wk.quat(m[:3, :3]), float)


def lay(folder, clip, hold, holds, trigger=None, way={}):
    """The clip of source/, into the folder, with the arms of `hold` (frame -> pose) while they hold the gun. trigger: the place of the frame `cock`; way: {side: {frame: mm}}, how far the hand goes round something there, in the gun's axes."""
    f4, f5 = SOURCE / (clip + ".4ds"), SOURCE / (clip + ".5DS")
    m, a = h4.load(str(f4)), h5.load(str(f5))
    up = {q["name"].lower(): (m["frames"][q["parent"] - 1]["name"].lower() if q["parent"] else None) for q in m["frames"]}
    keys, names = {o["name"].lower(): OC.keys_of(a, o) for o in a["objects"]}, {q["name"].lower(): q["name"] for q in m["frames"]}
    names.update({o["name"].lower(): o["name"] for o in a["objects"]})
    W, H = [world(SOURCE, clip, f) for f in range(a["frames"] + 1)], [hold(f) for f in range(a["frames"] + 1)]
    for side, when in holds.items():
        for b in [q for q in W[0] if q.startswith("bip01 %s " % side)]:
            root, rot, pos = b.endswith("clavicle"), [], []                  # the arm hangs on the collar bone: this goes with the gun, the rest keeps the hold's turns
            for f, (w, h) in enumerate(zip(W, H)):
                t = ease(f, when)
                here = w[b] @ np.linalg.inv(w[up[b]])
                want = h[b] @ np.linalg.inv(h["fpv_weapon"]) @ w["fpv_weapon"] @ np.linalg.inv(w[up[b]]) if root else h[b] @ np.linalg.inv(h[up[b]])
                q0, q1 = quat(here), quat(want)
                q = q0 * (1 - t) + (q1 if q0 @ q1 >= 0 else -q1) * t
                rot.append(q / np.linalg.norm(q))
                aside = np.array(way.get(side, {}).get(f, (0, 0, 0))) * 1e-3 @ w["fpv_weapon"][:3, :3] @ np.linalg.inv(w[up[b]][:3, :3])
                pos.append((f, tuple(here[3, :3] * (1 - t) + want[3, :3] * t + aside)))
            k = keys.setdefault(b, {})
            k["rot"] = [(f, tuple(map(float, q))) for f, q in enumerate(OC.steady(rot))]
            if root:
                k["pos"] = pos
    if trigger is not None:
        keys["cock"]["pos"] = [(0, tuple(map(float, trigger)))]
    shutil.copy2(f4, folder / f4.name)
    (folder / f5.name).write_bytes(OC.build(a["frames"], [(names[n], k) for n, k in keys.items()], a["raw"][6:14]))


def trigger_at(folder):
    return wk.rel_pose(BREN + "Idle1up", 0, models_dir=folder)[0]["cock"][3, :3]


def clips(folder):
    folder = Path(folder)
    rest, pin = world(folder, BREN + "Idle1up", 0), trigger_at(folder)
    for ev in ("Aim", "AimShot", "Daim", "Reload"):
        if ev in HOLDS:
            hold = lambda f: rest
        else:                                                                # with the finger on the trigger
            n = wk.rel_pose(BREN + ev, 0, models_dir=folder)[2]
            hold = lambda f, ev=ev, n=n: world(folder, BREN + ev, min(f, n))
        lay(folder, ZB + ev, hold, HOLDS.get(ev, {"l": [(0, 1), (1, 1)], "r": [(0, 1), (1, 1)]}), pin)


def model(folder):
    """The trigger's frame at the Bren's place, its mesh where it was."""
    path = wk._find_ci(Path(folder), MODEL)
    m, pin = h4.load(str(path)), trigger_at(Path(folder))
    fr = next(f for f in m["frames"] if f["name"].lower() == "cock")
    by = np.array(fr["pos"], float) - pin
    for lod in fr["lods"]:
        v = np.frombuffer(lod["vertices"], "<f4").reshape(-1, 8).copy()
        v[:, :3] += by.astype("f4")
        lod["vertices"] = v.tobytes()
    fr["pos"] = tuple(map(float, pin))
    h4.save(m, str(path))
    print("trigger moved in its frame by", (by * 1e3).round(1), "mm")


def bren_reload(folder):
    folder = Path(folder)
    rest = world(folder, BREN + "Idle1up", 0)
    lay(folder, BREN + "Reload", lambda f: rest, BREN_RELOAD, way=BREN_WAY)


if __name__ == "__main__":
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else config.BUILD_PACK_DIR / "Models"
    bren_reload(out)
    clips(out)
    model(out)
