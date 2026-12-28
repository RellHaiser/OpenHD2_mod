"""build_arisaka.py [t38] [t97] [--paint] : the finished Arisakas in build/pack: models, textures, own clips under the game's names (items 12 and 16). No table is needed.
Before it: `py -3 tools/bake_all.py ar_t38 ar_t97`; --paint paints first; `arisaka_clips.py left fit way` (way for t97 too) when stock, guard, trigger, bolt or telescope changed."""
import os
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
if "AR_VARIANT" not in os.environ:
    todo = [a for a in sys.argv[1:] if a in ("t38", "t97")] or ["t38", "t97"]
    if "--paint" in sys.argv:                                            # one after the other, each takes several GB
        for v in todo:
            for half in ("fpv", "world"):
                t = str(HERE / "work" / ("ar_%s_%s" % (v, half)))
                r = subprocess.run([sys.executable, "-B", str(HERE.parents[1] / "tools/paint.py"), str(HERE / "arisaka.py"), t + "_maps.npz", t + ".bmp"], env={**os.environ, "AR_VARIANT": v}, capture_output=True, text=True)
                if r.returncode:
                    sys.exit(r.stderr[-1500:])
                print(v, half, r.stdout.strip()[-60:])
    for v in todo:
        r = subprocess.run([sys.executable, "-B", __file__], env={**os.environ, "AR_VARIANT": v})
        if r.returncode:
            sys.exit(r.returncode)
    sys.exit()
sys.path[:0] = [str(HERE)]
import arisaka as M
import arisaka_clips as C
import numpy as np

import config
import hd2_4ds as h4
import weapon_kit as wk

W, SRC, V = HERE / "work", C.ORIG, M.TAG
MO, MA = config.BUILD_PACK_DIR / "Models", config.BUILD_PACK_DIR / "Maps"
DF, DW, FPV, WORLD, TF, TW = ("w_s_arisFPV.4ds", "w_s_arisaka.4ds", "w_s_arisFPV.4ds", "w_s_arisaka.4ds", "W_AR97FPV.BMP", "W_AR97W.BMP") if M.T97 else ("w_arisFPV.4ds", "w_arisaka.4ds", "w_arisFPV.4ds", "w_arisaka.4ds", "W_AR38FPV.BMP", "W_AR38W.BMP")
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
    put(MA, TF).write_bytes((W / f"{V}_fpv.bmp").read_bytes())
    print("clips", *C.make(MO))
    out = put(MO, FPV)
    c = wk.graft_fpv(wk._find_ci(SRC, DF), W / f"{V}_fpv.npz", TF, out, C.NAME + "Idle1", models_dir=MO, drop_envmap=True, part_overrides=C.REST,
                     dummies={"blsdum": C.G((0, M.AX, M.MUZ + 3)), "flash": C.G((0, M.AX, M.MUZ + 25)), "shdum": C.G((0, M.AX, 210))})
    rig = h4.load(str(out))
    ours(rig, TF)
    h4.save(rig, str(out))
    print(V, "first person", c, "vertices", sum(v for v, _ in c.values()), "triangles", sum(t for _, t in c.values()))
    same(out)


def world():
    put(MA, TW).write_bytes((W / f"{V}_world.bmp").read_bytes())
    rig = h4.load(str(wk._find_ci(SRC, DW)))
    ours(rig, TW)
    z = np.load(W / f"{V}_world.npz")
    root = rig["frames"][0]
    root["name"] = M.ROOT
    at = np.array([-14.9, 37.9 - M.AX, -56.0]) * 1e-3                    # the game's bore; our butt and grip where its are
    X = np.eye(4); X[3, :3] = at
    L = [(wk.xform_verts(z[f"v|{M.ROOT}|{k}"].astype(float), X), z[f"f|{M.ROOT}|{k}"].astype(int)) for k in range(4)]
    root["instance"], root["lods"] = 0, [wk._pack_lod(d, v, f, 1) for d, (v, f) in zip((25.0, 144.0, 625.0, 0.0), L)]
    for fr in rig["frames"]:
        p = {"blsdum": (0, M.AX, M.MUZ + 3), "cardum": (12, M.AX + 5, 205), "flash": (0, M.AX, M.MUZ + 113), "shdum": (0, M.AX, 205), "butt": (0, M.AX - 90, M.B0)}.get(fr["name"].lower())
        if p:
            fr["pos"] = tuple(float(q) for q in np.array(p) * 1e-3 + at)
    out = put(MO, WORLD)
    h4.save(rig, str(out))
    same(out)
    print(V, "carried", [(len(v), len(f)) for v, f in L])


if __name__ == "__main__":
    for half in ("fpv", "world"):
        assert (W / f"{V}_{half}.bmp").stat().st_mtime > (W / f"{V}_{half}_maps.npz").stat().st_mtime, f"paint {half} first"
    fpv()
    world()
