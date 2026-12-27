"""build_pps43.py : the finished PPS-43 in build/pack (models, textures, own clips). Before it: `py -3 tools/bake_all.py pps`, paint (tools/paint.py pps43.py work/pps_{fpv,world}_maps.npz work/pps_{fpv,world}.bmp),
`pps43_clips.py left fit` when grip or magazine changed. The game's files of this gun are named w_ppsh."""
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE)]
import numpy as np
import pps43 as M
import pps43_clips as C

import config
import hd2_4ds as h4
import weapon_kit as wk

W, SRC = HERE / "work", C.ORIG
MO, MA = config.BUILD_PACK_DIR / "Models", config.BUILD_PACK_DIR / "Maps"
FPV, WORLD, TF, TW = "w_PPShFPV.4ds", "w_ppsh.4ds", "W_PPS43FPV.BMP", "W_PPS43W.BMP"
clip = lambda x, y, z: (M.XC - x * 1e-3, y * 1e-3, -z * 1e-3)                                        # mm in our axes -> the first-person model's
MUZ, PORT = M.Z(1569), M.Z(1005)


def same(f):
    t = W / "rt.tmp"
    h4.save(h4.load(str(f)), str(t))
    assert t.read_bytes() == f.read_bytes(), f
    t.unlink()


def put(folder, name):
    for p in folder.iterdir():
        if p.name.lower() == name.lower() and p.name != name:
            p.rename(folder / name)
    return folder / name


def fpv():
    put(MA, TF).write_bytes((W / "pps_fpv.bmp").read_bytes())
    print("clips", C.BASE, *C.make(MO))
    out = put(MO, FPV)
    c = wk.graft_fpv(wk._find_ci(SRC, FPV), W / "pps_fpv.npz", TF, out, C.BASE + "Idle1", models_dir=MO, part_overrides={"gunlock": wk.rel_pose(C.BASE + "Idle1", 0, models_dir=SRC)[0]["gunlock"]},                    # the bolt is drawn closed, where the game's animation has it at rest
                     dummies={"blsdum": clip(0, M.AX, MUZ + 3), "flash": clip(0, M.AX, MUZ + 12), "cardum": clip(8, M.AX + 11, PORT), "shdum": clip(0, M.AX, -66)})
    print("first person", c, "vertices", sum(v for v, _ in c.values()), "triangles", sum(t for _, t in c.values()))
    same(out)


def world():
    put(MA, TW).write_bytes((W / "pps_world.bmp").read_bytes())
    rig = h4.load(str(wk._find_ci(SRC, WORLD)))
    m = rig["materials"][0]
    m["diffuse_map"] = TW
    if m["flags"] & h4.MTL_ENVMAP:
        m["flags"] &= ~h4.MTL_ENVMAP
        m.pop("env_ratio", None); m.pop("env", None)
    z = np.load(W / "pps_world.npz")
    root = rig["frames"][0]
    at = np.array([0.0, 58.0, 94.0]) * 1e-3                                                                 # our grip where its is, for the man's hands
    X = np.eye(4); X[3, :3] = at
    n = []
    for name, fr in (("w_PPsh", root), ("mag1", next(f for f in rig["frames"] if f["name"] == "mag1"))):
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
        p = {"blsdum": (0, M.AX, MUZ + 3), "cardum": (8, M.AX + 11, PORT), "flash": (0, M.AX, MUZ + 155), "shdum": (0, M.AX, -66)}.get(fr["name"].lower())
        if p:
            fr["pos"] = tuple(float(q) for q in (np.array(p) * 1e-3 + at))
    out = put(MO, WORLD)
    h4.save(rig, str(out))
    same(out)
    print("carried: gun", n[0], "magazine", n[1])


if __name__ == "__main__":
    for half in ("fpv", "world"):
        assert (W / f"pps_{half}.bmp").stat().st_mtime > (W / f"pps_{half}_maps.npz").stat().st_mtime, f"paint pps_{half} first"
    fpv()
    world()
