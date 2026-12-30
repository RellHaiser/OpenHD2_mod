"""build_springfield.py [a1] [a1un] [a3] [a4] [--paint] : the finished Springfields in build/pack: models, textures, own clips. a1 and a1un (M1903A1, with the Unertl) replace the game's (items 14, 15); a3 and a4 are items 460 and 461 (the mod's Tables points them here).
m1903 and unertl (straight stock) are retired: only when named, and into retired_m1903/, not into the pack.
Before it: `py -3 tools/bake_all.py sp_a1 sp_a1un sp_a3 sp_a4`; --paint paints first; `springfield_clips.py left fit way` for a1, a3, a4 when stock, guard or trigger changed.
The game's Lee-Enfield (T) uses its textures W_SPRING*.BMP, so ours have names of their own."""
import os
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
if "SP_VARIANT" not in os.environ:
    todo = [a for a in sys.argv[1:] if a in ("m1903", "unertl", "a3", "a4", "a1", "a1un")] or ["a1", "a1un", "a3", "a4"]
    if "--paint" in sys.argv:                                            # one after the other, each takes several GB
        for v in todo:
            for half in ("fpv", "world"):
                r = subprocess.run([sys.executable, "-B", str(HERE.parents[1] / "tools/paint.py"), str(HERE / "springfield.py"), str(HERE / f"work/sp_{v}_{half}_maps.npz"), str(HERE / f"work/sp_{v}_{half}.bmp")], env={**os.environ, "SP_VARIANT": v}, capture_output=True, text=True)
                if r.returncode:
                    sys.exit(r.stderr[-1500:])
                print(v, half, r.stdout.strip()[-200:])
    for v in todo:
        r = subprocess.run([sys.executable, "-B", __file__], env={**os.environ, "SP_VARIANT": v})
        if r.returncode:
            sys.exit(r.returncode)
    sys.exit()
sys.path[:0] = [str(HERE)]
import springfield as M
import springfield_clips as C
import numpy as np

import config
import hd2_4ds as h4
import weapon_kit as wk

W, SRC, V = HERE / "work", C.ORIG, M.VAR
PACK = config.BUILD_PACK_DIR if V not in ("m1903", "unertl") else HERE / "retired_m1903"
MO, MA = PACK / "Models", PACK / "Maps"
DF, DW, FPV, WORLD, TF, TW = {"m1903": ("w_springFPV.4ds", "w_spring.4ds", "w_springFPV.4ds", "w_spring.4ds", "W_SP03FPV.BMP", "W_SP03W.BMP"), "unertl": ("w_springoFPV.4ds", "w_springo.4ds", "w_springoFPV.4ds", "w_springo.4ds", "W_SPUNFPV.BMP", "W_SPUNW.BMP"),
                              "a3": ("w_springFPV.4ds", "w_spring.4ds", "w_spr03a3FPV.4ds", "w_spr03a3.4ds", "W_SPA3FPV.BMP", "W_SPA3W.BMP"), "a4": ("w_springoFPV.4ds", "w_springo.4ds", "w_spr03a4FPV.4ds", "w_spr03a4.4ds", "W_SPA4FPV.BMP", "W_SPA4W.BMP"),
                              "a1": ("w_springFPV.4ds", "w_spring.4ds", "w_springFPV.4ds", "w_spring.4ds", "W_SPA1FPV.BMP", "W_SPA1W.BMP"), "a1un": ("w_springoFPV.4ds", "w_springo.4ds", "w_springoFPV.4ds", "w_springo.4ds", "W_SPA1UFPV.BMP", "W_SPA1UW.BMP")}[V]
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


def ours(rig, tex):
    for m in rig["materials"]:
        if not m["diffuse_map"].upper().startswith("00"):
            m["diffuse_map"] = tex
            if m["flags"] & h4.MTL_ENVMAP:
                m["flags"] &= ~h4.MTL_ENVMAP
                m.pop("env_ratio", None); m.pop("env", None)


def fpv():
    put(MA, TF).write_bytes((W / f"sp_{V}_fpv.bmp").read_bytes())
    print("clips", *C.make(MO))
    out = put(MO, FPV)
    c = wk.graft_fpv(wk._find_ci(SRC, DF), W / f"sp_{V}_fpv.npz", TF, out, C.NAME + "Idle1", models_dir=MO, drop_envmap=True, part_overrides=C.REST,
                     dummies={"blsdum": C.G((0, M.AX, M.MUZ + 3)), "flash": C.G((0, M.AX, M.MUZ + 25)), "shdum": C.G((0, M.AX, 40))})
    rig = h4.load(str(out))
    ours(rig, TF)
    h4.save(rig, str(out))
    print(V, "first person", c, "vertices", sum(v for v, _ in c.values()), "triangles", sum(t for _, t in c.values()))
    same(out)


def world():
    put(MA, TW).write_bytes((W / f"sp_{V}_world.bmp").read_bytes())
    rig = h4.load(str(wk._find_ci(SRC, DW)))
    ours(rig, TW)
    z = np.load(W / f"sp_{V}_world.npz")
    root = rig["frames"][0]
    root["name"] = M.ROOT
    at = np.array([-12.0, 26.0 - M.AX, 125.0]) * 1e-3                    # the game's bore; our trigger and grip where its are
    X = np.eye(4); X[3, :3] = at
    L = [(wk.xform_verts(z[f"v|{M.ROOT}|{k}"].astype(float), X), z[f"f|{M.ROOT}|{k}"].astype(int)) for k in range(4)]
    root["instance"], root["lods"] = 0, [wk._pack_lod(d, v, f, 1) for d, (v, f) in zip((25.0, 144.0, 625.0, 0.0), L)]
    for fr in rig["frames"]:
        p = {"blsdum": (0, M.AX, M.MUZ + 3), "cardum": (12, M.AX + 5, M.ZA(1150)), "flash": (0, M.AX, M.MUZ + 113), "shdum": (0, M.AX, M.ZA(1150)), "butt": (0, M.YA(140, 1190 if not M.A1 else 1150), M.ZA(124 if not M.A1 else 104))}.get(fr["name"].lower())
        if p:
            fr["pos"] = tuple(float(q) for q in np.array(p) * 1e-3 + at)
    out = put(MO, WORLD)
    h4.save(rig, str(out))
    same(out)
    print(V, "carried", [(len(v), len(f)) for v, f in L])


if __name__ == "__main__":
    for half in ("fpv", "world"):
        assert (W / f"sp_{V}_{half}.bmp").stat().st_mtime > (W / f"sp_{V}_{half}_maps.npz").stat().st_mtime, f"paint sp_{V}_{half} first"
    fpv()
    world()
