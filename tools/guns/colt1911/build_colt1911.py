"""build_colt1911.py : Full repeatable build for the Sculta WW2 Colt M1911A1 (A1 stock replacement).

Steps:
1. Run Sculta -> work/colt1911.glb (FPV) + work/colt1911_ext.glb (exterior parts only for carried LODs)
2. Run Hullyeah -> work/colt1911_lod0.glb (~850t), lod1 (~320t), lod2 (~140t)
3. Bake & paint FPV (1024px -> W_M1911FPV.BMP) and World 3-LODs (256px -> W_M1911W.BMP)
4. Graft onto stock w_coltfpv.4ds & w_colt.4ds -> build/pack/Models/ & build/pack/Maps/
5. Render verification sheets (close-ups, in-hand idle/slide-back/reload/aim, world LODs)
"""
import json
import re
import shutil
import struct
import subprocess
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
import config
config.setup_sys_path()

import colt1911 as C
import sculta as SC
import weapon_kit as wk

WORK = HERE / "work"
PACK_MODELS = config.BUILD_PACK_DIR / "Models"
PACK_MAPS = config.BUILD_PACK_DIR / "Maps"


def run_cmd(cmd, log_path=None):
    r = subprocess.run([str(x) for x in cmd], capture_output=True, text=True)
    if log_path:
        Path(log_path).write_text(r.stdout + "\n" + r.stderr, encoding="utf-8")
    if r.returncode != 0:
        print(f"FAILED: {cmd}\n{r.stdout[-1500:]}\n{r.stderr[-1500:]}", file=sys.stderr)
        sys.exit(r.returncode)
    return r.stdout + r.stderr


def strip_internal_sculta(sculta_text: str) -> str:
    """Keep only exterior silhouette parts for crisp Hullyeah carried LOD decimation."""
    skip = ("core_", "round_", "follow_", "mag_", "fpin_", "extr_", "fpstop_", "pin_", "screw_", "msh_9")
    lines = []
    for ln in sculta_text.splitlines():
        s = ln.strip()
        if any(s.startswith(p) and "=" in s for p in skip):
            continue
        lines.append(ln)
    return "\n".join(lines) + "\n"


