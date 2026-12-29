"""build_beretta.py : the finished Beretta M1938A (item 436) in build/pack: models, textures, own clips (#FPVBer38...), on the rigs of the game's PPSh. Item, ammunition, picture: the mod's Tables.
Before it: `py -3 tools/bake_all.py b38`, then paint.py for b38_fpv and b38_world; `beretta_clips.py left fit way` when stock, guard or trigger changed."""
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE)]
import beretta as M
import beretta_clips as C
import numpy as np

import config
import hd2_4ds as h4
import weapon_kit as wk

W, SRC = HERE / "work", C.STOCK
MO, MA = config.BUILD_PACK_DIR / "Models", config.BUILD_PACK_DIR / "Maps"
FPV, WORLD, TF, TW = "w_beretta38fpv.4ds", "w_beretta38.4ds", "W_BER38FPV.BMP", "W_BER38W.BMP"
mm = lambda x, y, z: (x * 1e-3, y * 1e-3, z * 1e-3)


def same(f):
    t = W / "rt.tmp"
    h4.save(h4.load(str(f)), str(t))
    assert t.read_bytes() == f.read_bytes(), f
    t.unlink()


def ours(rig, tex):
    for m in rig["materials"]:
        if not m["diffuse_map"].upper().startswith(("00", "FLASH")):      # the muzzle flash keeps its own
            m["diffuse_map"] = tex
            if m["flags"] & h4.MTL_ENVMAP:
                m["flags"] &= ~h4.MTL_ENVMAP
                m.pop("env_ratio", None); m.pop("env", None)


def fpv():
    (MA / TF).write_bytes((W / "b38_fpv.bmp").read_bytes())
    print("clips", C.NAME, *C.make(MO))
    rig = h4.load(str(wk._find_ci(SRC, "w_spaginFPV.4ds")))                                            # the cocking handle's part
    q = next(f for f in rig["frames"] if f["name"].lower() == "gunlock")
    rig["frames"].append({**q, "name": "gunlock01"})
    h4.save(rig, str(W / "rig.4ds"))
    out = MO / FPV
    c = wk.graft_fpv(W / "rig.4ds", W / "b38_fpv.npz", TF, out, C.NAME + "Idle1", models_dir=MO,
                     dummies={"blsdum": mm(0, M.AX, M.MUZ + 3), "flash": mm(0, M.AX, M.MUZ + 12), "cardum": mm(-14, M.AX + 6, M.Z(640)), "shdum": mm(0, M.AX, M.Z(800))})
    rig = h4.load(str(out))
    ours(rig, TF)
    h4.save(rig, str(out))
    print("first person", c, "vertices", sum(v for v, _ in c.values()), "triangles", sum(t for _, t in c.values()))
    same(out)


def world():
    (MA / TW).write_bytes((W / "b38_world.bmp").read_bytes())
    rig = h4.load(str(wk._find_ci(SRC, "w_spagin.4ds")))
    ours(rig, TW)
    z = np.load(W / "b38_world.npz")
    root = rig["frames"][0]
    root["name"] = M.ROOT
    at = np.array([-1.0, 54.0 - M.AX, 95.0 - M.ZT]) * 1e-3                                             # as our PPSh: the game's bore, our trigger where its is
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
        p = {"blsdum": (0, M.AX, M.MUZ + 3), "cardum": (-14, M.AX + 6, M.Z(640)), "flash": (0, M.AX, M.MUZ + 155), "shdum": (0, M.AX, M.Z(800))}.get(fr["name"].lower())
        if p:
            fr["pos"] = tuple(float(q) for q in (np.array(p) * 1e-3 + at))
        if fr["name"] == "LW":                                                                        # the man's left hand: under the fore-end instead of round the drum
            print("LW was", np.round(np.array(fr["pos"]) * 1e3).tolist(), "rot", np.round(fr["rot"], 2).tolist())
            fr["pos"] = tuple(float(v) for v in np.array(fr["pos"]) + np.array(LW) * 1e-3)
    h4.save(rig, str(MO / WORLD))
    same(MO / WORLD)
    print("carried: gun", n[0], "magazine", n[1])


LW = (4.0, 28.0, 60.0)                                                                                # how far that hand moves (mm)

if __name__ == "__main__":
    for half in ("fpv", "world"):
        assert (W / f"b38_{half}.bmp").stat().st_mtime > (W / f"b38_{half}_maps.npz").stat().st_mtime, f"paint {half} first"
    fpv()
    world()
