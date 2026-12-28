"""build_mp40.py : the finished MP 40 in build/pack (models, textures, own clips). Before it: `py -3 tools/bake_all.py mp40`, paint (tools/paint.py mp40.py work/mp40_{fpv,world}_maps.npz work/mp40_{fpv,world}.bmp),
`py -3 tools/guns/mp40/mp40_clips.py left fit` when the shape changed."""
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path[:0] = [str(Path(__file__).resolve().parent)]
import mp40 as M
import mp40_clips as C
import numpy as np

import config
import hd2_4ds as h4
import weapon_kit as wk

W = C.HERE / "work"
MO, MA, SRC = config.BUILD_PACK_DIR / "Models", config.BUILD_PACK_DIR / "Maps", config.UNPACKED_MODELS_DIR
clip = lambda x, y, z: (M.XC - x * 1e-3, y * 1e-3, -z * 1e-3)                                        # mm in our axes -> the first-person model's


def same(f):
    t = W / "rt.tmp"
    h4.save(h4.load(str(f)), str(t))
    assert t.read_bytes() == f.read_bytes(), f
    t.unlink()


def fpv():
    (MA / "W_40MPFPV.BMP").write_bytes((W / "mp40_fpv.bmp").read_bytes())
    print("clips:", *C.make(MO))
    out = MO / "w_40mpfpv.4ds"
    c = wk.graft_fpv(wk._find_ci(SRC, "w_40mpfpv.4ds"), W / "mp40_fpv.npz", "W_40MPFPV.BMP", out, C.BASE + "Idle1", models_dir=MO, part_overrides={"gunlock": wk.rel_pose(C.BASE + "Idle1", 0, models_dir=SRC)[0]["gunlock"]},                    # the bolt is drawn closed, where the game's animation has it at rest
                     dummies={"blsdum": clip(0, M.AX, 569), "flash": clip(0, M.AX, 580), "cardum": clip(14, 108, 290), "shdum": clip(0, M.AX, 48)})
    print("first person", c, "vertices", sum(v for v, _ in c.values()), "triangles", sum(t for _, t in c.values()))
    same(out)


def world():
    """The carried model: gun and magazine (mag1) with four levels each, laid on the game's by bore and grip."""
    (MA / "W_40MPW.BMP").write_bytes((W / "mp40_world.bmp").read_bytes())
    rig = h4.load(str(wk._find_ci(SRC, "w_40mp.4ds")))
    m = rig["materials"][0]
    m["diffuse_map"] = "W_40MPW.BMP"
    if m["flags"] & h4.MTL_ENVMAP:
        m["flags"] &= ~h4.MTL_ENVMAP
        m.pop("env_ratio", None); m.pop("env", None)
    z = np.load(W / "mp40_world.npz")
    root = rig["frames"][0]
    at = np.array([.4, 89.8 - M.AX, -5.5]) * 1e-3 - np.array(root["pos"], float)                         # the game's bore at y = 89.8, its muzzle 5.5 mm further back
    X = np.eye(4); X[3, :3] = at
    n = []
    for name, fr in (("w_40mp", root), ("mag1", next(f for f in rig["frames"] if f["name"] == "mag1"))):
        L = [(wk.xform_verts(z[f"v|{name}|{k}"].astype(float), X), z[f"f|{name}|{k}"].astype(int)) for k in range(4)]
        if name == "mag1":
            c = (L[0][0][:, :3].min(0) + L[0][0][:, :3].max(0)) / 2
            old = np.array(fr["pos"], float)
            c = np.r_[c[0], old[1], c[2]]                                                            # the hand takes it at the height of the game's
            for v, _ in L:
                v[:, :3] -= c
            fr["pos"], fr["rot"], fr["scale"] = tuple(map(float, c)), (0.0, 0.0, 0.0, 1.0), (1.0, 1.0, 1.0)
        fr["instance"], fr["lods"] = 0, [wk._pack_lod(d, v, f, 1) for d, (v, f) in zip((25.0, 144.0, 625.0, 0.0), L)]
        n.append([len(v) for v, _ in L])
    for fr in rig["frames"]:
        p = {"blsdum": (0, M.AX, 569), "cardum": (14, 108, 290)}.get(fr["name"].lower())
        if p:
            fr["pos"] = tuple(float(q) for q in (np.array(p) * 1e-3 + at))
    out = MO / "w_40mp.4ds"
    h4.save(rig, str(out))
    same(out)
    print("carried: gun", n[0], "magazine", n[1])


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a or "fpv" in a: fpv()
    if not a or "world" in a: world()
