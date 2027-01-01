"""build_zb26.py : the finished ZB vz. 26 in build/pack (models, textures, own clips #FPVZ26). Before it: `bash tools/bake_paint.sh zb tools/guns/zb26 zb26.py zb`, `zb26_clips.py left fit` when grip, receiver or magazine changed; and the finished Bren Mk 1 in build/pack (bren/build_bren.py), whose hold and clips it shares (on_bren.py)."""
import shutil
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE)]
import mag_hand
import numpy as np
import on_bren
import zb26 as M
import zb26_clips as C

import config
import hd2_4ds as h4
import left_grip
import weapon_kit as wk

W, SRC, STEM = HERE / "work", C.ORIG, M.TAG
MO, MA = config.BUILD_PACK_DIR / "Models", config.BUILD_PACK_DIR / "Maps"
FPV, WORLD, TF, TW = "w_26ZBfpv.4ds", "w_26ZB.4ds", "W_ZB26FPV.BMP", "W_ZB26W.BMP"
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


OWN = {"Idle1": "Bren", "Shot": "Bren", "Arm": "Bren", "Disarm": "Bren", "Aim": "Z26", "AimShot": "Z26", "Daim": "Z26", "Reload": "Z26"}


def own_set():
    """#FPVZb26*: all eight clips once more, with the left hand fitted to this gun alone (grip.json). For a game whose table gives item 19 clips of its own (the package's
    Tables/OpenHD2/fpv_animations.toml); without it the Bren's hold stays, which suits both guns, but is looser on this one."""
    for ev, of in OWN.items():
        was = f"#FPV{of}{ev}{'up' if ev == 'Idle1' else ''}"
        for end in (".4ds", ".5DS"):
            shutil.copyfile(wk._find_ci(MO, was + end), put(MO, f"#FPVZb26{ev}{end}"))
    left_grip.closed(MO, "#FPVZb26", HERE / "grip.json")


def fpv():
    put(MA, TF).write_bytes((W / (STEM + "_fpv.bmp")).read_bytes())
    print("clips", C.BASE, *C.make(HERE / "source"))
    out = put(MO, FPV)
    c = wk.graft_fpv(wk._find_ci(SRC, FPV), W / (STEM + "_fpv.npz"), TF, out, C.BASE + "Idle1", models_dir=HERE / "source", part_overrides=C.REST,
                     dummies={"blsdum": clip(0, M.AX, MUZ + 3), "flash": clip(0, M.AX, MUZ + 30), "cardum": clip(0, M.AX, 132), "shdum": clip(0, M.AX, -30.0)})
    rig = h4.load(str(out))
    for m in rig["materials"]:
        if not m["diffuse_map"].upper().startswith(("00", "FLASH")):
            m["diffuse_map"] = TF
            if m["flags"] & h4.MTL_ENVMAP:
                m["flags"] &= ~h4.MTL_ENVMAP
                m.pop("env_ratio", None); m.pop("env", None)
    h4.save(rig, str(out))
    on_bren.bren_reload(MO)
    mag_hand.make(MO)
    on_bren.clips(MO)
    left_grip.closed(MO, "#FPVZ26", HERE.parent / "bren" / "grip.json")
    on_bren.model(MO)
    own_set()
    print(M.TAG, "first person", c, "vertices", sum(v for v, _ in c.values()), "triangles", sum(t for _, t in c.values()))
    same(out)


def world():
    put(MA, TW).write_bytes((W / (STEM + "_world.bmp")).read_bytes())
    rig = h4.load(str(wk._find_ci(SRC, WORLD)))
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
    at = np.array([0.0, 111.5 - M.AX, 18.0]) * 1e-3                      # the game's bore, our grip where its is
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
        p = {"blsdum": (0, M.AX, MUZ + 3), "cardum": (0, M.AX, 132), "flash": (0, M.AX, MUZ + 140), "shdum": (0, M.AX, -30.0)}.get(fr["name"].lower())
        if p:
            fr["pos"] = tuple(float(q) for q in (np.array(p) * 1e-3 + at))
    out = put(MO, WORLD)
    h4.save(rig, str(out))
    same(out)
    print(M.TAG, "carried: gun", n[0], "magazine", n[1])


if __name__ == "__main__":
    for half in ("fpv", "world"):
        assert (W / f"{STEM}_{half}.bmp").stat().st_mtime > (W / f"{STEM}_{half}_maps.npz").stat().st_mtime, f"paint {STEM}_{half} first"
    fpv()
    world()
