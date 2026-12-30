"""build_carcano.py : the finished Carcano M91/38 (item 433; CAR_VARIANT=amigues: its sniper's, retired; m91: the long rifle; m91sn: its sniper's, item 435) in build/pack: models, textures, own clips (#FPVCarc..., #FPVCarL..., #FPVCarT...). Item, ammunition, picture: the mod's Tables.
Before it: `py -3 tools/bake_all.py car`, then paint.py for car_fpv and car_world; `carcano_clips.py left`, `refit.py`, `carcano_clips.py way` when stock, guard or trigger changed."""
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE)]
import carcano as M
import carcano_clips as C
import numpy as np

import config
import hd2_4ds as h4
import weapon_kit as wk

W, SRC, V, V0 = HERE / "work", C.GAME, M.TAG, M.VAR
MO, MA = (HERE / "retired_amigues" / d if V0 == "amigues" else config.BUILD_PACK_DIR / d for d in ("Models", "Maps"))      # retired 2026-12-30: not in the pack
FPV, WORLD, TF, TW = (M.ROOT + "fpv.4ds", M.ROOT + ".4ds", *{"m38": ("W_CARCFPV.BMP", "W_CARCW.BMP"), "amigues": ("W_CARSNFPV.BMP", "W_CARSNW.BMP"), "m91": ("W_CAR91FPV.BMP", "W_CAR91W.BMP"), "m91sn": ("W_CAR9SFPV.BMP", "W_CAR9SW.BMP")}[V0])
mm = lambda x, y, z: (x * 1e-3, y * 1e-3, z * 1e-3)


def same(f):
    t = W / "rt.tmp"
    h4.save(h4.load(str(f)), str(t))
    assert t.read_bytes() == f.read_bytes(), f
    t.unlink()


def ours(rig, tex):
    for m in rig["materials"]:
        if not m["diffuse_map"].upper().startswith("00"):
            m["diffuse_map"] = tex
            if m["flags"] & h4.MTL_ENVMAP:
                m["flags"] &= ~h4.MTL_ENVMAP
                m.pop("env_ratio", None); m.pop("env", None)


def fpv():
    (MA / TF).write_bytes((W / f"{V}_fpv.bmp").read_bytes())
    print("clips", *C.make(MO))
    out = MO / FPV
    c = wk.graft_fpv(wk._find_ci(SRC, "w_98KFPV.4ds"), W / f"{V}_fpv.npz", TF, out, C.NAME + "Idle1", models_dir=MO, part_overrides=C.REST,
                     dummies={"blsdum": mm(0, M.AX, M.MUZ + 3), "flash": mm(0, M.AX, M.MUZ + 27), "shdum": mm(0, M.AX, -190)})
    rig = h4.load(str(out))
    ours(rig, TF)
    for f in rig["frames"]:                                              # the Kar 98k's safety is in no clip
        if f["name"].lower() == "dzindzik":
            f["instance"], f["lods"] = 0, []
    h4.save(rig, str(out))
    print("first person", c, "vertices", sum(v for v, _ in c.values()), "triangles", sum(t for _, t in c.values()))
    same(out)


def world():
    (MA / TW).write_bytes((W / f"{V}_world.bmp").read_bytes())
    rig = h4.load(str(wk._find_ci(SRC, "w_98k.4ds")))
    ours(rig, TW)
    z = np.load(W / f"{V}_world.npz")
    root = rig["frames"][0]
    root["name"] = M.ROOT
    at = np.array([-10.0, 60.0 - M.AX, 287.4]) * 1e-3                    # as the Kar 98k: the game's bore, our trigger where its is
    X = np.eye(4); X[3, :3] = at
    L = [(wk.xform_verts(z[f"v|{M.ROOT}|{k}"].astype(float), X), z[f"f|{M.ROOT}|{k}"].astype(int)) for k in range(4)]
    root["instance"], root["lods"] = 0, [wk._pack_lod(d, v, f, 1) for d, (v, f) in zip((25.0, 144.0, 625.0, 0.0), L)]
    for fr in rig["frames"]:
        p = {"blsdum": (0, M.AX, M.MUZ + 3), "cardum": (12, M.AX + 5, -145), "flash": (0, M.AX, M.MUZ + 113), "shdum": (0, M.AX, -190), "butt": (0, M.AX + (424.3 - 725) * M.K, M.ZI(M.AX + (424.3 - 725) * M.K) + 4)}.get(fr["name"].lower())
        if p:
            fr["pos"] = tuple(float(q) for q in np.array(p) * 1e-3 + at)
    h4.save(rig, str(MO / WORLD))
    same(MO / WORLD)
    print("carried", [(len(v), len(f)) for v, f in L])


if __name__ == "__main__":
    for half in ("fpv", "world"):
        assert (W / f"{V}_{half}.bmp").stat().st_mtime > (W / f"{V}_{half}_maps.npz").stat().st_mtime, f"paint {half} first"
    fpv()
    world()
