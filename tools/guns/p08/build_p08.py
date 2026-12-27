"""build_p08.py : Full repeatable build for BOTH WW2 Mauser Parabellum P08 and Silenced P08
(A1 stock replacements: w_parafpv.4ds / w_para.4ds and w_parasil_fpv.4ds / w_parasil.4ds).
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

import p08 as P
import sculta as SC
import weapon_kit as wk

WORK = HERE / "work"
PACK_MODELS = config.BUILD_PACK_DIR / "Models"
PACK_MAPS = config.BUILD_PACK_DIR / "Maps"


def run_cmd(cmd, env=None, log_path=None):
    r = subprocess.run([str(x) for x in cmd], env=env, capture_output=True, text=True)
    if log_path:
        Path(log_path).write_text(r.stdout + "\n" + r.stderr, encoding="utf-8")
    if r.returncode != 0:
        print(f"FAILED: {cmd}\n{r.stdout[-1500:]}\n{r.stderr[-1500:]}", file=sys.stderr)
        sys.exit(r.returncode)
    return r.stdout + r.stderr


def build_variant(silenced: bool):
    tag = "p08sil" if silenced else "p08"
    fpv_name = "w_parasil_fpv.4ds" if silenced else "w_paraFPV.4ds"
    wld_name = "w_parasil.4ds" if silenced else "w_para.4ds"
    wld_frame = "w_parasil" if silenced else "w_para"
    tex_fpv_name = "W_PARASILFPV.BMP" if silenced else "W_PARAFPV01.BMP"
    tex_wld_name = "W_PARASILW.BMP" if silenced else "W_PARAW.BMP"

    print(f"\n==================== Building {tag.upper()} ====================")
    # 1. Sculta FPV + 4 carried LODs
    if "--world-only" not in sys.argv:
        glb_fpv = WORK / f"{tag}.glb"
        rc, out = SC.run(P.script(silenced=silenced), str(glb_fpv))
        assert rc == 0, out
        print(f"[1] Sculta FPV ({tag}):", [l for l in out.splitlines() if l.startswith("OK")][-1])

    for k in range(4):
        og = WORK / f"{tag}_lod{k}.glb"
        rc, out = SC.run(P.script_world(k, silenced=silenced), str(og))
        assert rc == 0, out
        pts = SC.load(str(og))
        print(f"[2] Sculta World LOD{k}: {sum(len(f) for _,_,f in pts)} tris across {len(pts)} parts")

    # 2. Blender bake + surf.py paint
    env = os.environ.copy()
    env["P08_SILENCED"] = "1" if silenced else "0"
    py = str(config.PYTHON_EXE)
    bl = str(config.BLENDER_EXE)
    bake_py = str(config.PIPELINE_DIR / "bake.py")
    paint_py = str(config.PIPELINE_DIR / "paint.py")
    gun_py = str(HERE / "p08.py")

    if "--paint-only" not in sys.argv:
        if "--world-only" not in sys.argv:
            print(f"[3] Baking {tag} FPV (2048px)...")
            run_cmd([bl, "-b", "--factory-startup", "-t", "8", "-P", bake_py, "--",
                     gun_py, str(WORK / f"{tag}_fpv.npz"), str(WORK / f"{tag}_fpv_maps.npz"), "2048", "fpv"],
                    env=env, log_path=WORK / f"{tag}_bake_fpv.log")
        print(f"[3] Baking {tag} World 4-LODs (1024px)...")
        run_cmd([bl, "-b", "--factory-startup", "-t", "8", "-P", bake_py, "--",
                 gun_py, str(WORK / f"{tag}_world.npz"), str(WORK / f"{tag}_world_maps.npz"), "1024", "world"],
                env=env, log_path=WORK / f"{tag}_bake_world.log")

    print(f"[3] Painting {tag} textures...")
    if "--world-only" not in sys.argv:
        print(run_cmd([py, paint_py, gun_py, str(WORK / f"{tag}_fpv_maps.npz"), str(WORK / tex_fpv_name)], env=env).strip())
    print(run_cmd([py, paint_py, gun_py, str(WORK / f"{tag}_world_maps.npz"), str(WORK / tex_wld_name)], env=env).strip())

    # 3. Graft FPV (.4ds) onto stock rig
    fpv_out = PACK_MODELS / fpv_name
    muzz_z = 0.238 if silenced else 0.116
    if "--world-only" not in sys.argv:
        stock_fpv = wk._find_ci(config.UNPACKED_MODELS_DIR, fpv_name)
        fpv_counts = wk.graft_fpv(
            stock_fpv_4ds=stock_fpv,
            npz_path=WORK / f"{tag}_fpv.npz",
            tex_name=tex_fpv_name,
            out_4ds=fpv_out,
            clip_base="#FPVParabShot",
            dummies={
                "blsdum": (0.0013, 0.0540, muzz_z),
                "flash":  (0.0013, 0.0540, muzz_z + 0.025),
                "shdum":  (0.0013, 0.0540, -0.015),
                "cardum": (0.0013, 0.0680, -0.015),
            },
            drop_envmap=True,
        )
        print(f"[4] FPV grafted ({fpv_name}): {fpv_counts} -> TOTAL {sum(v for v,_ in fpv_counts.values())} verts / {sum(t for _,t in fpv_counts.values())} tris")

    # 4. Graft World (.4ds) onto stock rig (aligned to stock w_para.4ds RW / blsdum)
    zw = np.load(str(WORK / f"{tag}_world.npz"))
    lod_meshes = [(zw[f"v|{wld_frame}|{k}"].astype(float), zw[f"f|{wld_frame}|{k}"].astype(int)) for k in range(4)]
    scale = 1.041
    X_world = np.eye(4)
    X_world[:3, :3] *= scale
    X_world[3, :3] = (-0.00135, 0.0189, 0.0793)

    stock_wld = wk._find_ci(config.UNPACKED_MODELS_DIR, wld_name)
    wld_out = PACK_MODELS / wld_name
    wld_counts = wk.graft_world(
        stock_world_4ds=stock_wld,
        lod_meshes=lod_meshes,
        tex_name=tex_wld_name,
        out_4ds=wld_out,
        xform_4x4=X_world,
        distances=(25.0, 144.0, 625.0, 0.0),
        dummies={
            "blsdum": (0.0013, 0.0540, muzz_z + 0.004),
            "shdum":  (0.0013, 0.0540, -0.015),
            "cardum": (0.0013, 0.0680, -0.015),
        },
    )
    print(f"[4] World grafted ({wld_name}, 4 LODs): {wld_counts}")

    if "--world-only" not in sys.argv:
        shutil.copy(WORK / tex_fpv_name, PACK_MAPS / tex_fpv_name)
    shutil.copy(WORK / tex_wld_name, PACK_MAPS / tex_wld_name)
    return fpv_out, wld_out, PACK_MAPS / tex_fpv_name, PACK_MAPS / tex_wld_name


def main():
    WORK.mkdir(parents=True, exist_ok=True)
    PACK_MODELS.mkdir(parents=True, exist_ok=True)
    PACK_MAPS.mkdir(parents=True, exist_ok=True)

    fpv_p08, wld_p08, tf_p08, tw_p08 = build_variant(False)
    fpv_sil, wld_sil, tf_sil, tw_sil = build_variant(True)

    # 5. Verification renders
    print("\n[5] Rendering P08 & Silenced P08 verification sheets...")
    if "--world-only" not in sys.argv:
        imgs_close = [
            wk.render_view(fpv_p08, tf_p08, mode="ortho", yaw=180, pitch=0, W=760, Hh=500),
            wk.render_view(fpv_p08, tf_p08, mode="ortho", yaw=0,   pitch=0, W=760, Hh=500),
            wk.render_view(fpv_p08, tf_p08, mode="ortho", yaw=222, pitch=24, zoom=1.18, W=760, Hh=500),
            wk.render_view(fpv_sil, tf_sil, mode="ortho", yaw=38,  pitch=20, zoom=1.05, W=760, Hh=500),
        ]
        wk.save_sheet(imgs_close, WORK / "final_closeups.png", cols=2)

        imgs_hands = [
            wk.render_view(fpv_p08, tf_p08, mode="hip",   clip_base="#FPVParabIdle1",   frame=0,  with_hands=True, W=760, Hh=500),
            wk.render_view(fpv_sil, tf_sil, mode="hip",   clip_base="#FPVParabIdle1",   frame=0,  with_hands=True, W=760, Hh=500),
            wk.render_view(fpv_p08, tf_p08, mode="ortho", yaw=35,  pitch=18, clip_base="#FPVParabShotLST", frame=19, with_hands=True, zoom=0.95, W=760, Hh=500),
            wk.render_view(fpv_p08, tf_p08, mode="ortho", yaw=165, pitch=12, clip_base="#FPVParabReload",  frame=20, with_hands=True, zoom=0.68, W=760, Hh=500),
        ]
        wk.save_sheet(imgs_hands, WORK / "final_in_hands.png", cols=2)

    imgs_wld = [
        wk.render_view(wld_p08, tw_p08, mode="ortho", yaw=180, pitch=0, lod=0, W=600, Hh=400),
        wk.render_view(wld_p08, tw_p08, mode="ortho", yaw=180, pitch=0, lod=1, W=600, Hh=400),
        wk.render_view(wld_p08, tw_p08, mode="ortho", yaw=180, pitch=0, lod=2, W=600, Hh=400),
        wk.render_view(wld_p08, tw_p08, mode="ortho", yaw=180, pitch=0, lod=3, W=600, Hh=400),
    ]
    wk.save_sheet(imgs_wld, WORK / "final_world_lods.png", cols=2)
    imgs_sil_wld = [
        wk.render_view(wld_sil, tw_sil, mode="ortho", yaw=180, pitch=0, lod=0, W=600, Hh=400),
        wk.render_view(wld_sil, tw_sil, mode="ortho", yaw=38,  pitch=18, lod=0, W=600, Hh=400),
        wk.render_view(wld_sil, tw_sil, mode="ortho", yaw=180, pitch=0, lod=1, W=600, Hh=400),
        wk.render_view(wld_sil, tw_sil, mode="ortho", yaw=180, pitch=0, lod=3, W=600, Hh=400),
    ]
    wk.save_sheet(imgs_sil_wld, WORK / "final_world_lods_sil.png", cols=2)
    subprocess.run([sys.executable, str(Path(__file__).resolve().parents[1] / "stock_hands.py"), "apply", "p08"], check=True)      # the right hand in our copy of the clips
    print("DONE! Both P08 and Silenced P08 ready in", config.BUILD_PACK_DIR)


if __name__ == "__main__":
    main()
