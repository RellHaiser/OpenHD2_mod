"""build_hafthohlladung.py : everything of the Hafthohlladung (hafthohlladung.py): w_hafthohl.4ds, w_hafthohlFPV.4ds, their textures and the three first-person animations, into HD2_BUILD.

    python build_hafthohlladung.py                 all, from the shape on
    python build_hafthohlladung.py --hands         lays the hand anew as well (hold_handle.json is in the repository, so this is only for a changed shape)
    python build_hafthohlladung.py --paint-only    repaints and writes the files, from the last bake
    python build_hafthohlladung.py --paint-only --maps    ... with the normal and specular maps for OpenHD2
    python build_hafthohlladung.py --paint-only --files-only    writes the models and animations only
"""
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
FPV, WORLD, TEX_FPV, TEX_WORLD = "w_hafthohlFPV.4ds", "w_hafthohl.4ds", "W_HAFTHOHLFPV.BMP", "W_HAFTHOHLW.BMP"
GUN = str(HERE / "hafthohlladung.py")
# Metres in the carried model's axes. On a vehicle the game puts the model's 0 on the hull and turns its +z into it: there are the magnets' poles. In a soldier's hand it turns +z towards the
# fingertips and puts the dummy RW into the fist.
IN_FIST = (.022, 0.0, -.242)


def run(*jobs):
    """Runs the commands at the same time and waits for all."""
    P = [subprocess.Popen([str(q) for q in j], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True) for j in jobs]
    for p, j in zip(P, jobs):
        o = p.communicate()[0]
        if p.returncode: sys.exit("%s\n%s" % (j, o[-2000:]))
        print("\n".join(q for q in o.splitlines() if q.startswith(("LOD", "PAINTED", "FIELD", "HOLD", "CLIPS", "LIB"))))


def shape():
    import hafthohlladung as M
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
        run([*bl, "-P", HERE / "hafthohlladung_hands.py", "--", "solid"]); run([py, HERE / "hafthohlladung_hands.py", "lib"]); run([py, HERE / "hafthohlladung_hands.py", "fit"])
    run(*([] if "--files-only" in sys.argv else [[py, config.PIPELINE_DIR / "paint.py", GUN, WORK / "fpv_maps.npz", MAPS / TEX_FPV, *shown("fpv")], [py, config.PIPELINE_DIR / "paint.py", GUN, WORK / "world_maps.npz", MAPS / TEX_WORLD, *shown("world")]]), [py, HERE / "hafthohlladung_clips.py", MODELS])
    if "--maps" in sys.argv:
        run(*[[*bl, "-t", "5", "-P", config.PIPELINE_DIR / "hand_maps.py", "--", WORK / (w + ".npz"), WORK / (w + "_shown.npz"), MAPS / t[:-4], how] for w, t, how in (("fpv", TEX_FPV, "--apart"), ("world", TEX_WORLD, "--specular-only"))])
    n = wk.graft_fpv(config.UNPACKED_MODELS_DIR / "w_sthndgrFPV.4ds", WORK / "fpv.npz", TEX_FPV, MODELS / FPV, "#FPVHafthohlIdle1", models_dir=MODELS)
    m = h4.load(str(MODELS / FPV)); assert m["frames"][-1]["name"] == "safe"; m["frames"].pop(); h4.save(m, str(MODELS / FPV)); print(FPV, n)                          # without the stick grenade's screw cap
    z = np.load(WORK / "world.npz")
    n = wk.graft_world(config.UNPACKED_MODELS_DIR / "w_No69.4ds", [(z["v|w_hafthohl|%d" % k].astype(float), z["f|w_hafthohl|%d" % k].astype(int)) for k in range(4)], TEX_WORLD, MODELS / WORLD, np.eye(4), (25.0, 144.0, 625.0, 0.0), dummies={"RW": IN_FIST}, root_name="w_hafthohl")
    print(WORLD, n)


if __name__ == "__main__": main()
