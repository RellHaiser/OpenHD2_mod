"""rgd_clips.py : the hand of the game's stick grenade clips (#FPVSTHgran) laid on the RGD-33's handle, 32.6 mm thick (the game's 26), as #FPVRGDgran. rgd_clips.py fit -> fingers_rgd.json; make(OUT) writes the clips.
The hand lies still on the handle in all of them; it lets go at the end of the throw. The fit is left_hand's with right and left swapped (tools/guns/knives/knife_clips.py)."""
import functools
import json
import os
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.dont_write_bytecode = True
sys.path[:0] = [str(HERE), str(ROOT), str(next(p for p in (ROOT / "tools/guns/knives", HERE.parent / "knives") if p.exists()))]
import config

config.setup_sys_path()
os.environ["GREN2_VARIANT"] = "rgd33"
import knife_clips as KC
import left_hand as LH
import more_grenades as G
import numpy as np
import own_clips as OC
import weapon_kit as wk

GAME, BASE = "#FPVSTHgran", "#FPVRGDgran"
STOCK, CLIPS, FJ = config.UNPACKED_MODELS_DIR, HERE / "work" / "clips_rgd", HERE / "fingers_rgd.json"


def donor():
    """The game's clips under our name."""
    CLIPS.mkdir(parents=True, exist_ok=True)
    for f in STOCK.iterdir():
        if f.name.lower().startswith(GAME.lower()):
            shutil.copyfile(f, CLIPS / (BASE + f.name[len(GAME):]))


if not (CLIPS / (BASE + "Idle1.5DS")).exists():
    donor()


def solid(q):
    """Distance to the grenade: handle, bottom band, flange and head, the safety slide."""
    r, y = np.hypot(q[:, 0], q[:, 2]), q[:, 1]

    def cyl(R, a, b):
        d = np.stack([r - R, np.maximum(a - y, y - b)], -1)
        return np.minimum(d.max(1), 0) + np.linalg.norm(np.maximum(d, 0), axis=1)
    cone = np.maximum((r - np.interp(y, [G.Y(424), G.Y(400), G.Y(392)], [17.0, 24.0, 27.5])) * .75, np.maximum(G.Y(424) - y, y - G.Y(384)))
    a = np.arctan2(q[:, 0], -q[:, 2])
    slide = np.maximum(np.maximum(np.abs(q[:, 0] + 1.6) - 4.9, np.abs(y - G.SLIDE_Y) - 4.9), np.where(np.abs(a) < 1.2, r - 19.6, 9.0))
    return np.minimum.reduce([cyl(G.R_H + .25, G.BOT, G.Y(420)), cyl(16.9, G.BOT, G.Y(966)), cone, cyl(G.R_HEAD + 1.0, G.Y(392), G.TOP), slide])


def held():
    KC.mirrored()
    return LH.Held(BASE, str(CLIPS), np.eye(4), np.eye(4), grips={"grip": LH.Grip(solid, None, turn=.12, sig=(6, 5, 6), foot=(3.0, -3.0, 0))}, holds={"Idle1": {"grip": [0]}})


def fit():
    LH.fit(held, HERE / "work" / "fit_rgd.json")
    x = json.loads((HERE / "work" / "fit_rgd.json").read_text())["Idle1"]["grip"]["0"]
    off, b = LH.split(np.array(x), (3.0, -3.0, 0))
    FJ.write_text(json.dumps({"off": (off * 1e3).round(4).tolist(), **{k: np.round(np.array(v, float), 5).tolist() for k, v in b.items()}}, indent=1))


def make(out):
    rest = wk.rel_pose(BASE + "Idle1", 0, models_dir=CLIPS)[0]["bip01 r hand"]

    def free(ev, f):
        """How far the clip's hand is off the handle (end of the throw)."""
        a = float(np.linalg.norm((wk.rel_pose(BASE + ev, f, models_dir=CLIPS)[0]["bip01 r hand"] - rest)[3, :3])) * 1e3
        t = min(max((a - 4) / 20, 0.0), 1.0)
        return t * t * (3 - 2 * t), np.zeros(3)
    return OC.make(out, BASE, {}, fingers=FJ, grip=(0, .012, 0), firm=True, still=1.0, free=free, src=CLIPS)


if __name__ == "__main__":
    if "fit" in sys.argv:
        fit()
    if "make" in sys.argv:
        print(make(config.BUILD_PACK_DIR / "Models"))
