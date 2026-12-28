"""build_thompson.py [m1a1] [m1928] : the finished Thompsons in build/pack (models, textures, own clips). Before it: `py -3 tools/bake_all.py th_m1a1 th_m1928`, paint (TH_VARIANT=... tools/paint.py thompson.py work/th_<variant>_{fpv,world}_maps.npz ....bmp),
`thompson_clips.py left fit` when grip, fore-end or magazine changed. The M1928A1 is new: w_thom28 / w_thom28fpv on the M1A1's rig, clips #FPVTh28."""
import os
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
if "TH_VARIANT" not in os.environ:
    for v in [a for a in sys.argv[1:] if a in ("m1a1", "m1928")] or ["m1a1", "m1928"]:
        r = subprocess.run([sys.executable, "-B", __file__], env={**os.environ, "TH_VARIANT": v})
        if r.returncode:
            sys.exit(r.returncode)
    sys.exit()
sys.path[:0] = [str(HERE)]
import numpy as np
import thompson as M
import thompson_clips as C

import config
import hd2_4ds as h4
import weapon_kit as wk

W, SRC = HERE / "work", C.ORIG
MO, MA = config.BUILD_PACK_DIR / "Models", config.BUILD_PACK_DIR / "Maps"
FPV, WORLD, TF, TW = ("w_thomFPV.4ds", "w_thom.4ds", "W_THOMFPV.BMP", "W_THOMW.BMP") if M.M1 else ("w_thom28fpv.4ds", "w_thom28.4ds", "W_THOM28FPV.BMP", "W_THOM28W.BMP")
NOSE = M.Z(M.W(1565, 0)[0]) if M.M1 else M.Z(M.S(1251, 0)[0])
clip = lambda x, y, z: (M.XC + x * 1e-3, y * 1e-3, z * 1e-3)


def same(f):
    t = W / "rt.tmp"
    h4.save(h4.load(str(f)), str(t))
    assert t.read_bytes() == f.read_bytes(), f
    t.unlink()


def put(name, f):
    """Writes over the file of that name whatever its capitals are."""
    old = [p for p in MO.iterdir() if p.name.lower() == name.lower()]
    for p in old:
        if p.name != name:
            p.rename(MO / name)
    return MO / name


def fpv():
    (MA / TF).write_bytes((W / f"th_{M.VAR}_fpv.bmp").read_bytes())
    print("clips", C.BASE, *C.make(MO))
    out = put(FPV, None)
    c = wk.graft_fpv(wk._find_ci(SRC, "w_thomFPV.4ds"), W / f"th_{M.VAR}_fpv.npz", TF, out, C.BASE + "Idle1", models_dir=MO,
                     dummies={"blsdum": clip(0, M.AX, NOSE + 3), "flash": clip(0, M.AX, NOSE + 16), "cardum": clip(8, 102, M.Z(825)), "shdum": clip(0, M.AX, -38.6)})
    rig = h4.load(str(out))
    rig["materials"][1]["diffuse_map"] = TF
    h4.save(rig, str(out))
    print(M.VAR, "first person", c, "vertices", sum(v for v, _ in c.values()), "triangles", sum(t for _, t in c.values()))
    same(out)


def world():
    (MA / TW).write_bytes((W / f"th_{M.VAR}_world.bmp").read_bytes())
    rig = h4.load(str(wk._find_ci(SRC, "w_thom.4ds")))
    m = rig["materials"][0]
    m["diffuse_map"] = TW
    if m["flags"] & h4.MTL_ENVMAP:
        m["flags"] &= ~h4.MTL_ENVMAP
        m.pop("env_ratio", None); m.pop("env", None)
    z = np.load(W / f"th_{M.VAR}_world.npz")
    root = rig["frames"][0]
    root["name"] = M.ROOTS[M.VAR]
    at = np.array([-1.0, 79.7 - M.AX, 577.7 - M.Z(M.W(1565, 0)[0])]) * 1e-3                              # the game's bore at y = 79.7, its muzzle at z = 577.7: grip and butt then lie within a few mm of the game's
    X = np.eye(4); X[3, :3] = at
    n = []
    for name, fr in ((M.ROOTS[M.VAR], root), ("mag1", next(f for f in rig["frames"] if f["name"] == "mag1"))):
        L = [(wk.xform_verts(z[f"v|{name}|{k}"].astype(float), X), z[f"f|{name}|{k}"].astype(int)) for k in range(4)]
        if name == "mag1":
            old, a = np.array(fr["pos"], float), L[0][0][:, :3]
            c = np.r_[(a[:, 0].min() + a[:, 0].max()) / 2, old[1], (a[:, 2].min() + a[:, 2].max()) / 2]
            for v, _ in L:
                v[:, :3] -= c
            fr["pos"], fr["rot"], fr["scale"] = tuple(map(float, c)), (0.0, 0.0, 0.0, 1.0), (1.0, 1.0, 1.0)
        fr["instance"], fr["lods"] = 0, [wk._pack_lod(d, v, f, 1) for d, (v, f) in zip((25.0, 144.0, 625.0, 0.0), L)]
        n.append([len(v) for v, _ in L])
    for fr in rig["frames"]:
        p = {"blsdum": (0, M.AX, NOSE + 3), "cardum": (8, 102, M.Z(825)), "flash": (0, M.AX, NOSE + 198)}.get(fr["name"].lower())
        if p:
            fr["pos"] = tuple(float(q) for q in (np.array(p) * 1e-3 + at))
    out = put(WORLD, None)
    h4.save(rig, str(out))
    same(out)
    print(M.VAR, "carried: gun", n[0], "magazine", n[1])


if __name__ == "__main__":
    fpv()
    world()
