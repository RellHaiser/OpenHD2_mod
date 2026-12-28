"""build_type97.py : Full repeatable build for the Base-Game Japanese Type 97 Fragmentation Grenade (A1 remake):
  - Models/w_97typeFPV.4ds + Maps/W_T97FPV.BMP (2048x2048, #FPVGren97* rig: fpv_weapon + `zavlacka` + `provazek`)
  - Models/w_97type.4ds    + Maps/W_T97W.BMP   (1024x1024, 4 LODs 5/12/25/0 m)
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
import type97 as T97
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
        glb_fpv = WORK / "type97.glb"
        rc, out = SC.run(T97.script(), str(glb_fpv))
        assert rc == 0, out
        print("[1] Sculta FPV:", [l for l in out.splitlines() if l.startswith("OK")][-1])

    if not paint_only:
        for k in range(4):
            og = WORK / f"type97_lod{k}.glb"
            rc, out = SC.run(T97.script_world(k), str(og))
            assert rc == 0, out
            pts = SC.load(str(og))
            print(f"[2] Sculta World LOD{k}: {sum(len(f) for _,_,f in pts)} tris across {len(pts)} parts")

    # 2. Blender Cycles bake + RH-grade procedural paint
    py = str(config.PYTHON_EXE)
    bl = str(config.BLENDER_EXE)
    bake_py = str(config.PIPELINE_DIR / "bake.py")
    paint_py = str(config.PIPELINE_DIR / "paint.py")
    gun_py = str(HERE / "type97.py")

    if not paint_only:
        if not world_only:
            print("[3] Baking Type 97 FPV (2048px)...")
            run_cmd(
                [bl, "-b", "--factory-startup", "-t", "8", "-P", bake_py, "--",
                 gun_py, str(WORK / "type97_fpv.npz"), str(WORK / "type97_fpv_maps.npz"), "2048", "fpv"],
                WORK / "bake_fpv.log",
            )
        print("[3] Baking Type 97 World 4-LODs (1024px)...")
        run_cmd(
            [bl, "-b", "--factory-startup", "-t", "8", "-P", bake_py, "--",
             gun_py, str(WORK / "type97_world.npz"), str(WORK / "type97_world_maps.npz"), "1024", "world"],
            WORK / "bake_world.log",
        )

    print("[3] Painting textures...")
    if not world_only:
        print("  FPV  :", run_cmd([py, paint_py, gun_py, str(WORK / "type97_fpv_maps.npz"), str(WORK / "W_T97FPV.BMP")]).strip())
    print("  World:", run_cmd([py, paint_py, gun_py, str(WORK / "type97_world_maps.npz"), str(WORK / "W_T97W.BMP")]).strip())

    # 3. Graft FPV (.4ds) onto stock w_97typeFPV.4ds
    fpv_out = PACK_MODELS / "w_97typeFPV.4ds"
    if not world_only:
        fpv_counts = wk.graft_fpv(
            stock_fpv_4ds=config.UNPACKED_MODELS_DIR / "w_97typeFPV.4ds",
            npz_path=WORK / "type97_fpv.npz",
            tex_name="W_T97FPV.BMP",
            out_4ds=fpv_out,
            clip_base="#FPVGren97Idle1",
            drop_envmap=True,
            keep_scale=True,
        )
        verify_roundtrip(fpv_out)
        tv = sum(v for v, _ in fpv_counts.values())
        tt = sum(t for _, t in fpv_counts.values())
        print(f"[4] FPV grafted (w_97typeFPV.4ds): {fpv_counts} -> TOTAL {tv} verts / {tt} tris (roundtrip OK)")

    # 4. Graft World (.4ds) onto stock w_97type.4ds (stock spans y=[-57.2,+57.2], r=23.9 -> scale=0.66, dy=-45.0 mm!)
    zw = np.load(str(WORK / "type97_world.npz"))
    lod_meshes = [(zw[f"v|w_97type|{k}"].astype(float), zw[f"f|w_97type|{k}"].astype(int)) for k in range(4)]
    X_w = np.eye(4)
    X_w[:3, :3] *= 0.66
    X_w[3, 1] = -0.0450

    wld_out = PACK_MODELS / "w_97type.4ds"
    wld_counts = wk.graft_world(
        stock_world_4ds=config.UNPACKED_MODELS_DIR / "w_97type.4ds",
        lod_meshes=lod_meshes,
        tex_name="W_T97W.BMP",
        out_4ds=wld_out,
        xform_4x4=X_w,
        distances=(25.0, 144.0, 625.0, 0.0),
    )
    verify_roundtrip(wld_out)
    print(f"[4] World grafted (w_97type.4ds, 4 LODs): {wld_counts} (roundtrip OK)")

    if not world_only:
        shutil.copy(WORK / "W_T97FPV.BMP", PACK_MAPS / "W_T97FPV.BMP")
    shutil.copy(WORK / "W_T97W.BMP", PACK_MAPS / "W_T97W.BMP")

    # 5. Verification renders
    print("[5] Rendering Type 97 verification sheets...")
    tex_f = PACK_MAPS / "W_T97FPV.BMP"
    tex_w = PACK_MAPS / "W_T97W.BMP"

    imgs_close = [
        wk.render_view(fpv_out, tex_f, mode="ortho", yaw=180, pitch=0,  W=620, Hh=480),
        wk.render_view(fpv_out, tex_f, mode="ortho", yaw=225, pitch=20, zoom=1.1, W=620, Hh=480),
        wk.render_view(fpv_out, tex_f, mode="ortho", yaw=45,  pitch=20, zoom=1.1, W=620, Hh=480),
        wk.render_view(fpv_out, tex_f, mode="ortho", yaw=180, pitch=-60, zoom=1.1, W=620, Hh=480),
    ]
    wk.save_sheet(imgs_close, WORK / "final_closeups.png", cols=2)

    imgs_hands = [
        wk.render_view(fpv_out, tex_f, mode="hip",   clip_base="#FPVGren97Idle1", frame=0,  with_hands=True, W=640, Hh=480),
        wk.render_view(fpv_out, tex_f, mode="ortho", yaw=215, pitch=16, clip_base="#FPVGren97Idle1", frame=0, with_hands=True, zoom=1.0, W=640, Hh=480),
        wk.render_view(fpv_out, tex_f, mode="hip",   clip_base="#FPVGren97Shot",  frame=10, with_hands=True, W=640, Hh=480),
        wk.render_view(fpv_out, tex_f, mode="hip",   clip_base="#FPVGren97Shot",  frame=14, with_hands=True, W=640, Hh=480),
    ]
    wk.save_sheet(imgs_hands, WORK / "final_in_hands.png", cols=2)

    imgs_wld = [
        wk.render_view(wld_out, tex_w, mode="ortho", yaw=180, pitch=0, lod=k, W=540, Hh=420)
        for k in range(4)
    ]
    wk.save_sheet(imgs_wld, WORK / "final_world_lods.png", cols=2)

    print("DONE! Type 97 Grenade staged in", config.BUILD_PACK_DIR)


if __name__ == "__main__":
    main()
