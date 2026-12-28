"""build_carbine.py [m1] [m1a1] [m2] : the finished Carbines in build/pack (models, textures, own clips). Before it: `py -3 tools/bake_all.py cb_m1 cb_m1a1 cb_m2`, paint (CB_VARIANT=... tools/paint.py carbine.py work/cb_<variant>_{fpv,world}_maps.npz ....bmp),
`carbine_clips.py left fit` when stock, grip or magazine changed. The M1 replaces the game's (item 11, which it calls M1A1); M1A1 (item 409) and M2 (407) are new: models w_m1a1(fpv), w_m2car(fpv), clips #FPVM1Fo and #FPVM2C."""
import os
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
if "CB_VARIANT" not in os.environ:
    for v in [a for a in sys.argv[1:] if a in ("m1", "m1a1", "m2")] or ["m1", "m1a1", "m2"]:
        r = subprocess.run([sys.executable, "-B", __file__], env={**os.environ, "CB_VARIANT": v})
        if r.returncode:
            sys.exit(r.returncode)
    sys.exit()
sys.path[:0] = [str(HERE)]
import numpy as np
import carbine as M
import carbine_clips as C

import config
import hd2_4ds as h4
import weapon_kit as wk

W, SRC = HERE / "work", C.ORIG
MO, MA = config.BUILD_PACK_DIR / "Models", config.BUILD_PACK_DIR / "Maps"
FPV, WORLD, TF, TW = {"m1": ("w_m1carabFPV.4ds", "w_m1carab.4ds", "W_M1CARFPV.BMP", "W_M1CARW.BMP"), "m1a1": ("w_m1a1fpv.4ds", "w_m1a1.4ds", "W_M1A1FOFPV.BMP", "W_M1A1FOW.BMP"), "m2": ("w_m2carfpv.4ds", "w_m2car.4ds", "W_M2CARFPV.BMP", "W_M2CARW.BMP")}[M.VAR]
MUZ, PORT = M.ZA(1986), 178.0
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
    put(MA, TF).write_bytes((W / f"cb_{M.VAR}_fpv.bmp").read_bytes())
    print("clips", C.BASE, *C.make(MO))
    out = put(MO, FPV)
    c = wk.graft_fpv(wk._find_ci(SRC, "w_m1carabFPV.4ds"), W / f"cb_{M.VAR}_fpv.npz", TF, out, C.BASE + "Idle1", models_dir=MO,
                     dummies={"blsdum": clip(0, M.AX, MUZ + 3), "flash": clip(0, M.AX, MUZ + 12), "cardum": clip(9, M.AX + 10, PORT), "shdum": clip(0, M.AX, 81.6)})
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
    put(MA, TW).write_bytes((W / f"cb_{M.VAR}_world.bmp").read_bytes())
    rig = h4.load(str(wk._find_ci(SRC, "w_m1carab.4ds")))
    for m in rig["materials"][:2]:
        m["diffuse_map"] = TW
        if m["flags"] & h4.MTL_ENVMAP:
            m["flags"] &= ~h4.MTL_ENVMAP
            m.pop("env_ratio", None); m.pop("env", None)
    z = np.load(W / f"cb_{M.VAR}_world.npz")
    root = rig["frames"][0]
    root["name"] = M.ROOT
    at = np.array([0.0, 46.5 - M.AX, 4.0]) * 1e-3                        # the game's bore, our trigger and magazine where its are
    X = np.eye(4); X[3, :3] = at
    n = []
    for name, fr in ((M.ROOT, root), ("mag1", next(f for f in rig["frames"] if f["name"] == "mag1"))):
        L = [(wk.xform_verts(z[f"v|{name}|{k}"].astype(float), X), z[f"f|{name}|{k}"].astype(int)) for k in range(4)]
        if name == "mag1":
            a = L[0][0][:, :3]
            c = np.r_[0.0, float(fr["pos"][1]), (a[:, 2].min() + a[:, 2].max()) / 2]
            for v, _ in L:
                v[:, :3] -= c
            fr["pos"], fr["rot"], fr["scale"] = tuple(map(float, c)), (0.0, 0.0, 0.0, 1.0), (1.0, 1.0, 1.0)
        fr["instance"], fr["lods"] = 0, [wk._pack_lod(d, v, f, 1) for d, (v, f) in zip((25.0, 144.0, 625.0, 0.0), L)]
        n.append([len(v) for v, _ in L])
    for fr in rig["frames"]:
        p = {"blsdum": (0, M.AX, MUZ + 3), "cardum": (9, M.AX + 10, PORT), "flash": (0, M.AX, MUZ + 118), "shdum": (0, M.AX, 87.0)}.get(fr["name"].lower())
        if p:
            fr["pos"] = tuple(float(q) for q in (np.array(p) * 1e-3 + at))
    out = put(MO, WORLD)
    h4.save(rig, str(out))
    same(out)
    print(M.VAR, "carried: gun", n[0], "magazine", n[1])


if __name__ == "__main__":
    for half in ("fpv", "world"):
        assert (W / f"cb_{M.VAR}_{half}.bmp").stat().st_mtime > (W / f"cb_{M.VAR}_{half}_maps.npz").stat().st_mtime, f"paint cb_{M.VAR}_{half} first"
    fpv()
    world()
