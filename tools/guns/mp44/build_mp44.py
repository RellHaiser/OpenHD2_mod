"""build_mp44.py : the finished MP 44 in build/pack (models, textures, own clips). Before it: `py -3 tools/bake_all.py mp44`, paint (tools/paint.py mp44.py work/mp44_{fpv,world}_maps.npz work/mp44_{fpv,world}.bmp),
`mp44_clips.py left fit` when grip, housing or magazine changed."""
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE)]
import numpy as np
import mp44 as M
import mp44_clips as C

import config
import hd2_4ds as h4
import weapon_kit as wk

W, SRC = HERE / "work", C.CLIPS
MO, MA = config.BUILD_PACK_DIR / "Models", config.BUILD_PACK_DIR / "Maps"
FPV, WORLD, TF, TW = "w_44mpFPV.4ds", "w_44mp.4ds", "W_MP44FPV.BMP", "W_MP44W.BMP"
MUZ, PORT = M.Z(86), M.Z(975)
clip = lambda x, y, z: (x * 1e-3, y * 1e-3, z * 1e-3)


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
    put(MA, TF).write_bytes((W / "mp44_fpv.bmp").read_bytes())
    print("clips", C.BASE, *C.make(MO))
    out = put(MO, FPV)
    c = wk.graft_fpv(wk._find_ci(SRC, FPV), W / "mp44_fpv.npz", TF, out, C.BASE + "Idle1", models_dir=MO,
                     dummies={"blsdum": clip(0, M.AX, MUZ + 3), "flash": clip(0, M.AX, MUZ + 12), "cardum": clip(17, 95, PORT), "shdum": clip(0, M.AX, -6.0)})
    rig = h4.load(str(out))
    for m in rig["materials"]:
        if not m["diffuse_map"].upper().startswith("FLASH"):
            m["diffuse_map"] = TF
            if m["flags"] & h4.MTL_ENVMAP:
                m["flags"] &= ~h4.MTL_ENVMAP
                m.pop("env_ratio", None); m.pop("env", None)
    h4.save(rig, str(out))
    print("first person", c, "vertices", sum(v for v, _ in c.values()), "triangles", sum(t for _, t in c.values()))
    same(out)


def world():
    put(MA, TW).write_bytes((W / "mp44_world.bmp").read_bytes())
    rig = h4.load(str(wk._find_ci(SRC, WORLD)))
    for m in rig["materials"][:2]:
        m["diffuse_map"] = TW
        if m["flags"] & h4.MTL_ENVMAP:
            m["flags"] &= ~h4.MTL_ENVMAP
            m.pop("env_ratio", None); m.pop("env", None)
    z = np.load(W / "mp44_world.npz")
    root = rig["frames"][0]
    root["name"] = "w_44mp"
    at = np.array([0.0, 77.0 - M.AX, 40.0]) * 1e-3                       # the game's bore, our magazine where its is
    X = np.eye(4); X[3, :3] = at
    n = []
    for name, fr in (("w_44mp", root), ("mag1", next(f for f in rig["frames"] if f["name"] == "mag1"))):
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
        p = {"blsdum": (0, M.AX, MUZ + 3), "cardum": (17, 95, PORT), "flash": (0, M.AX, MUZ + 140), "shdum": (0, M.AX, 20.0)}.get(fr["name"].lower())
        if p:
            fr["pos"] = tuple(float(q) for q in (np.array(p) * 1e-3 + at))
    out = put(MO, WORLD)
    h4.save(rig, str(out))
    same(out)
    print("carried: gun", n[0], "magazine", n[1])


if __name__ == "__main__":
    for half in ("fpv", "world"):
        assert (W / f"mp44_{half}.bmp").stat().st_mtime > (W / f"mp44_{half}_maps.npz").stat().st_mtime, f"paint mp44_{half} first"
    fpv()
    world()
