"""build_m3.py [--paint] : the finished M3 Grease Gun in build/pack: models, textures, own clips (#FPVM3GG), on the rig of the PPS-43 (as tools/guns/french/build_french.py). Items, ammunition, pictures: the mod's Tables.
Before it: `py -3 tools/bake_all.py m3g`; m3_clips.py `left fit way` when grip, guard, trigger, crank or magazine changed."""
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1])]
import importlib

import numpy as np

import config

config.setup_sys_path()
import hd2_4ds as h4
import weapon_kit as wk

W, SRC = HERE / "work", config.UNPACKED_MODELS_DIR                        # the clip modules turn the second one to their own clips: taken before
MO, MA = config.BUILD_PACK_DIR / "Models", config.BUILD_PACK_DIR / "Maps"
WHAT = {"m3": ("m3", "w_m3fpv.4ds", "w_m3.4ds", "W_M3FPV.BMP", "W_M3W.BMP", "w_ppshFPV.4ds", "w_ppsh.4ds")}


def same(f):
    t = W / ("rt_%s.tmp" % f.stem)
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


def places(g, M):
    """Muzzle, port and place where the shots start, mm in the gun's axes."""
    return (0, M.AX, M.MUZ), (15.0, M.TC + 14.0, M.Z(1050)), (0, M.AX, M.Z(700))


def fpv(g):
    mod, f_, _, tex, _, rig_, _ = WHAT[g]
    M, C = importlib.import_module(mod), importlib.import_module(mod + "_clips")
    (MA / tex).write_bytes((W / (M.TAG + "_fpv.bmp")).read_bytes())
    print("clips", C.NAME, *C.make(MO), "aimed: moved", (C.AIMED * 1e3).round(1), "turned", np.degrees(C.LEVEL).round(2))
    clip = lambda p: tuple(float(v) for v in (np.r_[np.array(p) * 1e-3, 1.0] @ np.linalg.inv(C.F))[:3])
    m, port, shot = places(g, M)
    c = wk.graft_fpv(wk._find_ci(SRC, rig_), W / (M.TAG + "_fpv.npz"), tex, MO / f_, C.NAME + "Idle1", models_dir=MO, part_overrides=C.REST,
                     dummies={"blsdum": clip((m[0], m[1], m[2] + 3)), "flash": clip((m[0], m[1], m[2] + 12)), "cardum": clip(port), "shdum": clip(shot)})
    rig = h4.load(str(MO / f_))
    ours(rig, tex)
    h4.save(rig, str(MO / f_))
    print(g, "first person", c, "vertices", sum(v for v, _ in c.values()), "triangles", sum(t for _, t in c.values()))
    same(MO / f_)


def world(g):
    mod, _, w_, _, tex, _, rig_ = WHAT[g]
    M = importlib.import_module(mod)
    (MA / tex).write_bytes((W / (M.TAG + "_world.bmp")).read_bytes())
    rig = h4.load(str(wk._find_ci(SRC, rig_)))
    ours(rig, tex)
    z = np.load(W / (M.TAG + "_world.npz"))
    root = rig["frames"][0]
    root["name"] = M.ROOT
    at = np.array([0.0, 58.0, 94.0]) * 1e-3              # our trigger where the ZB's / PPS-43's is: the man's right hand
    X = np.eye(4); X[3, :3] = at
    n = []
    mag = "mag1"
    for name, fr in ((M.ROOT, root), (mag, next(f for f in rig["frames"] if f["name"] == mag))):
        L = [(wk.xform_verts(z[f"v|{name}|{k}"].astype(float), X), z[f"f|{name}|{k}"].astype(int)) for k in range(4)]
        if name == mag:
            a = L[0][0][:, :3]
            c = np.r_[0.0, float(fr["pos"][1]), (a[:, 2].min() + a[:, 2].max()) / 2]
            for v, _ in L:
                v[:, :3] -= c
            fr["pos"], fr["rot"], fr["scale"] = tuple(map(float, c)), (0.0, 0.0, 0.0, 1.0), (1.0, 1.0, 1.0)
        fr["instance"], fr["lods"] = 0, [wk._pack_lod(d, v, f, 1) for d, (v, f) in zip((25.0, 144.0, 625.0, 0.0), L)]
        n.append([len(v) for v, _ in L])
    m, port, shot = places(g, M)
    for fr in rig["frames"]:
        k = fr["name"].lower()
        p = {"blsdum": (0, m[1], m[2] + 3), "cardum": port, "flash": (0, m[1], m[2] + 155), "shdum": shot}.get(k)
        if p:
            fr["pos"] = tuple(float(q) for q in (np.array(p) * 1e-3 + at))
        if fr["name"] in ("RW", "LW", "BUTT"):
            print(fr["name"], (np.array(fr["pos"]) * 1e3 - at * 1e3).round(0), "in our axes", np.round(fr["rot"], 2))
            if fr["name"] in MOVE[g]:
                fr["pos"] = tuple(float(v) for v in np.array(fr["pos"]) + np.array(MOVE[g][fr["name"]]) * 1e-3)
    h4.save(rig, str(MO / w_))
    same(MO / w_)
    print(g, "carried: gun", n[0], "magazine", n[1])


MOVE = {"m3": {"LW": (0.0, 0.0, -34.0)}}                                              # how far the man's hands and shoulder move (mm)

if __name__ == "__main__":
    if "--paint" in sys.argv:
        import subprocess
        for half in ("fpv", "world"):
            subprocess.run([sys.executable, "-B", str(config.ROOT / "paint.py") if hasattr(config, "ROOT") else str(HERE.parents[1] / "tools" / "pipeline" / "paint.py"), str(HERE / "m3.py"), str(W / f"m3_{half}_maps.npz"), str(W / f"m3_{half}.bmp")], check=True)
    for g in [a for a in sys.argv[1:] if a in WHAT] or WHAT:
        t = importlib.import_module(WHAT[g][0]).TAG
        for half in ("fpv", "world"):
            assert (W / f"{t}_{half}.bmp").stat().st_mtime > (W / f"{t}_{half}_maps.npz").stat().st_mtime, f"paint {t}_{half} first"
        fpv(g)
        world(g)
