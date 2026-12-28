"""build_bren.py [mk1] [mk3] : the finished Brens in build/pack (models, textures, own clips). Before it: `py -3 tools/bake_all.py br_mk1 br_mk3`, paint (BREN_VARIANT=... tools/paint.py bren.py work/br_<variant>_{fpv,world}_maps.npz ....bmp),
`bren_clips.py left fit` when handle, grip or magazine changed. The Mk 1 replaces the game's Bren (item 29); the Mk 3 is new: models w_bren3(fpv), clips #FPVBre3."""
import os
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
if "BREN_VARIANT" not in os.environ:
    for v in [a for a in sys.argv[1:] if a in ("mk1", "mk3")] or ["mk1", "mk3"]:
        r = subprocess.run([sys.executable, "-B", __file__], env={**os.environ, "BREN_VARIANT": v})
        if r.returncode:
            sys.exit(r.returncode)
    sys.exit()
sys.path[:0] = [str(HERE)]
import numpy as np
import bren as M
import bren_clips as C

import config
import hd2_4ds as h4
import weapon_kit as wk

W, SRC, STEM = HERE / "work", C.ORIG, "br_" + M.VAR
MO, MA = config.BUILD_PACK_DIR / "Models", config.BUILD_PACK_DIR / "Maps"
FPV, WORLD, TF, TW = ("w_bren3fpv.4ds", "w_bren3.4ds", "W_BREN3FPV.BMP", "W_BREN3W.BMP") if M.M3 else ("w_brenFPV.4ds", "w_bren.4ds", "W_BREN1FPV.BMP", "W_BREN1W.BMP")
MUZ = M.Z(M.MUZ)
clip = lambda x, y, z: (x * 1e-3, y * 1e-3, z * 1e-3)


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


def fpv():
    put(MA, TF).write_bytes((W / (STEM + "_fpv.bmp")).read_bytes())
    print("clips", C.BASE, *C.make(MO))
    out = put(MO, FPV)
    c = wk.graft_fpv(wk._find_ci(SRC, "w_brenFPV.4ds"), W / (STEM + "_fpv.npz"), TF, out, C.BASE + "Idle1", models_dir=MO,
                     dummies={"blsdum": clip(0, M.AX, MUZ + 3), "flash": clip(0, M.AX, MUZ + 30), "cardum": clip(0, M.AX, 132), "shdum": clip(0, M.AX, -30.0)})
    rig = h4.load(str(out))
    for m in rig["materials"]:
        if not m["diffuse_map"].upper().startswith("FLASH"):
            m["diffuse_map"] = TF
            if m["flags"] & h4.MTL_ENVMAP:
                m["flags"] &= ~h4.MTL_ENVMAP
                m.pop("env_ratio", None); m.pop("env", None)
    h4.save(rig, str(out))
    print(M.VAR, "first person", c, "vertices", sum(v for v, _ in c.values()), "triangles", sum(t for _, t in c.values()))
    same(out)


def world():
    put(MA, TW).write_bytes((W / (STEM + "_world.bmp")).read_bytes())
    rig = h4.load(str(wk._find_ci(SRC, "w_bren.4ds")))
    for m in rig["materials"][:3]:
        m["diffuse_map"] = TW
        if m["flags"] & h4.MTL_ENVMAP:
            m["flags"] &= ~h4.MTL_ENVMAP
            m.pop("env_ratio", None); m.pop("env", None)
    z = np.load(W / (STEM + "_world.npz"))
    root = rig["frames"][0]
    root["name"] = WORLD[:-4]
    at = np.array([0.0, 111.5 - M.AX, 18.0]) * 1e-3                      # the game's bore, our grip where its is
    X = np.eye(4); X[3, :3] = at
    n = []
    for name, fr in (("w_bren", root), ("mag2", next(f for f in rig["frames"] if f["name"] == "mag2"))):
        L = [(wk.xform_verts(z[f"v|{name}|{k}"].astype(float), X), z[f"f|{name}|{k}"].astype(int)) for k in range(4)]
        if name == "mag2":
            a = L[0][0][:, :3]
            c = np.r_[0.0, float(fr["pos"][1]), (a[:, 2].min() + a[:, 2].max()) / 2]
            for v, _ in L:
                v[:, :3] -= c
            fr["pos"], fr["rot"], fr["scale"] = tuple(map(float, c)), (0.0, 0.0, 0.0, 1.0), (1.0, 1.0, 1.0)
        fr["instance"], fr["lods"] = 0, [wk._pack_lod(d, v, f, 1) for d, (v, f) in zip((25.0, 144.0, 625.0, 0.0), L)]
        n.append([len(v) for v, _ in L])
    for fr in rig["frames"]:
        p = {"blsdum": (0, M.AX, MUZ + 3), "cardum": (0, M.AX, 132), "flash": (0, M.AX, MUZ + 140), "shdum": (0, M.AX, -30.0)}.get(fr["name"].lower())
        if p:
            fr["pos"] = tuple(float(q) for q in (np.array(p) * 1e-3 + at))
    out = put(MO, WORLD)
    h4.save(rig, str(out))
    same(out)
    print(M.VAR, "carried: gun", n[0], "magazine", n[1])


if __name__ == "__main__":
    for half in ("fpv", "world"):
        assert (W / f"{STEM}_{half}.bmp").stat().st_mtime > (W / f"{STEM}_{half}_maps.npz").stat().st_mtime, f"paint {STEM}_{half} first"
    fpv()
    world()
