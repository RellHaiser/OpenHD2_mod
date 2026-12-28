"""build_mills36.py : Full repeatable build for the Base-Game British Mills Bomb No. 36M (A1 stock remakes):
  - no36a : Red-band HE Fragmentation -> w_No36aFPV.4ds / w_No36a.4ds (W_M36AFPV.BMP / W_M36AW.BMP)
  - no36b : Blue-band variant         -> w_No36bFPV.4ds / w_No36b.4ds (W_M36BFPV.BMP / W_M36BW.BMP)

Shared Sculta geometry is baked ONCE (2048px FPV + 1024px World 4-LODs), then painted in both red-band & blue-band
wartime schemes and grafted onto stock w_No36a* & w_No36b* (#FPV69GB* rig).
"""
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
import mills36 as M36
import sculta as SC
import weapon_kit as wk

WORK = HERE / "work"
PACK_MODELS = config.BUILD_PACK_DIR / "Models"
PACK_MAPS = config.BUILD_PACK_DIR / "Maps"

VARIANTS = {
    "no36a": {
        "fpv_out": "w_No36aFPV.4ds",
        "wld_out": "w_No36a.4ds",
        "stock_fpv": "w_No36aFPV.4ds",
        "stock_wld": "w_No36a.4ds",
        "tex_fpv": "W_M36AFPV.BMP",
        "tex_wld": "W_M36AW.BMP",
    },
    "no36b": {
        "fpv_out": "w_No36bFPV.4ds",
        "wld_out": "w_No36b.4ds",
        "stock_fpv": "w_No36bFPV.4ds",
        "stock_wld": "w_No36b.4ds",
        "tex_fpv": "W_M36BFPV.BMP",
        "tex_wld": "W_M36BW.BMP",
    },
}


def run_cmd(cmd, env=None, log_path=None):
    r = subprocess.run([str(x) for x in cmd], capture_output=True, text=True, env=env)
    if log_path:
        Path(log_path).write_text(r.stdout + "\n" + r.stderr, encoding="utf-8")
    if r.returncode != 0:
        print(f"FAILED: {cmd}\n{r.stdout[-1500:]}\n{r.stderr[-1500:]}", file=sys.stderr)
        sys.exit(r.returncode)
    return r.stdout + r.stderr


def verify_roundtrip(path: Path):
    raw1 = path.read_bytes()
    m = h4.load(str(path))
    tmp = WORK / (path.name + ".rtcheck")
    h4.save(m, str(tmp))
    raw2 = tmp.read_bytes()
    tmp.unlink()
    assert raw1 == raw2, f"4DS roundtrip mismatch for {path.name}!"


