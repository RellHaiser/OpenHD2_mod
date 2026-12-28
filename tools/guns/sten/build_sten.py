"""build_sten.py [mk2] [mk2s] [mk5] [mk6s] : the finished Stens in build/pack (models, textures, own clips). Before it: `py -3 tools/bake_all.py st_mk2 st_mk2s st_mk5 st_mk6s`, paint (ST_VARIANT=... tools/paint.py sten.py work/st_<variant>_{fpv,world}_maps.npz ....bmp),
`sten_clips.py left fit` when stock, grip or magazine changed. Mk 2 and Mk 2(S) replace the game's (items 21, 22); Mk 5 and Mk 6(S) are new: models w_stenmk5(fpv), w_stenmk6s(fpv), clips #FPVSt5."""
import os
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
if "ST_VARIANT" not in os.environ:
    for v in [a for a in sys.argv[1:] if a in ("mk2", "mk2s", "mk5", "mk6s")] or ["mk2", "mk2s", "mk5", "mk6s"]:
        r = subprocess.run([sys.executable, "-B", __file__], env={**os.environ, "ST_VARIANT": v})
        if r.returncode:
            sys.exit(r.returncode)
    sys.exit()
sys.path[:0] = [str(HERE)]
import numpy as np
import sten as M
import sten_clips as C

import config
import hd2_4ds as h4
import weapon_kit as wk

W, SRC = HERE / "work", C.ORIG
MO, MA = config.BUILD_PACK_DIR / "Models", config.BUILD_PACK_DIR / "Maps"
FPV, WORLD, TF, TW, RIG, RIGW = {"mk2": ("w_stenfpv.4ds", "w_sten.4ds", "W_STENFPV.BMP", "W_STENW.BMP", "w_stenfpv.4ds", "w_sten.4ds"), "mk2s": ("w_s_stenFPV.4ds", "w_stensil.4ds", "W_S_STENFPV.BMP", "W_STENSILW.BMP", "w_s_stenFPV.4ds", "w_stensil.4ds"),
                                 "mk5": ("w_stenmk5fpv.4ds", "w_stenmk5.4ds", "W_STENMK5FPV.BMP", "W_STENMK5W.BMP", "w_stenfpv.4ds", "w_sten.4ds"), "mk6s": ("w_stenmk6sfpv.4ds", "w_stenmk6s.4ds", "W_STENMK6SFPV.BMP", "W_STENMK6SW.BMP", "w_s_stenFPV.4ds", "w_stensil.4ds")}[M.VAR]
clip = lambda x, y, z: (M.XC - x * 1e-3, y * 1e-3, -z * 1e-3)
PORT = M.S0 + 36                                                        # where the cases come out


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
    put(MA, TF).write_bytes((W / f"st_{M.VAR}_fpv.bmp").read_bytes())
    print("clips", C.BASE, *C.make(MO))
    out = put(MO, FPV)
    c = wk.graft_fpv(wk._find_ci(SRC, RIG), W / f"st_{M.VAR}_fpv.npz", TF, out, C.BASE + "Idle1", models_dir=MO,
                     dummies={"blsdum": clip(0, M.AX, M.MUZ + 3), "flash": clip(0, M.AX, M.MUZ + 20), "cardum": clip(22, M.AX + 2, PORT), "shdum": clip(0, M.AX, M.Z(140))})
    print(M.VAR, "first person", c, "vertices", sum(v for v, _ in c.values()), "triangles", sum(t for _, t in c.values()))
    same(out)


def world():
    put(MA, TW).write_bytes((W / f"st_{M.VAR}_world.bmp").read_bytes())
    rig = h4.load(str(wk._find_ci(SRC, RIGW)))
    m = rig["materials"][0]
    m["diffuse_map"] = TW
    if m["flags"] & h4.MTL_ENVMAP:
        m["flags"] &= ~h4.MTL_ENVMAP
        m.pop("env_ratio", None); m.pop("env", None)
    z = np.load(W / f"st_{M.VAR}_world.npz")
    root = rig["frames"][0]
    root["name"] = M.ROOTS[M.VAR]
    at = np.array([-1.0, 62.5 - M.AX, WZ - M.ZT]) * 1e-3                                                 # the game's bore, and our trigger where its is: the man's right hand holds it there
    X = np.eye(4); X[3, :3] = at
    n = []
    for name, fr in ((M.ROOTS[M.VAR], root), ("mag3", next(f for f in rig["frames"] if f["name"] == "mag3"))):
        L = [(wk.xform_verts(z[f"v|{name}|{k}"].astype(float), X), z[f"f|{name}|{k}"].astype(int)) for k in range(4)]
        if name == "mag3":
            a = L[0][0][:, :3]
            c = np.r_[float(fr["pos"][0]), (a[:, 1].min() + a[:, 1].max()) / 2, (a[:, 2].min() + a[:, 2].max()) / 2]
            for v, _ in L:
                v[:, :3] -= c
            fr["pos"], fr["rot"], fr["scale"] = tuple(map(float, c)), (0.0, 0.0, 0.0, 1.0), (1.0, 1.0, 1.0)
        fr["instance"], fr["lods"] = 0, [wk._pack_lod(d, v, f, 1) for d, (v, f) in zip((25.0, 144.0, 625.0, 0.0), L)]
        n.append([len(v) for v, _ in L])
    for fr in rig["frames"]:
        p = {"blsdum": (0, M.AX, M.MUZ + 3), "cardum": (22, M.AX + 2, PORT), "flash": (0, M.AX, M.MUZ + 180), "shdum": (0, M.AX, M.Z(140))}.get(fr["name"].lower())
        if p:
            fr["pos"] = tuple(float(q) for q in (np.array(p) * 1e-3 + at))
        if fr["name"] == "LW":                                                                           # the man's left hand holds the magazine: it goes back with ours
            fr["pos"] = (fr["pos"][0], fr["pos"][1], float(fr["pos"][2] + ((M.MZ0 + M.MZ1) / 2 * 1e-3 + at[2]) - GMAG))
    out = put(MO, WORLD)
    h4.save(rig, str(out))
    same(out)
    print(M.VAR, "carried: gun", n[0], "magazine", n[1])


WZ, GMAG = 104.0, .355 if not M.SIL else .342                            # the game's carried Sten: its trigger's place along the gun, its magazine's

if __name__ == "__main__":
    for half in ("fpv", "world"):                                        # a texture older than the shape it belongs to looks like a jumble
        assert (W / f"st_{M.VAR}_{half}.bmp").stat().st_mtime > (W / f"st_{M.VAR}_{half}_maps.npz").stat().st_mtime, f"paint st_{M.VAR}_{half} first"
    fpv()
    world()