def main():
    WORK.mkdir(parents=True, exist_ok=True)
    PACK_MODELS.mkdir(parents=True, exist_ok=True)
    PACK_MAPS.mkdir(parents=True, exist_ok=True)

    # 1. Sculta: full FPV + clean solid carried LOD0/1/2 meshes
    src = C.script()
    glb_fpv = WORK / "colt1911.glb"
    rc, out = SC.run(src, str(glb_fpv))
    assert rc == 0, out
    print("[1] Sculta FPV:", [l for l in out.splitlines() if l.startswith("OK")][-1])

    for k in range(4):
        out_glb = WORK / f"colt1911_lod{k}.glb"
        rc, out = SC.run(C.script_world(k), str(out_glb))
        assert rc == 0, out
        pts = SC.load(str(out_glb))
        print(f"[2] Sculta World LOD{k}: {sum(len(f) for _,_,f in pts)} tris across {len(pts)} parts")

    # 3. Blender Cycles map bake + surf.py procedural paint (FPV 1024px + World 256px)
    py = str(config.PYTHON_EXE)
    bl = str(config.BLENDER_EXE)
    bake_py = str(config.PIPELINE_DIR / "bake.py")
    paint_py = str(config.PIPELINE_DIR / "paint.py")
    gun_py = str(HERE / "colt1911.py")

    if "--paint-only" not in sys.argv and "--world-only" not in sys.argv:
        print("[3] Baking FPV (2048px)...")
        run_cmd([bl, "-b", "--factory-startup", "-t", "8", "-P", bake_py, "--",
                 gun_py, str(WORK / "colt1911_fpv.npz"), str(WORK / "colt1911_fpv_maps.npz"), "2048", "fpv"],
                WORK / "bake_fpv.log")
    if "--paint-only" not in sys.argv:
        print("[3] Baking World 4-LODs (1024px)...")
        run_cmd([bl, "-b", "--factory-startup", "-t", "8", "-P", bake_py, "--",
                 gun_py, str(WORK / "colt1911_world.npz"), str(WORK / "colt1911_world_maps.npz"), "1024", "world"],
                WORK / "bake_world.log")

    print("[3] Painting textures...")
    if "--world-only" not in sys.argv:
        print(run_cmd([py, paint_py, gun_py, str(WORK / "colt1911_fpv_maps.npz"), str(WORK / "W_M1911FPV.BMP")]).strip())
    print(run_cmd([py, paint_py, gun_py, str(WORK / "colt1911_world_maps.npz"), str(WORK / "W_M1911W.BMP")]).strip())

    # 4. Graft FPV (.4ds) & World (.4ds) onto stock rigs
    fpv_out = PACK_MODELS / "w_coltfpv.4ds"
    fpv_counts = wk.graft_fpv(
        stock_fpv_4ds=config.UNPACKED_MODELS_DIR / "w_coltfpv.4ds",
        npz_path=WORK / "colt1911_fpv.npz",
        tex_name="W_M1911FPV.BMP",
        out_4ds=fpv_out,
        clip_base="#FPVColtShot",
        dummies={
            "blsdum": (0.0, 0.0586, 0.108),
            "flash":  (0.0, 0.0586, 0.125),
            "shdum":  (0.004, 0.0586, -0.005),
            "cardum": (0.008, 0.0620, -0.005),
        },
        drop_envmap=True,
    )
    print(f"[4] FPV grafted: {fpv_counts} -> TOTAL {sum(v for v,_ in fpv_counts.values())} verts / {sum(t for _,t in fpv_counts.values())} tris")

    # World model alignment: map FPV gun space onto stock w_colt.4ds (grip RW at (-5.9,+7.2,-10.5) mm, muzzle z=+180 mm)
    zw = np.load(str(WORK / "colt1911_world.npz"))
    lod_meshes = [(zw[f"v|w_colt|{k}"].astype(float), zw[f"f|w_colt|{k}"].astype(int)) for k in range(4)]
    scale = 1.07
    X_world = np.eye(4)
    X_world[:3, :3] *= scale
    X_world[3, :3] = (-0.0058, 0.0095, 0.0645)

    wld_out = PACK_MODELS / "w_colt.4ds"
    wld_counts = wk.graft_world(
        stock_world_4ds=config.UNPACKED_MODELS_DIR / "w_colt.4ds",
        lod_meshes=lod_meshes,
        tex_name="W_M1911W.BMP",
        out_4ds=wld_out,
        xform_4x4=X_world,
        distances=(25.0, 144.0, 625.0, 0.0),
        dummies={
            "blsdum": (0.0, 0.0586, 0.112),
            "shdum":  (0.0, 0.0586, -0.015),
            "cardum": (0.008, 0.0620, -0.005),
        },
    )
    print(f"[4] World grafted (4 LODs): {wld_counts}")

    shutil.copy(WORK / "W_M1911FPV.BMP", PACK_MAPS / "W_M1911FPV.BMP")
    shutil.copy(WORK / "W_M1911W.BMP", PACK_MAPS / "W_M1911W.BMP")

    # 5. Verification renders
    print("[5] Rendering final verification sheets...")
    tex_f = PACK_MAPS / "W_M1911FPV.BMP"
    tex_w = PACK_MAPS / "W_M1911W.BMP"

    if "--world-only" not in sys.argv:
        imgs_close = [
            wk.render_view(fpv_out, tex_f, mode="ortho", yaw=180, pitch=0, W=760, Hh=520),
            wk.render_view(fpv_out, tex_f, mode="ortho", yaw=0,   pitch=0, W=760, Hh=520),
            wk.render_view(fpv_out, tex_f, mode="ortho", yaw=225, pitch=20, zoom=1.15, W=760, Hh=520),
            wk.render_view(fpv_out, tex_f, mode="ortho", yaw=38,  pitch=20, zoom=1.15, W=760, Hh=520),
        ]
        wk.save_sheet(imgs_close, WORK / "final_closeups.png", cols=2)

        imgs_hands = [
            wk.render_view(fpv_out, tex_f, mode="hip",   clip_base="#FPVColtIdle1",   frame=0,  with_hands=True, W=760, Hh=520),
            wk.render_view(fpv_out, tex_f, mode="ortho", yaw=220, pitch=16, clip_base="#FPVColtIdle1",   frame=0,  with_hands=True, zoom=0.95, W=760, Hh=520),
            wk.render_view(fpv_out, tex_f, mode="ortho", yaw=35,  pitch=18, clip_base="#FPVColtShotLST", frame=19, with_hands=True, zoom=1.05, W=760, Hh=520),
            wk.render_view(fpv_out, tex_f, mode="ortho", yaw=165, pitch=12, clip_base="#FPVColtReload",  frame=18, with_hands=True, zoom=0.65, W=760, Hh=520),
        ]
        wk.save_sheet(imgs_hands, WORK / "final_in_hands.png", cols=2)

        imgs_grip = [
            wk.render_view(fpv_out, tex_f, mode="ortho", yaw=205, pitch=14, clip_base="#FPVColtIdle1", frame=0, with_hands=True, zoom=1.35, W=760, Hh=520),
            wk.render_view(fpv_out, tex_f, mode="ortho", yaw=155, pitch=-6, clip_base="#FPVColtIdle1", frame=0, with_hands=True, zoom=1.35, W=760, Hh=520),
            wk.render_view(fpv_out, tex_f, mode="ortho", yaw=25,  pitch=10, clip_base="#FPVColtIdle1", frame=0, with_hands=True, zoom=1.35, W=760, Hh=520),
            wk.render_view(fpv_out, tex_f, mode="hip",   clip_base="#FPVColtIdle1", frame=0, with_hands=True, W=760, Hh=520),
        ]
        wk.save_sheet(imgs_grip, WORK / "grip_fit_check.png", cols=2)

    imgs_wld = [
        wk.render_view(wld_out, tex_w, mode="ortho", yaw=180, pitch=0, lod=0, W=600, Hh=420),
        wk.render_view(wld_out, tex_w, mode="ortho", yaw=180, pitch=0, lod=1, W=600, Hh=420),
        wk.render_view(wld_out, tex_w, mode="ortho", yaw=180, pitch=0, lod=2, W=600, Hh=420),
        wk.render_view(wld_out, tex_w, mode="ortho", yaw=180, pitch=0, lod=3, W=600, Hh=420),
    ]
    wk.save_sheet(imgs_wld, WORK / "final_world_lods.png", cols=2)
    subprocess.run([sys.executable, str(Path(__file__).resolve().parents[1] / "stock_hands.py"), "apply", "colt"], check=True)      # the right hand in our copy of the clips
    print("DONE! Outputs ready in", config.BUILD_PACK_DIR)


if __name__ == "__main__":
    main()
