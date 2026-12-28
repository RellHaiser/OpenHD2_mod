"""knife_clips.py : the hand of the game's #FPVKnife clips laid on our knives, whose grips are as thick as real ones (21 to 22 mm; the game's 16). One hold for both knives, they share the clips. knife_clips.py fit -> fingers.json; make(OUT) writes the clips.
The fit is left_hand's (it moves the hand and bends the fingers until the skin lies on the thing) with right and left swapped."""
import functools
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.dont_write_bytecode = True
sys.path[:0] = [str(HERE), str(ROOT)]
import config

config.setup_sys_path()
import left_hand as LH
import knives as K
import numpy as np
import own_clips as OC
import weapon_kit as wk

BASE, CLIPS = "#FPVKnife", config.UNPACKED_MODELS_DIR
swap = lambda n: n.replace(" r ", " # ").replace(" l ", " r ").replace(" # ", " l ")


def grips(q):
    """The thicker of both grips at every height, with the guard: round, 10.9 mm thick at the thickest; the German one is flatter on its sides."""
    FR = np.interp(q[:, 2], [-65, -58, -50, -42, -30, -20, -8, 10, 25, 40, 52, 60], [7.5, 8.8, 6.6, 6.5, 7.8, 8.9, 10.4, 11.1, 11.1, 10.2, 9.0, 8.2])
    r = np.hypot(q[:, 0], q[:, 1]) - FR
    y0, y1 = -10.2, np.interp(q[:, 2], [-64, -54, -44, -30, 5, 25, 55, 62], [15.5, 16.4, 13.2, 11.0, 12.6, 11.2, 9.8, 11.4])
    e = (np.abs(q[:, 0] / 10.5) ** 2.7 + np.abs((q[:, 1] - (y0 + y1) / 2) / ((y1 - y0) / 2)) ** 2.7) ** (1 / 2.7)
    s = np.maximum(np.maximum((e - 1) * 10.6, q[:, 2] - 62), -66 - q[:, 2])
    g = np.maximum(np.abs(q[:, 2] - 62.4) - 1.4, (np.hypot(q[:, 0] / 9.0, q[:, 1] / 25.0) - 1) * 10)
    return np.minimum.reduce([.5 * (np.maximum(r, -67 - q[:, 2]) + s), g])


@functools.lru_cache(None)
def mirrored():
    """left_hand reads its bones by name: the right hand under the left one's."""
    skin, clip = LH.skin_of, wk.pose_clip
    low, w, P, j, wt, par, inv = skin()
    v, f, _, par_, inv_, vj, names, _ = LH.HD.load(LH.HF.HANDS)
    low = [swap(n.lower()) for n in names]
    w = np.array(["" if a == 0 else low[a - 1] for a in vj[:, 0]])
    own = np.nonzero((np.char.find(w, " l finger") >= 0) | (np.char.find(w, "l hand") >= 0))[0]
    r = low, w[own], np.c_[v[own, :3], np.ones(len(own))], vj[own, 0], vj[own, 1] / 256.0, np.r_[0, par_], inv_
    LH.skin_of = lambda: r

    def pose(name, f, models_dir=None):
        N, n = clip(name, f, models_dir=models_dir)
        return {swap(k.lower()): x for k, x in N.items()}, n
    LH.wk.pose_clip = pose
    return clip


def held():
    mirrored()
    return LH.Held(BASE, str(CLIPS), np.eye(4), np.eye(4), grips={"grip": LH.Grip(grips, None, turn=.10, sig=(5, 5, 4), foot=(0, 0, 0))}, holds={"Idle1": {"grip": [0]}})


def fit():
    LH.fit(held, HERE / "work" / "fit.json")
    x = json.loads((HERE / "work" / "fit.json").read_text())["Idle1"]["grip"]["0"]
    off, b = LH.split(np.array(x), (0, 0, 0))
    (HERE / "fingers.json").write_text(json.dumps({"off": (off * 1e3).round(4).tolist(), **{k: np.round(np.array(v, float), 5).tolist() for k, v in b.items()}}, indent=1))


def make(out):
    rest = wk.rel_pose(BASE + "Idle1", 0, models_dir=CLIPS)[0]["bip01 r hand"]

    def free(ev, f):
        """How far the clip's hand is off the grip (it draws the knife by its blade in Arm)."""
        a = float(np.linalg.norm((wk.rel_pose(BASE + ev, f, models_dir=CLIPS)[0]["bip01 r hand"] - rest)[3, :3])) * 1e3
        t = min(max((a - 14) / 30, 0.0), 1.0)
        return t * t * (3 - 2 * t), np.zeros(3)
    return OC.make(out, BASE, {}, fingers=HERE / "fingers.json", grip=(0, 0, 0), firm=True, still=1.0, free=free, src=CLIPS)


if __name__ == "__main__":
    if "fit" in sys.argv:
        fit()
