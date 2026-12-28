"""build_type99.py : the finished Type 99 light machine gun in build/pack (w_type99(fpv), textures, clips #FPVType99), on the rig of the ZB vz. 26. Before it: type99_clips.py both fit, tools/bake_all.py t99, tools/paint.py."""
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE)]
import numpy as np
import type99 as M
import type99_clips as C

import config
import hd2_4ds as h4
import weapon_kit as wk

W, SRC, STEM = HERE / "work", C.ORIG, M.TAG
MO, MA = config.BUILD_PACK_DIR / "Models", config.BUILD_PACK_DIR / "Maps"
FPV, WORLD, TF, TW, RIG, RIGW = "w_type99fpv.4ds", "w_type99.4ds", "W_TYPE99FPV.BMP", "W_TYPE99W.BMP", "w_26ZBfpv.4ds", "w_26ZB.4ds"
PORT, OUT = (19.0, M.AX - 6, 141.0), (0.0, 0.0, .458, .889)             # where the cases leave (the port on the right), and which way: right and up
MUZ = M.MUZ
clip = lambda x, y, z: (x * 1e-3, y * 1e-3, z * 1e-3)


def same(f):
    t = W / ("rt_%s.tmp" % M.TAG)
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
    c = wk.graft_fpv(wk._find_ci(SRC, RIG), W / (STEM + "_fpv.npz"), TF, out, C.BASE + "Idle1", models_dir=MO, part_overrides=C.REST,
                     dummies={"blsdum": clip(0, M.AX, MUZ + 3), "flash": clip(0, M.AX, MUZ + 30), "cardum": clip(*PORT), "shdum": clip(0, M.AX, -30.0)})
    rig = h4.load(str(out))
    for m in rig["materials"]:
        if not m["diffuse_map"].upper().startswith(("00", "FLASH")):
            m["diffuse_map"] = TF
            if m["flags"] & h4.MTL_ENVMAP:
                m["flags"] &= ~h4.MTL_ENVMAP
                m.pop("env_ratio", None); m.pop("env", None)
    next(f for f in rig["frames"] if f["name"].lower() == "cardum")["rot"] = OUT
    h4.save(rig, str(out))
    print(M.TAG, "first person", c, "vertices", sum(v for v, _ in c.values()), "triangles", sum(t for _, t in c.values()))
    same(out)


def world():
    put(MA, TW).write_bytes((W / (STEM + "_world.bmp")).read_bytes())
    rig = h4.load(str(wk._find_ci(SRC, RIGW)))
    for m in rig["materials"]:
        if m["diffuse_map"].upper().startswith(("00", "FLASH")):
            continue
        m["diffuse_map"] = TW
        if m["flags"] & h4.MTL_ENVMAP:
            m["flags"] &= ~h4.MTL_ENVMAP
            m.pop("env_ratio", None); m.pop("env", None)
    z = np.load(W / (STEM + "_world.npz"))
    root = rig["frames"][0]
    root["name"] = M.ROOT
    at = np.array([0.0, 106.5 - M.AX, 18.0]) * 1e-3                      # our trigger where the ZB's is: the man's right hand
    X = np.eye(4); X[3, :3] = at
    n = []
    for name, fr in ((M.ROOT, root), ("mag2", next(f for f in rig["frames"] if f["name"] == "mag2"))):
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
        p = {"blsdum": (0, M.AX, MUZ + 3), "cardum": PORT, "flash": (0, M.AX, MUZ + 140), "shdum": (0, M.AX, -30.0)}.get(fr["name"].lower())
        if p:
            fr["pos"] = tuple(float(q) for q in (np.array(p) * 1e-3 + at))
        if fr["name"].lower() == "cardum":
            fr["rot"] = OUT
        if fr["name"] == "RW":                                              # the grip hangs lower below the trigger than the ZB's
            fr["pos"] = (fr["pos"][0], fr["pos"][1] - .014, fr["pos"][2])
    out = put(MO, WORLD)
    h4.save(rig, str(out))
    same(out)
    print(M.TAG, "carried: gun", n[0], "magazine", n[1])


if __name__ == "__main__":
    for half in ("fpv", "world"):
        assert (W / f"{STEM}_{half}.bmp").stat().st_mtime > (W / f"{STEM}_{half}_maps.npz").stat().st_mtime, f"paint {STEM}_{half} first"
    fpv()
    world()
