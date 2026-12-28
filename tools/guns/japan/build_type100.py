"""build_type100.py [--clips] : the finished Type 100 in build/pack (models w_type100(fpv), textures, clips #FPVT100). Order of work, all from the repository's top folder:
    tools/guns/japan/shape.py type100 -1 0 1 2 3 (shape alone, seconds), type100_clips.py both fit way make (hands), then
    tools/bake_all.py t100, tools/paint.py, this script, type100_check.py"""
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE)]
import numpy as np
import type100 as M
import type100_clips as C

import config
import hd2_4ds as h4
import weapon_kit as wk

W, SRC = HERE / "work", C.ORIG
MO, MA = config.BUILD_PACK_DIR / "Models", config.BUILD_PACK_DIR / "Maps"
FPV, WORLD, TF, TW = "w_type100fpv.4ds", "w_type100.4ds", "W_TYPE100FPV.BMP", "W_TYPE100W.BMP"
clip = lambda x, y, z: (M.XC - x * 1e-3, y * 1e-3, -z * 1e-3)
PORT = M.Z(420)


def same(f):
    t = W / "rt_t100.tmp"
    h4.save(h4.load(str(f)), str(t))
    assert t.read_bytes() == f.read_bytes(), f
    t.unlink()


def fpv():
    (MA / TF).write_bytes((W / "t100_fpv.bmp").read_bytes())
    if "--clips" in sys.argv:
        print("clips", C.BASE, *C.make(MO))
    out = MO / FPV
    c = wk.graft_fpv(wk._find_ci(SRC, "w_stenfpv.4ds"), W / "t100_fpv.npz", TF, out, C.BASE + "Idle1", models_dir=MO,
                     dummies={"blsdum": clip(0, M.AX, M.MUZ + 3), "flash": clip(0, M.AX, M.MUZ + 20), "cardum": clip(20, M.AX - 6, PORT), "shdum": clip(0, M.AX, M.Z(300))})
    print("first person", c, "vertices", sum(v for v, _ in c.values()), "triangles", sum(t for _, t in c.values()))
    same(out)


AT = np.array([-1.0, 54.0 - M.AX, 95.0 - M.ZT])                         # carried: bore and trigger where the PPSh has them, for its right hand holds this stock too


def world():
    (MA / TW).write_bytes((W / "t100_world.bmp").read_bytes())
    rig = h4.load(str(wk._find_ci(SRC, "w_sten.4ds")))
    m = rig["materials"][0]
    m["diffuse_map"] = TW
    if m["flags"] & h4.MTL_ENVMAP:
        m["flags"] &= ~h4.MTL_ENVMAP
        m.pop("env_ratio", None); m.pop("env", None)
    z = np.load(W / "t100_world.npz")
    fr = {f["name"].lower(): f for f in rig["frames"]}
    root = rig["frames"][0]
    root["name"] = "w_type100"
    X = np.eye(4); X[3, :3] = AT * 1e-3
    n = []
    for name, f in (("w_type100", root), ("mag3", fr["mag3"])):
        L = [(wk.xform_verts(z[f"v|{name}|{k}"].astype(float), X), z[f"f|{name}|{k}"].astype(int)) for k in range(4)]
        if name == "mag3":
            a = L[0][0][:, :3]
            c = (a.min(0) + a.max(0)) / 2
            for v, _ in L:
                v[:, :3] -= c
            f["pos"], f["rot"], f["scale"] = tuple(map(float, c)), (0.0, 0.0, 0.0, 1.0), (1.0, 1.0, 1.0)
        f["instance"], f["lods"] = 0, [wk._pack_lod(d, v, t, 1) for d, (v, t) in zip((25.0, 144.0, 625.0, 0.0), L)]
        n.append([len(v) for v, _ in L])
    for k, p in {"blsdum": (0, M.AX, M.MUZ + 3), "cardum": (20, M.AX - 6, PORT), "flash": (0, M.AX, M.MUZ + 160), "shdum": (0, M.AX, M.Z(300)), "backlink": (-4, M.AX + 1, M.Z(505)), "BUTT": (-2, M.Y(172), M.Z(1230)), "LW": (3, M.AX - 34, C.HOLD_Z + 8), "RW": None}.items():
        if p:
            fr[k.lower()]["pos"] = tuple(float(q) for q in (np.array(p) + AT) * 1e-3)
    spag, thom = ({f["name"]: f for f in h4.load(str(wk._find_ci(MO, g)))["frames"]} for g in ("w_spagin.4ds", "w_thom.4ds"))
    fr["rw"]["pos"], fr["rw"]["rot"] = spag["RW"]["pos"], spag["RW"]["rot"]                          # right hand: our PPSh's
    fr["lw"]["rot"] = thom["LW"]["rot"]                                                             # left: palm up under the fore-end, as on the Thompson
    out = MO / WORLD
    h4.save(rig, str(out))
    same(out)
    print("carried: gun", n[0], "magazine", n[1])


if __name__ == "__main__":
    for half in ("fpv", "world"):                                        # a texture older than the shape it belongs to looks like a jumble
        assert (W / f"t100_{half}.bmp").stat().st_mtime > (W / f"t100_{half}_maps.npz").stat().st_mtime, f"paint t100_{half} first"
    fpv()
    world()
