"""build_k98k.py [k98] [zf] [--paint] : the finished Karabiner 98k (item 4) and the same with telescope (item 13) in build/pack: models, textures, own clips. They replace the game's; no table is needed.
Before it: `py -3 tools/bake_all.py k98_k98 k98_zf`; --paint paints first; `k98k_clips.py left fit` when stock, guard or trigger changed.
The game's cutscene models CUT98_1af4 and CUT98_2af4 use its texture W_98KFPV.BMP, so ours have names of their own."""
import os
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
if "K98_VARIANT" not in os.environ:
    todo = [a for a in sys.argv[1:] if a in ("k98", "zf")] or ["k98", "zf"]
    if "--paint" in sys.argv:                                            # one after the other, each takes several GB
        for v in todo:
            for half in ("fpv", "world"):
                r = subprocess.run([sys.executable, "-B", str(HERE.parents[1] / "tools/paint.py"), str(HERE / "k98k.py"), str(HERE / f"work/k98_{v}_{half}_maps.npz"), str(HERE / f"work/k98_{v}_{half}.bmp")], env={**os.environ, "K98_VARIANT": v}, capture_output=True, text=True)
                if r.returncode:
                    sys.exit(r.stderr[-1500:])
                print(v, half, r.stdout.strip()[-200:])
    for v in todo:
        r = subprocess.run([sys.executable, "-B", __file__], env={**os.environ, "K98_VARIANT": v})
        if r.returncode:
            sys.exit(r.returncode)
    sys.exit()
sys.path[:0] = [str(HERE)]
import k98k as M
import hood
import k98k_clips as C
import numpy as np

import config
import hd2_4ds as h4
import weapon_kit as wk

W, SRC, V = HERE / "work", C.ORIG, M.VAR
MO, MA = config.BUILD_PACK_DIR / "Models", config.BUILD_PACK_DIR / "Maps"
FPV, WORLD, TF, TW = {"k98": ("w_98KFPV.4ds", "w_98k.4ds", "W_K98KFPV.BMP", "W_K98KW.BMP"), "zf": ("w_98ksFPV.4ds", "w_98ks.4ds", "W_K98ZFFPV.BMP", "W_K98ZFW.BMP")}[V]
mm = lambda x, y, z: (x * 1e-3, y * 1e-3, z * 1e-3)


def same(f):
    t = W / ("rt_%s.tmp" % V)
    h4.save(h4.load(str(f)), str(t))
    assert t.read_bytes() == f.read_bytes(), f
    t.unlink()


def put(folder, name):
    for p in folder.iterdir():
        if p.name.lower() == name.lower() and p.name != name:
            p.rename(folder / name)
    return folder / name


def ours(rig, tex):
    for m in rig["materials"]:
        if not m["diffuse_map"].upper().startswith("00"):
            m["diffuse_map"] = tex
            if m["flags"] & h4.MTL_ENVMAP:
                m["flags"] &= ~h4.MTL_ENVMAP
                m.pop("env_ratio", None); m.pop("env", None)


def fpv():
    put(MA, TF).write_bytes((W / f"k98_{V}_fpv.bmp").read_bytes())
    print("clips", *C.make(MO))
    out = put(MO, FPV)
    rest = wk.rel_pose(C.BASE + "Idle1", 0, models_dir=SRC)[0]
    c = wk.graft_fpv(wk._find_ci(SRC, FPV), W / f"k98_{V}_fpv.npz", TF, out, C.BASE + "Idle1", models_dir=MO, part_overrides={k: rest[k] for k in ("ammo", "ramecek", "nabojnice", "kulka")},
                     dummies={"blsdum": mm(0, M.AX, M.MUZ + 3), "flash": mm(0, M.AX, M.MUZ + 27), "shdum": mm(0, M.AX, -198)})
    rig = h4.load(str(out))
    ours(rig, TF)
    for f in rig["frames"]:                                              # the game's safety: in no clip, it stayed in the air when the bolt went back
        if f["name"].lower() == "dzindzik":
            f["instance"], f["lods"] = 0, []
    h4.save(rig, str(out))
    print(V, "first person", c, "vertices", sum(v for v, _ in c.values()), "triangles", sum(t for _, t in c.values()))
    hood.put(MO, MA, FPV[:-4])
    same(out)


def world():
    put(MA, TW).write_bytes((W / f"k98_{V}_world.bmp").read_bytes())
    rig = h4.load(str(wk._find_ci(SRC, WORLD)))
    ours(rig, TW)
    z = np.load(W / f"k98_{V}_world.npz")
    root = rig["frames"][0]
    root["name"] = M.ROOT
    at = np.array([-10.0, 60.0 - M.AX, 287.4]) * 1e-3                    # the game's bore, our trigger where its is
    X = np.eye(4); X[3, :3] = at
    L = [(wk.xform_verts(z[f"v|{M.ROOT}|{k}"].astype(float), X), z[f"f|{M.ROOT}|{k}"].astype(int)) for k in range(4)]
    root["instance"], root["lods"] = 0, [wk._pack_lod(d, v, f, 1) for d, (v, f) in zip((25.0, 144.0, 625.0, 0.0), L)]
    for fr in rig["frames"]:
        p = {"blsdum": (0, M.AX, M.MUZ + 3), "cardum": (12, M.AX + 5, -125), "flash": (0, M.AX, M.MUZ + 113), "shdum": (0, M.AX, -190), "butt": (0, M.YA(100, 290), M.ZA(92))}.get(fr["name"].lower())
        if p:
            fr["pos"] = tuple(float(q) for q in np.array(p) * 1e-3 + at)
    out = put(MO, WORLD)
    h4.save(rig, str(out))
    hood.put(MO, MA, WORLD[:-4])
    same(out)
    print(V, "carried", [(len(v), len(f)) for v, f in L])


if __name__ == "__main__":
    for half in ("fpv", "world"):
        assert (W / f"k98_{V}_{half}.bmp").stat().st_mtime > (W / f"k98_{V}_{half}_maps.npz").stat().st_mtime, f"paint k98_{V}_{half} first"
    fpv()
    world()
