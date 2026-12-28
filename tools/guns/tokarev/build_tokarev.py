"""build_tokarev.py : Full repeatable build for the Sculta WW2 Soviet Tokarev TT-33 (A1 stock replacement).

Steps:
1. Run Sculta -> work/tokarev.glb (FPV) + work/tokarev_lod0/1/2.glb (clean solid carried world LODs)
2. Bake & paint FPV (2048px -> W_TOKAREV.BMP) and World 3-LODs (512px -> W_TOKAREVW.BMP)
3. Graft onto stock w_tokarevfpv.4ds & w_tokarev.4ds -> build/pack/Models/ & build/pack/Maps/
4. Validate .4ds roundtrip + render verification sheets:
   - final_closeups.png (left, right, rear-left 3/4, front-right 3/4)
   - final_in_hands.png (hip idle, left 3/4 idle, slide-lock ShotLST f=19, reload mag drop f=18)
   - grip_fit_check.png (close-up hand/finger clearance check on grip)
   - hammer_check.png (#FPVTokShot f=0 cocked, f=1 striking, f=2 slide back, f=3 return)
   - final_world_lods.png (LOD0, LOD1, LOD2 side + LOD0 3/4)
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

import tokarev as T
import sculta as SC
import weapon_kit as wk
import hd2_4ds as h4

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


def main():
    WORK.mkdir(parents=True, exist_ok=True)
    PACK_MODELS.mkdir(parents=True, exist_ok=True)
    PACK_MAPS.mkdir(parents=True, exist_ok=True)

    # 1. Sculta: full FPV + clean solid carried LOD0/1/2 meshes
    glb_fpv = WORK / "tokarev.glb"
    rc, out = SC.run(T.script(), str(glb_fpv))
    assert rc == 0, out
    print("[1] Sculta FPV:", [l for l in out.splitlines() if l.startswith("OK")][-1])

    for k in range(4):
        out_glb = WORK / f"tokarev_lod{k}.glb"
        rc, out = SC.run(T.script_world(k), str(out_glb))
        assert rc == 0, out
        pts = SC.load(str(out_glb))
        print(f"[2] Sculta World LOD{k}: {sum(len(f) for _,_,f in pts)} tris across {len(pts)} parts")

    # 2. Blender Cycles map bake + surf.py procedural paint (FPV 2048px + World 512px)
    py = str(config.PYTHON_EXE)
    bl = str(config.BLENDER_EXE)
    bake_py = str(config.PIPELINE_DIR / "bake.py")
    paint_py = str(config.PIPELINE_DIR / "paint.py")
    gun_py = str(HERE / "tokarev.py")

    if "--paint-only" not in sys.argv and "--world-only" not in sys.argv:
        print("[3] Baking FPV (2048px)...")
        run_cmd([bl, "-b", "--factory-startup", "-t", "8", "-P", bake_py, "--",
                 gun_py, str(WORK / "tokarev_fpv.npz"), str(WORK / "tokarev_fpv_maps.npz"), "2048", "fpv"],
                WORK / "bake_fpv.log")
    if "--paint-only" not in sys.argv:
        print("[3] Baking World 4-LODs (1024px)...")
        run_cmd([bl, "-b", "--factory-startup", "-t", "8", "-P", bake_py, "--",
                 gun_py, str(WORK / "tokarev_world.npz"), str(WORK / "tokarev_world_maps.npz"), "1024", "world"],
                WORK / "bake_world.log")

    print("[3] Painting textures...")
    if "--world-only" not in sys.argv:
        print(run_cmd([py, paint_py, gun_py, str(WORK / "tokarev_fpv_maps.npz"), str(WORK / "W_TOKAREV.BMP")]).strip())
    print(run_cmd([py, paint_py, gun_py, str(WORK / "tokarev_world_maps.npz"), str(WORK / "W_TOKAREVW.BMP")]).strip())

    # 3. Graft FPV (.4ds) & World (.4ds) onto stock rigs
    fpv_out = PACK_MODELS / "w_tokarevfpv.4ds"
    fpv_counts = wk.graft_fpv(
        stock_fpv_4ds=config.UNPACKED_MODELS_DIR / "w_tokarevfpv.4ds",
        npz_path=WORK / "tokarev_fpv.npz",
        tex_name="W_TOKAREV.BMP",
        out_4ds=fpv_out,
        clip_base="#FPVTokShot",
        dummies={
            "blsdum": (0.0, T.BORE_Y * 1e-3, 0.105),
            "flash":  (0.0, T.BORE_Y * 1e-3, 0.122),
            "shdum":  (0.004, T.BORE_Y * 1e-3, -0.015),
            "cardum": (0.008, (T.BORE_Y + 3.0) * 1e-3, 0.002),
        },
        drop_envmap=True,
    )
    tot_v = sum(v for v, _ in fpv_counts.values())
    tot_t = sum(t for _, t in fpv_counts.values())
    print(f"[4] FPV grafted: {fpv_counts} -> TOTAL {tot_v} verts / {tot_t} tris")
    assert tot_v <= config.FPV_VERT_LIMIT, f"FPV vert count {tot_v} exceeds limit {config.FPV_VERT_LIMIT}"

    # World model alignment: map FPV gun space onto stock w_tokarev.4ds
    # Stock w_tokarev.4ds: x=[-8.9,+8.9], y=[-47.0,+82.7], z=[-39.6,+167.3], blsdum=(-0.4,+59.6,+177.4), RW=(-5.9,-7.9,-10.5)
    zw = np.load(str(WORK / "tokarev_world.npz"))
    lod_meshes = [(zw[f"v|w_tokarev|{k}"].astype(float), zw[f"f|w_tokarev|{k}"].astype(int)) for k in range(4)]
    scale = 1.02
    X_world = np.eye(4)
    X_world[:3, :3] *= scale
    X_world[3, :3] = (-0.0004, 0.0075, 0.0620)

    wld_out = PACK_MODELS / "w_tokarev.4ds"
    wld_counts = wk.graft_world(
        stock_world_4ds=config.UNPACKED_MODELS_DIR / "w_tokarev.4ds",
        lod_meshes=lod_meshes,
        tex_name="W_TOKAREVW.BMP",
        out_4ds=wld_out,
        xform_4x4=X_world,
        distances=(25.0, 144.0, 625.0, 0.0),
        dummies={
            "blsdum": (0.0, T.BORE_Y * 1e-3, 0.106),
            "shdum":  (0.0, T.BORE_Y * 1e-3, -0.020),
            "cardum": (0.008, (T.BORE_Y + 3.0) * 1e-3, 0.002),
        },
    )
    print(f"[4] World grafted (4 LODs): {wld_counts}")

    shutil.copy(WORK / "W_TOKAREV.BMP", PACK_MAPS / "W_TOKAREV.BMP")
    shutil.copy(WORK / "W_TOKAREVW.BMP", PACK_MAPS / "W_TOKAREVW.BMP")

    # Validate .4ds binary roundtrip cleanly!
    for p4 in (fpv_out, wld_out):
        raw = p4.read_bytes()
        assert h4.dumps(h4.loads(raw)) == raw, f"Roundtrip mismatch on {p4}"
    print("[4] .4ds roundtrip verified byte-identical for FPV & World!")

    # 4. Verification renders
    print("[5] Rendering verification sheets...")
    tex_f = PACK_MAPS / "W_TOKAREV.BMP"
    tex_w = PACK_MAPS / "W_TOKAREVW.BMP"

    if "--world-only" not in sys.argv:
        imgs_close = [
            wk.render_view(fpv_out, tex_f, mode="ortho", yaw=180, pitch=0, W=760, Hh=520),
            wk.render_view(fpv_out, tex_f, mode="ortho", yaw=0,   pitch=0, W=760, Hh=520),
            wk.render_view(fpv_out, tex_f, mode="ortho", yaw=225, pitch=20, zoom=1.15, W=760, Hh=520),
            wk.render_view(fpv_out, tex_f, mode="ortho", yaw=38,  pitch=20, zoom=1.15, W=760, Hh=520),
        ]
        wk.save_sheet(imgs_close, WORK / "final_closeups.png", cols=2)

        imgs_hands = [
            wk.render_view(fpv_out, tex_f, mode="hip",   clip_base="#FPVTokIdle1",   frame=0,  with_hands=True, W=760, Hh=520),
            wk.render_view(fpv_out, tex_f, mode="ortho", yaw=220, pitch=16, clip_base="#FPVTokIdle1",   frame=0,  with_hands=True, zoom=0.95, W=760, Hh=520),
            wk.render_view(fpv_out, tex_f, mode="ortho", yaw=35,  pitch=18, clip_base="#FPVTokShotLST", frame=19, with_hands=True, zoom=1.05, W=760, Hh=520),
            wk.render_view(fpv_out, tex_f, mode="ortho", yaw=165, pitch=12, clip_base="#FPVTokReload",  frame=18, with_hands=True, zoom=0.65, W=760, Hh=520),
        ]
        wk.save_sheet(imgs_hands, WORK / "final_in_hands.png", cols=2)

        # Dedicated grip-fit close-up sheet (verify ZERO finger/thumb clipping!)
        imgs_grip = [
            wk.render_view(fpv_out, tex_f, mode="ortho", yaw=205, pitch=14, clip_base="#FPVTokIdle1", frame=0, with_hands=True, zoom=1.35, W=760, Hh=520),
            wk.render_view(fpv_out, tex_f, mode="ortho", yaw=155, pitch=-8, clip_base="#FPVTokIdle1", frame=0, with_hands=True, zoom=1.35, W=760, Hh=520),
            wk.render_view(fpv_out, tex_f, mode="ortho", yaw=25,  pitch=10, clip_base="#FPVTokIdle1", frame=0, with_hands=True, zoom=1.35, W=760, Hh=520),
            wk.render_view(fpv_out, tex_f, mode="hip",   clip_base="#FPVTokIdle1", frame=0, with_hands=True, W=760, Hh=520),
        ]
        wk.save_sheet(imgs_grip, WORK / "grip_fit_check.png", cols=2)

        # Dedicated hammer-action & slide-blowback check (#FPVTokShot f=0,1,2,3)
        imgs_ham = [
            wk.render_view(fpv_out, tex_f, mode="ortho", yaw=180, pitch=0, clip_base="#FPVTokShot", frame=f, with_hands=False, zoom=0.92, W=640, Hh=440)
            for f in (0, 1, 2, 3)
        ]
        wk.save_sheet(imgs_ham, WORK / "hammer_check.png", cols=2)

    imgs_wld = [
        wk.render_view(wld_out, tex_w, mode="ortho", yaw=180, pitch=0, lod=0, W=600, Hh=420),
        wk.render_view(wld_out, tex_w, mode="ortho", yaw=180, pitch=0, lod=1, W=600, Hh=420),
        wk.render_view(wld_out, tex_w, mode="ortho", yaw=180, pitch=0, lod=2, W=600, Hh=420),
        wk.render_view(wld_out, tex_w, mode="ortho", yaw=180, pitch=0, lod=3, W=600, Hh=420),
    ]
    wk.save_sheet(imgs_wld, WORK / "final_world_lods.png", cols=2)
    subprocess.run([sys.executable, str(Path(__file__).resolve().parents[1] / "stock_hands.py"), "apply", "tok"], check=True)      # the right hand in our copy of the clips
    print("DONE! Outputs ready in", config.BUILD_PACK_DIR)


if __name__ == "__main__":
    main()
