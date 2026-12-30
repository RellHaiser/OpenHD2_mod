"""build_more_grenades.py [f1fr rgd33 rgd33j] : paint, models and clips of more_grenades.py into build/pack; first tools/bake_all.py f1fr rgd33 rgd33j (shapes and bakes).
  f1fr   w_f1frfpv / w_f1fr      W_F1FRFPV / W_F1FRW       clips of the game's Mills bomb (#FPV69GB*)
  rgd33  w_rgd33fpv / w_rgd33    W_RGD33FPV / W_RGD33W     clips of its own (#FPVRGDgran*, rgd_clips.py)
  rgd33j w_rgd33jfpv / w_rgd33j  W_RGD33JFPV / W_RGD33JW   the same clips"""
import os
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
import config

config.setup_sys_path()
import hd2_4ds as h4
import weapon_kit as wk

WORK, MODELS, MAPS = HERE / "work", config.BUILD_PACK_DIR / "Models", config.BUILD_PACK_DIR / "Maps"
MILLS = dict(fpv="w_No36aFPV.4ds", world="w_No36a.4ds", clip="#FPV69GBIdle1", X=np.diag([1.2, 1.2, 1.2, 1.0]))
STICK = dict(fpv="w_sthndgrFPV.4ds", world="w_sthndgr.4ds", clip="#FPVSTHgranIdle1", X=np.diag([.98, -.98, -.98, 1.0]))      # the game's carried one has its head at the bottom (build_sth.py)
STICK["X"][3, 1] = .024
GUNS = {"f1fr": ("w_f1fr", "W_F1FR", MILLS), "rgd33": ("w_rgd33", "W_RGD33", STICK), "rgd33j": ("w_rgd33j", "W_RGD33J", STICK)}


def same(path):
    """Reads and writes the file: must stay the same, byte for byte."""
    a, t = path.read_bytes(), WORK / (path.name + ".rt")
    h4.save(h4.load(str(path)), str(t))
    b = t.read_bytes()
    t.unlink()
    assert a == b, path.name


def build(v):
    root, tex, d = GUNS[v]
    env = {**os.environ, "GREN2_VARIANT": v}
    for half, end in (("fpv", "FPV"), ("world", "W")):
        r = subprocess.run([sys.executable, "-B", str(config.PIPELINE_DIR / "paint.py"), str(HERE / "more_grenades.py"), str(WORK / f"gren_{v}_{half}_maps.npz"), str(MAPS / f"{tex}{end}.BMP")], env=env, capture_output=True, text=True)
        assert r.returncode == 0, r.stderr[-1500:]
    f = MODELS / (root + "fpv.4ds")
    n = wk.graft_fpv(stock_fpv_4ds=config.UNPACKED_MODELS_DIR / d["fpv"], npz_path=WORK / f"gren_{v}_fpv.npz", tex_name=tex + "FPV.BMP", out_4ds=f, clip_base=d["clip"], drop_envmap=True)
    same(f)
    z, w = np.load(str(WORK / f"gren_{v}_world.npz")), MODELS / (root + ".4ds")
    k = wk.graft_world(stock_world_4ds=config.UNPACKED_MODELS_DIR / d["world"], lod_meshes=[(z[f"v|{root}|{i}"].astype(float), z[f"f|{root}|{i}"].astype(int)) for i in range(4)], tex_name=tex + "W.BMP", out_4ds=w, xform_4x4=d["X"], distances=(25.0, 144.0, 625.0, 0.0))
    m = h4.load(str(w))
    m["frames"][0]["name"] = root
    m["materials"] = m["materials"][:1]
    h4.save(m, str(w))
    same(w)
    print(v, "first person", sum(a for a, _ in n.values()), "vertices", sum(b for _, b in n.values()), "triangles; carried", k)


if __name__ == "__main__":
    want = [a for a in sys.argv[1:] if not a.startswith("-")] or list(GUNS)
    if any(v.startswith("rgd") for v in want):
        import rgd_clips
        print("clips", rgd_clips.make(MODELS))
    for v in want:
        build(v)
