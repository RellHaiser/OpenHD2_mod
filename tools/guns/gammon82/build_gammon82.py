"""build_gammon82.py : everything of the Gammon bomb (gammon82.py): w_gammon82.4ds, w_gammon82FPV.4ds, their textures and the five first-person animations, into HD2_BUILD.

    python build_gammon82.py                 all, from the shape on
    python build_gammon82.py --hands         lays the hands anew as well (hold_*.json are in the repository, so this is only for a changed shape)
    python build_gammon82.py --paint-only    repaints and writes the files, from the last bake
    python build_gammon82.py --paint-only --maps    ... with the normal and specular maps for OpenHD2
"""
import os
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1])]
import config

config.setup_sys_path()
import hd2_4ds as h4
import numpy as np
import weapon_kit as wk

WORK, MODELS, MAPS = HERE / "work", config.BUILD_PACK_DIR / "Models", config.BUILD_PACK_DIR / "Maps"
FPV, WORLD, TEX_FPV, TEX_WORLD = "w_gammon82FPV.4ds", "w_gammon82.4ds", "W_GAMMON82FPV.BMP", "W_GAMMON82W.BMP"
GUN = str(HERE / "gammon82.py")
IN_PALM = (-.024, .010, .027)       # metres. The soldiers' hands are made for the slim No. 69 at the frame's middle: the wide bag would come out through the back of the hand there
GRIP = (-.005, 0.0, .051)            # the dummy RW, which the game puts into the fist after it has turned the model's +z towards the fingertips


def run(*jobs):
    """Runs the commands at the same time and waits for all."""
    P = [subprocess.Popen([str(q) for q in j], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True) for j in jobs]
    for p, j in zip(P, jobs):
        o = p.communicate()[0]
        if p.returncode: sys.exit("%s\n%s" % (j, o[-2000:]))
        print("\n".join(q for q in o.splitlines() if q.startswith(("LOD", "PAINTED", "FIELD", "HOLD", "CLIPS", "LIB"))))


def shape():
    import gammon82 as M
    import sculta as SC
    WORK.mkdir(exist_ok=True)
    for k in range(-1, 4):
        rc, o = SC.run(M.script() if k < 0 else M.script_world(k), str(WORK / (M.TAG + (".glb" if k < 0 else "_lod%d.glb" % k)))); assert rc == 0, o


def main():
    py, bl = sys.executable, [config.BLENDER_EXE, "-b", "--factory-startup"]
    shown = lambda w: ["--maps", WORK / (w + "_shown.npz")] if "--maps" in sys.argv else []
    if "--paint-only" not in sys.argv:
        shape(); run(*[[*bl, "-t", "8", "-P", config.PIPELINE_DIR / "bake.py", "--", GUN, WORK / (w + ".npz"), WORK / (w + "_maps.npz"), n, w] for w, n in (("fpv", 2048), ("world", 1024))])
    if "--hands" in sys.argv:
        run([*bl, "-P", HERE / "gammon82_hands.py", "--", "solid"]); run([py, HERE / "gammon82_hands.py", "lib"]); run([py, HERE / "gammon82_hands.py", "fit"])
    run([py, config.PIPELINE_DIR / "paint.py", GUN, WORK / "fpv_maps.npz", MAPS / TEX_FPV, *shown("fpv")], [py, config.PIPELINE_DIR / "paint.py", GUN, WORK / "world_maps.npz", MAPS / TEX_WORLD, *shown("world")], [py, HERE / "gammon82_clips.py", MODELS])
    if "--maps" in sys.argv:
        run(*[[*bl, "-t", "5", "-P", config.PIPELINE_DIR / "hand_maps.py", "--", WORK / (w + ".npz"), WORK / (w + "_shown.npz"), MAPS / t[:-4], how] for w, t, how in (("fpv", TEX_FPV, "--apart"), ("world", TEX_WORLD, "--specular-only"))])
    n = wk.graft_fpv(config.UNPACKED_MODELS_DIR / "w_No69FPV.4ds", WORK / "fpv.npz", TEX_FPV, MODELS / FPV, "#FPVGammon82Idle1", models_dir=MODELS); print(FPV, n, sum(v for v, _ in n.values()), "vertices")
    z = np.load(WORK / "world.npz")
    n = wk.graft_world(config.UNPACKED_MODELS_DIR / "w_No69.4ds", [(z["v|w_gammon82|%d" % k].astype(float) + np.r_[IN_PALM, np.zeros(5)], z["f|w_gammon82|%d" % k].astype(int)) for k in range(4)], TEX_WORLD, MODELS / WORLD, np.eye(4), (25.0, 144.0, 625.0, 0.0), dummies={"RW": GRIP})
    m = h4.load(str(MODELS / WORLD)); m["frames"][0]["name"] = "w_gammon82"; h4.save(m, str(MODELS / WORLD)); print(WORLD, n)


if __name__ == "__main__": main()