def main():
    WORK.mkdir(parents=True, exist_ok=True)
    PACK_MODELS.mkdir(parents=True, exist_ok=True)
    PACK_MAPS.mkdir(parents=True, exist_ok=True)

    paint_only = "--paint-only" in sys.argv
    world_only = "--world-only" in sys.argv

    # 1. Sculta: shared FPV + 4 carried World LODs
    if not paint_only and not world_only:
        glb_fpv = WORK / "mills36.glb"
        rc, out = SC.run(M36.script(), str(glb_fpv))
        assert rc == 0, out
        print("[1] Sculta FPV:", [l for l in out.splitlines() if l.startswith("OK")][-1])

    if not paint_only:
        for k in range(4):
            og = WORK / f"mills36_lod{k}.glb"
            rc, out = SC.run(M36.script_world(k), str(og))
            assert rc == 0, out
            pts = SC.load(str(og))
            print(f"[2] Sculta World LOD{k}: {sum(len(f) for _,_,f in pts)} tris across {len(pts)} parts")

    # 2. Bake shared FPV (2048px) & World 4-LODs (1024px) ONCE!
    py = str(config.PYTHON_EXE)
    bl = str(config.BLENDER_EXE)
    bake_py = str(config.PIPELINE_DIR / "bake.py")
    paint_py = str(config.PIPELINE_DIR / "paint.py")
    gun_py = str(HERE / "mills36.py")

    env_a = os.environ.copy()
    env_a["MILLS_VARIANT"] = "no36a"

    if not paint_only:
        if not world_only:
            print("[3] Baking shared Mills36 FPV (2048px)...")
            run_cmd(
                [bl, "-b", "--factory-startup", "-t", "8", "-P", bake_py, "--",
                 gun_py, str(WORK / "mills36_fpv.npz"), str(WORK / "mills36_fpv_maps.npz"), "2048", "fpv"],
                env=env_a, log_path=WORK / "bake_fpv.log",
            )
        print("[3] Baking shared Mills36 World 4-LODs (1024px)...")
        run_cmd(
            [bl, "-b", "--factory-startup", "-t", "8", "-P", bake_py, "--",
             gun_py, str(WORK / "mills36_world.npz"), str(WORK / "mills36_world_maps.npz"), "1024", "world"],
            env=env_a, log_path=WORK / "bake_world.log",
        )

    # 3. Paint & graft BOTH No. 36a (red band) and No. 36b (blue band)!
    zw = np.load(str(WORK / "mills36_world.npz"))
    lod_meshes = [(zw[f"v|w_No36a|{k}"].astype(float), zw[f"f|w_No36a|{k}"].astype(int)) for k in range(4)]
    # Stock w_No36a.4ds / w_No36b.4ds is 1.20x FPV scale, centered at (0, 0, 0)
    X_w = np.eye(4)
    X_w[:3, :3] *= 1.20

    for var in ("no36a", "no36b"):
        cfg = VARIANTS[var]
        env = os.environ.copy()
        env["MILLS_VARIANT"] = var
        print(f"\n--- Painting & Grafting {var.upper()} ---")
        if not world_only:
            print("  FPV  :", run_cmd([py, paint_py, gun_py, str(WORK / "mills36_fpv_maps.npz"), str(WORK / cfg["tex_fpv"])], env=env).strip())
        print("  World:", run_cmd([py, paint_py, gun_py, str(WORK / "mills36_world_maps.npz"), str(WORK / cfg["tex_wld"])], env=env).strip())

        fpv_out = PACK_MODELS / cfg["fpv_out"]
        if not world_only:
            fpv_counts = wk.graft_fpv(
                stock_fpv_4ds=config.UNPACKED_MODELS_DIR / cfg["stock_fpv"],
                npz_path=WORK / "mills36_fpv.npz",
                tex_name=cfg["tex_fpv"],
                out_4ds=fpv_out,
                clip_base="#FPV69GBIdle1",
                drop_envmap=True,
            )
            verify_roundtrip(fpv_out)
            tv = sum(v for v, _ in fpv_counts.values())
            tt = sum(t for _, t in fpv_counts.values())
            print(f"  FPV grafted ({cfg['fpv_out']}): {fpv_counts} -> TOTAL {tv} verts / {tt} tris (roundtrip OK)")

        wld_out = PACK_MODELS / cfg["wld_out"]
        wld_counts = wk.graft_world(
            stock_world_4ds=config.UNPACKED_MODELS_DIR / cfg["stock_wld"],
            lod_meshes=lod_meshes,
            tex_name=cfg["tex_wld"],
            out_4ds=wld_out,
            xform_4x4=X_w,
            distances=(25.0, 144.0, 625.0, 0.0),
        )
        verify_roundtrip(wld_out)
        print(f"  World grafted ({cfg['wld_out']}, 4 LODs): {wld_counts} (roundtrip OK)")

        if not world_only:
            shutil.copy(WORK / cfg["tex_fpv"], PACK_MAPS / cfg["tex_fpv"])
        shutil.copy(WORK / cfg["tex_wld"], PACK_MAPS / cfg["tex_wld"])

    # 4. Verification renders
    print("\n[5] Rendering Mills Bomb No. 36M verification sheets...")
    fpv_a, tex_a = PACK_MODELS / "w_No36aFPV.4ds", PACK_MAPS / "W_M36AFPV.BMP"
    fpv_b, tex_b = PACK_MODELS / "w_No36bFPV.4ds", PACK_MAPS / "W_M36BFPV.BMP"
    wld_a, tex_wa = PACK_MODELS / "w_No36a.4ds", PACK_MAPS / "W_M36AW.BMP"
    wld_b, tex_wb = PACK_MODELS / "w_No36b.4ds", PACK_MAPS / "W_M36BW.BMP"

    imgs_close = [
        wk.render_view(fpv_a, tex_a, mode="ortho", yaw=180, pitch=0,  W=620, Hh=460),
        wk.render_view(fpv_a, tex_a, mode="ortho", yaw=225, pitch=20, zoom=1.1, W=620, Hh=460),
        wk.render_view(fpv_a, tex_a, mode="ortho", yaw=45,  pitch=20, zoom=1.1, W=620, Hh=460),
        wk.render_view(fpv_b, tex_b, mode="ortho", yaw=180, pitch=0,  W=620, Hh=460),
        wk.render_view(fpv_b, tex_b, mode="ortho", yaw=225, pitch=20, zoom=1.1, W=620, Hh=460),
        wk.render_view(fpv_a, tex_a, mode="ortho", yaw=180, pitch=-65, zoom=1.1, W=620, Hh=460),
    ]
    wk.save_sheet(imgs_close, WORK / "final_closeups.png", cols=3)

    imgs_hands = [
        wk.render_view(fpv_a, tex_a, mode="hip",   clip_base="#FPV69GBIdle1", frame=0,  with_hands=True, W=660, Hh=460),
        wk.render_view(fpv_a, tex_a, mode="ortho", yaw=215, pitch=16, clip_base="#FPV69GBIdle1", frame=0, with_hands=True, zoom=1.05, W=660, Hh=460),
        wk.render_view(fpv_a, tex_a, mode="hip",   clip_base="#FPV69GShot",   frame=12, with_hands=True, W=660, Hh=460),
        wk.render_view(fpv_a, tex_a, mode="hip",   clip_base="#FPV69GShot",   frame=16, with_hands=True, W=660, Hh=460),
    ]
    wk.save_sheet(imgs_hands, WORK / "final_in_hands.png", cols=2)

    imgs_wld = [
        wk.render_view(wld_a, tex_wa, mode="ortho", yaw=180, pitch=0, lod=0, W=540, Hh=420),
        wk.render_view(wld_a, tex_wa, mode="ortho", yaw=180, pitch=0, lod=1, W=540, Hh=420),
        wk.render_view(wld_a, tex_wa, mode="ortho", yaw=180, pitch=0, lod=2, W=540, Hh=420),
        wk.render_view(wld_a, tex_wa, mode="ortho", yaw=180, pitch=0, lod=3, W=540, Hh=420),
        wk.render_view(wld_b, tex_wb, mode="ortho", yaw=180, pitch=0, lod=0, W=540, Hh=420),
        wk.render_view(wld_b, tex_wb, mode="ortho", yaw=225, pitch=18, lod=0, W=540, Hh=420),
    ]
    wk.save_sheet(imgs_wld, WORK / "final_world_lods.png", cols=2)

    print("DONE! Mills Bomb No. 36M (a & b) staged in", config.BUILD_PACK_DIR)


if __name__ == "__main__":
    main()
