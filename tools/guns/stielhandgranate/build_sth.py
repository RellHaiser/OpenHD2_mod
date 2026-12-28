"""build_sth.py : Full repeatable build for the Base-Game German Stielhandgranate 24 (A1 remake):
  - Models/w_sthndgrFPV.4ds + Maps/W_STH24FPV.BMP (2048x2048, #FPVSTHgran* rig: fpv_weapon + animated `safe` screw cap)
  - Models/w_sthndgr.4ds    + Maps/W_STH24W.BMP   (1024x1024, 4 LODs 5/12/25/0 m, unified single-atlas material)
"""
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
import sculta as SC
import stielhandgranate as STH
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

    # 1. Sculta: FPV + 4 carried World LODs
    if not paint_only and not world_only:
        glb_fpv = WORK / "sth24.glb"
        rc, out = SC.run(STH.script(), str(glb_fpv))
        assert rc == 0, out
        print("[1] Sculta FPV:", [l for l in out.splitlines() if l.startswith("OK")][-1])

    if not paint_only:
        for k in range(4):
            og = WORK / f"sth24_lod{k}.glb"
            rc, out = SC.run(STH.script_world(k), str(og))
            assert rc == 0, out
            pts = SC.load(str(og))
            print(f"[2] Sculta World LOD{k}: {sum(len(f) for _,_,f in pts)} tris across {len(pts)} parts")

    # 2. Blender Cycles bake + RH-grade procedural paint
    py = str(config.PYTHON_EXE)
    bl = str(config.BLENDER_EXE)
    bake_py = str(config.PIPELINE_DIR / "bake.py")
    paint_py = str(config.PIPELINE_DIR / "paint.py")
    gun_py = str(HERE / "stielhandgranate.py")

    if not paint_only:
        if not world_only:
            print("[3] Baking Stielhandgranate 24 FPV (2048px)...")
            run_cmd(
                [bl, "-b", "--factory-startup", "-t", "8", "-P", bake_py, "--",
                 gun_py, str(WORK / "sth24_fpv.npz"), str(WORK / "sth24_fpv_maps.npz"), "2048", "fpv"],
                WORK / "bake_fpv.log",
            )
        print("[3] Baking Stielhandgranate 24 World 4-LODs (1024px)...")
        run_cmd(
            [bl, "-b", "--factory-startup", "-t", "8", "-P", bake_py, "--",
             gun_py, str(WORK / "sth24_world.npz"), str(WORK / "sth24_world_maps.npz"), "1024", "world"],
            WORK / "bake_world.log",
        )

    print("[3] Painting textures...")
    if not world_only:
        print("  FPV  :", run_cmd([py, paint_py, gun_py, str(WORK / "sth24_fpv_maps.npz"), str(WORK / "W_STH24FPV.BMP")]).strip())
    print("  World:", run_cmd([py, paint_py, gun_py, str(WORK / "sth24_world_maps.npz"), str(WORK / "W_STH24W.BMP")]).strip())

    # 3. Graft FPV (.4ds) onto stock w_sthndgrFPV.4ds
    fpv_out = PACK_MODELS / "w_sthndgrFPV.4ds"
    if not world_only:
        fpv_counts = wk.graft_fpv(
            stock_fpv_4ds=config.UNPACKED_MODELS_DIR / "w_sthndgrFPV.4ds",
            npz_path=WORK / "sth24_fpv.npz",
            tex_name="W_STH24FPV.BMP",
            out_4ds=fpv_out,
            clip_base="#FPVSTHgranIdle1",
            drop_envmap=True,
        )
        verify_roundtrip(fpv_out)
        tv = sum(v for v, _ in fpv_counts.values())
        tt = sum(t for _, t in fpv_counts.values())
        print(f"[4] FPV grafted (w_sthndgrFPV.4ds): {fpv_counts} -> TOTAL {tv} verts / {tt} tris (roundtrip OK)")

    # 4. Graft World (.4ds) onto stock w_sthndgr.4ds (stock spans y=[-170.9, +97.0] vs FPV [-75.5, +199.5] -> scale=0.98, turned about x, dy=+24 mm)
    zw = np.load(str(WORK / "sth24_world.npz"))
    lod_meshes = [(zw[f"v|w_sthndgr|{k}"].astype(float), zw[f"f|w_sthndgr|{k}"].astype(int)) for k in range(4)]
    X_w = np.eye(4)
    X_w[:3, :3] = np.diag([0.98, -0.98, -0.98])                      # the game's carried one has its head at the bottom: half a turn, or soldiers hold it by the head (12-28)
    X_w[3, 1] = 0.0240

    wld_out = PACK_MODELS / "w_sthndgr.4ds"
    wld_counts = wk.graft_world(
        stock_world_4ds=config.UNPACKED_MODELS_DIR / "w_sthndgr.4ds",
        lod_meshes=lod_meshes,
        tex_name="W_STH24W.BMP",
        out_4ds=wld_out,
        xform_4x4=X_w,
        distances=(25.0, 144.0, 625.0, 0.0),
    )
    # Trim stock's unused 2nd material (`W_STHTOPFPV.BMP`) so world model has 1 clean unified atlas material!
    rig = h4.load(str(wld_out))
    rig["materials"] = [rig["materials"][0]]
    h4.save(rig, str(wld_out))
    verify_roundtrip(wld_out)
    print(f"[4] World grafted (w_sthndgr.4ds, 4 LODs): {wld_counts} (roundtrip OK)")

    if not world_only:
        shutil.copy(WORK / "W_STH24FPV.BMP", PACK_MAPS / "W_STH24FPV.BMP")
    shutil.copy(WORK / "W_STH24W.BMP", PACK_MAPS / "W_STH24W.BMP")

    # 5. Verification renders
    print("[5] Rendering Stielhandgranate 24 verification sheets...")
    tex_f = PACK_MAPS / "W_STH24FPV.BMP"
    tex_w = PACK_MAPS / "W_STH24W.BMP"

    imgs_close = [
        wk.render_view(fpv_out, tex_f, mode="ortho", yaw=90,  pitch=0,  W=620, Hh=500),  # front (-Z stencil side!)
        wk.render_view(fpv_out, tex_f, mode="ortho", yaw=180, pitch=0,  W=620, Hh=500),  # side profile
        wk.render_view(fpv_out, tex_f, mode="ortho", yaw=135, pitch=20, zoom=1.1, W=620, Hh=500),  # 3/4 stencil + top lid
        wk.render_view(fpv_out, tex_f, mode="ortho", yaw=135, pitch=-25, zoom=1.1, W=620, Hh=500),  # 3/4 knurled cap
    ]
    wk.save_sheet(imgs_close, WORK / "final_closeups.png", cols=2)

    imgs_hands = [
        wk.render_view(fpv_out, tex_f, mode="hip",   clip_base="#FPVSTHgranIdle1", frame=0,  with_hands=True, W=640, Hh=480),
        wk.render_view(fpv_out, tex_f, mode="ortho", yaw=135, pitch=12, clip_base="#FPVSTHgranIdle1", frame=0, with_hands=True, zoom=0.95, W=640, Hh=480),
        wk.render_view(fpv_out, tex_f, mode="ortho", yaw=215, pitch=14, clip_base="#FPVSTHgranIdle1", frame=0, with_hands=True, zoom=0.95, W=640, Hh=480),
        wk.render_view(fpv_out, tex_f, mode="ortho", yaw=45,  pitch=12, clip_base="#FPVSTHgranIdle1", frame=0, with_hands=True, zoom=1.05, W=640, Hh=480),
    ]
    wk.save_sheet(imgs_hands, WORK / "final_in_hands.png", cols=2)

    imgs_wld = [
        wk.render_view(wld_out, tex_w, mode="ortho", yaw=90, pitch=0, lod=k, W=540, Hh=440)
        for k in range(4)
    ]
    wk.save_sheet(imgs_wld, WORK / "final_world_lods.png", cols=2)

    print("DONE! Stielhandgranate 24 staged in", config.BUILD_PACK_DIR)


if __name__ == "__main__":
    main()
