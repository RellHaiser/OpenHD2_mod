"""build_revolver.py : the finished revolver in build/pack: w_enfieldfpv, w_enfield, two textures and our copy of the eight clips.
First `py -3 tools/bake_all.py no2` (shapes, bakes); then this (`--no-paint`: textures as they are)."""
import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.dont_write_bytecode = True
sys.path[:0] = [str(HERE), str(ROOT)]
import config

config.setup_sys_path()
import clips
import hd2_4ds as h4
import numpy as np
import revolver as R
import weapon_kit as wk

W, M, T = HERE / "work", config.BUILD_PACK_DIR / "Models", config.BUILD_PACK_DIR / "Maps"
TF, TW = "W_ENFIELDFPV.BMP", "W_ENFIELDW.BMP"


def main():
    if "--no-paint" not in sys.argv:
        for half, t in (("fpv", TF), ("world", TW)):
            r = subprocess.run([sys.executable, "-B", str(config.PIPELINE_DIR / "paint.py"), str(HERE / "revolver.py"), str(W / f"no2_{half}_maps.npz"), str(W / f"no2_{half}.bmp")], capture_output=True, text=True)
            assert r.returncode == 0, r.stderr[-1500:]
            print(r.stdout.strip())
    for half, t in (("fpv", TF), ("world", TW)):
        (T / t).write_bytes((W / f"no2_{half}.bmp").read_bytes())
    print("clips:", *clips.make(M))
    src = config.UNPACKED_MODELS_DIR
    mm = lambda x, y, z: (x * 1e-3, y * 1e-3, z * 1e-3)
    muz = mm(0, R.AX, R.Z(1157))
    fpv = M / "w_enfieldfpv.4ds"
    stock = h4.load(str(wk._find_ci(src, "w_enfieldfpv.4ds")))
    at = {f["name"].lower(): f for f in stock["frames"]}
    par = {n: (stock["frames"][f["parent"] - 1]["name"].lower() if f["parent"] else None) for n, f in at.items()}
    # muzzle and flash hang on the gun or on the barrel: their place is given in the parent's axes
    off = lambda n, p: tuple(np.array(p) - (clips.places()["gunpoint"] if par.get(n) == "gunpoint" else 0))
    dum = {n: off(n, p) for n, p in (("blsdum", muz), ("flash", mm(0, R.AX, R.Z(1157) + 35))) if n in at}
    c = wk.graft_fpv(wk._find_ci(src, "w_enfieldfpv.4ds"), W / "no2_fpv.npz", TF, fpv, clips.BASE + "Idle1", models_dir=M, dummies=dum)
    print("first person", c, "vertices", sum(v for v, _ in c.values()), "triangles", sum(t for _, t in c.values()), "dummies", {n: (par[n], np.round(np.array(v) * 1e3, 1).tolist()) for n, v in dum.items()})
    # carried: the game's carried revolver is its first-person one at 0.7756, moved to the hand
    X = np.diag([.7756, .7756, .7756, 1.0])
    X[3, :3] = (0, .0152, .0430)
    z = np.load(W / "no2_world.npz")
    L = [(z["v|w_enfield|%d" % k].astype(float), z["f|w_enfield|%d" % k].astype(int)) for k in range(4)]
    print("carried", wk.graft_world(wk._find_ci(src, "w_enfield.4ds"), L, TW, M / "w_enfield.4ds", X, dummies={"blsdum": muz}))
    for f in (fpv, M / "w_enfield.4ds"):
        q = h4.load(str(f))
        t = W / "rt.tmp"
        h4.save(q, str(t))
        assert t.read_bytes() == f.read_bytes(), f
        t.unlink()


if __name__ == "__main__":
    main()
