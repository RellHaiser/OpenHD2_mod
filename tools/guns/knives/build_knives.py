"""build_knives.py : both finished knives in build/pack (models, textures, the clips they share). Before it: `py -3 tools/bake_all.py kn_fs kn_ger`, paint (KNIFE=fs|ger tools/paint.py knives.py work/kn_<knife>_{fpv,world}_maps.npz ....bmp), `knife_clips.py fit` when a grip changed.
Both replace the game's: item 57 Fairbairn-Sykes, item 56 the German one. The carried models lie as the game's do (guard and grip in the same place)."""
import os
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
if "KNIFE" not in os.environ:
    for v in ("fs", "ger"):
        r = subprocess.run([sys.executable, "-B", __file__], env={**os.environ, "KNIFE": v})
        if r.returncode:
            sys.exit(r.returncode)
    sys.exit()
sys.path[:0] = [str(HERE)]
import numpy as np
import knives as M
import knife_clips as C

import config
import hd2_4ds as h4
import weapon_kit as wk

W, SRC, STEM = HERE / "work", C.CLIPS, "kn_" + M.VAR
MO, MA = config.BUILD_PACK_DIR / "Models", config.BUILD_PACK_DIR / "Maps"
FPV, WORLD, TF, TW = ("w_cknifefpv.4ds", "w_cknife.4ds", "W_FSFPV.BMP", "W_FSW.BMP") if M.FS else ("w_gerknifeFPV.4ds", "w_gerknife.4ds", "W_GERKFPV.BMP", "W_GERKW.BMP")


def same(f):
    t = W / ("rt_%s.tmp" % M.VAR)
    h4.save(h4.load(str(f)), str(t))
    assert t.read_bytes() == f.read_bytes(), f
    t.unlink()


def put(folder, name):
    for p in folder.iterdir():
        if p.name.lower() == name.lower() and p.name != name:
            p.rename(folder / name)
    return folder / name


def skin_with(rig, tex):
    for m in rig["materials"]:
        m["diffuse_map"] = tex
        if m["flags"] & h4.MTL_ENVMAP:
            m["flags"] &= ~h4.MTL_ENVMAP
            m.pop("env_ratio", None); m.pop("env", None)


def fpv():
    put(MA, TF).write_bytes((W / (STEM + "_fpv.bmp")).read_bytes())
    if M.FS:
        print("clips", C.BASE, *C.make(MO))
    out = put(MO, FPV)
    c = wk.graft_fpv(wk._find_ci(SRC, FPV), W / (STEM + "_fpv.npz"), TF, out, C.BASE + "Idle1", models_dir=MO)
    rig = h4.load(str(out))
    skin_with(rig, TF)
    h4.save(rig, str(out))
    print(M.VAR, "first person", c, "vertices", sum(v for v, _ in c.values()), "triangles", sum(t for _, t in c.values()))
    same(out)


def world():
    put(MA, TW).write_bytes((W / (STEM + "_world.bmp")).read_bytes())
    rig = h4.load(str(wk._find_ci(SRC, WORLD)))
    skin_with(rig, TW)
    z = np.load(W / (STEM + "_world.npz"))
    fr = next(f for f in rig["frames"] if f["name"].lower() == M.ROOT)
    L = [(z[f"v|{M.ROOT}|{k}"].astype(float), z[f"f|{M.ROOT}|{k}"].astype(int)) for k in range(4)]
    fr["instance"], fr["lods"] = 0, [wk._pack_lod(d, v, f, 1) for d, (v, f) in zip((25.0, 144.0, 625.0, 0.0), L)]
    out = put(MO, WORLD)
    h4.save(rig, str(out))
    same(out)
    print(M.VAR, "carried", [len(v) for v, _ in L])


if __name__ == "__main__":
    for half in ("fpv", "world"):
        assert (W / f"{STEM}_{half}.bmp").stat().st_mtime > (W / f"{STEM}_{half}_maps.npz").stat().st_mtime, f"paint {STEM}_{half} first"
    fpv()
    world()
