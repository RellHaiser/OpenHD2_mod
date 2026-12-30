"""build_svt40.py [--paint] : the finished SVT-40 in build/pack: models w_svt40(fpv), textures W_SVT40FPV / W_SVT40W, clips #FPVSVT40. The frames are those of the game's M1 Carbine.
Before it: `py -3 tools/bake_all.py svt`; --paint paints first; `svt_clips.py donor left fit way` when stock, guard, magazine or trigger changed."""
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
if "--paint" in sys.argv:
    for half in ("fpv", "world"):
        t = str(HERE / "work" / ("svt40_" + half))
        r = subprocess.run([sys.executable, "-B", str(HERE.parents[1] / "tools/paint.py"), str(HERE / "svt40.py"), t + "_maps.npz", t + ".bmp"], capture_output=True, text=True)
        if r.returncode:
            sys.exit(r.stderr[-1500:])
        print(half, r.stdout.strip()[-60:])
sys.path[:0] = [str(HERE)]
import numpy as np
import svt40 as M
import svt_clips as C

import config
import hd2_4ds as h4
import weapon_kit as wk

W, SRC, V = HERE / "work", C.STOCK, M.TAG
MO, MA = config.BUILD_PACK_DIR / "Models", config.BUILD_PACK_DIR / "Maps"
FPV, WORLD, TF, TW = "w_svt40fpv.4ds", "w_svt40.4ds", "W_SVT40FPV.BMP", "W_SVT40W.BMP"
PORT = M.Z(505)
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


def ours(materials, tex):
    for m in materials:
        if not m["diffuse_map"].upper().startswith(("00", "FLASH")):
            m["diffuse_map"] = tex
            if m["flags"] & h4.MTL_ENVMAP:
                m["flags"] &= ~h4.MTL_ENVMAP
                m.pop("env_ratio", None); m.pop("env", None)


def fpv():
    put(MA, TF).write_bytes((W / f"{V}_fpv.bmp").read_bytes())
    print("clips", *C.make(MO))
    out = put(MO, FPV)
    c = wk.graft_fpv(wk._find_ci(SRC, "w_m1carabFPV.4ds"), W / f"{V}_fpv.npz", TF, out, C.NAME + "Idle1", models_dir=MO,
                     dummies={"blsdum": mm(0, M.AX, M.MUZ + 3), "flash": mm(0, M.AX, M.MUZ + 14), "cardum": mm(12, M.AX + 16, PORT), "shdum": mm(0, M.AX, 81.6)})
    rig = h4.load(str(out))
    ours(rig["materials"], TF)
    h4.save(rig, str(out))
    print(V, "first person", c, "vertices", sum(v for v, _ in c.values()), "triangles", sum(t for _, t in c.values()))
    same(out)


def world():
    put(MA, TW).write_bytes((W / f"{V}_world.bmp").read_bytes())
    rig = h4.load(str(wk._find_ci(SRC, "w_m1carab.4ds")))
    ours(rig["materials"][:2], TW)
    z = np.load(W / f"{V}_world.npz")
    root = rig["frames"][0]
    root["name"] = M.ROOT
    at = np.array([0.0, -1.0, 4.0]) * 1e-3                               # our trigger where the Carbine's is: the soldier's right hand lies there
    X = np.eye(4); X[3, :3] = at
    n = []
    for name, fr in ((M.ROOT, root), ("mag1", next(f for f in rig["frames"] if f["name"] == "mag1"))):
        L = [(wk.xform_verts(z[f"v|{name}|{k}"].astype(float), X), z[f"f|{name}|{k}"].astype(int)) for k in range(4)]
        if name == "mag1":
            a = L[0][0][:, :3]
            c = (a.min(0) + a.max(0)) / 2; c[0] = 0
            for v, _ in L:
                v[:, :3] -= c
            fr["pos"], fr["rot"], fr["scale"] = tuple(map(float, c)), (0.0, 0.0, 0.0, 1.0), (1.0, 1.0, 1.0)
        fr["instance"], fr["lods"] = 0, [wk._pack_lod(d, v, f, 1) for d, (v, f) in zip((25.0, 144.0, 625.0, 0.0), L)]
        n.append([len(v) for v, _ in L])
    for fr in rig["frames"]:
        p = {"blsdum": (0, M.AX, M.MUZ + 3), "cardum": (12, M.AX + 14, PORT), "flash": (0, M.AX, M.MUZ + 118), "shdum": (0, M.AX, 87.0)}.get(fr["name"].lower())
        if p:
            fr["pos"] = tuple(float(q) for q in np.array(p) * 1e-3 + at)
    out = put(MO, WORLD)
    h4.save(rig, str(out))
    same(out)
    print("carried: gun", n[0], "magazine", n[1])


if __name__ == "__main__":
    for half in ("fpv", "world"):
        assert (W / f"{V}_{half}.bmp").stat().st_mtime > (W / f"{V}_{half}_maps.npz").stat().st_mtime, f"paint {half} first"
    fpv()
    world()