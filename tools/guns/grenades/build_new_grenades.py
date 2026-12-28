"""build_new_grenades.py : Full repeatable build for the 4 remaining WW2 Grenades (B1 + stock w_m1gran upgrade):
  1. srcm35 : Italian SRCM Mod. 35 "Red Devil"   -> w_srcm35fpv.4ds / w_srcm35.4ds (W_SRCM35FPV/W.BMP, #FPV69GB*)
  2. mk2    : US Mk 2 "Pineapple" Fragmentation  -> w_m1granfpv.4ds / w_m1gran.4ds (W_MK2FPV/W.BMP,    #FPV69GB*)
  3. f1     : Soviet F-1 "Limonka" Defensive     -> w_f1granfpv.4ds / w_f1gran.4ds (W_F1FPV/W.BMP,     #FPV69GB*)
  4. m39egg : German Eihandgranate 39 (M39 Egg)  -> w_m39eggfpv.4ds / w_m39egg.4ds (W_M39EGGFPV/W.BMP, #FPVGnew69*)

Each grenade gets:
  - 2048x2048 Cycles-baked & RH-painted FPV model with animated pin/ring/spoon or screw-off cap
  - 1024x1024 4-LOD carried world model (5 / 12 / 25 / 0 m) with root frame renamed to output stem + working RW dummy
  - Byte-identical 4DS roundtrip verification & full visual verification sheets (closeups, in-hands/action, 4-LOD world)

Usage:
  python build_new_grenades.py                      # build all 4
  python build_new_grenades.py srcm35 mk2           # build specific variants
  python build_new_grenades.py --paint-only         # repaint & regraft only (skip Sculta & Blender bake)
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
import new_grenades as NG
import sculta as SC
import weapon_kit as wk

WORK = HERE / "work"
PACK_MODELS = config.BUILD_PACK_DIR / "Models"
PACK_MAPS = config.BUILD_PACK_DIR / "Maps"

VARIANTS = {
    "srcm35": {
        "label": "Italian SRCM Mod. 35",
        "fpv_out": "w_srcm35fpv.4ds",
        "wld_out": "w_srcm35.4ds",
        "wld_root": "w_srcm35",
        "tex_fpv": "W_SRCM35FPV.BMP",
        "tex_wld": "W_SRCM35W.BMP",
        "donor_fpv": "w_No36aFPV.4ds",
        "donor_wld": "w_No36a.4ds",
        "clip_idle": "#FPV69GBIdle1",
        "clip_shot": "#FPV69GShot",
        "shot_frame": 12,
        "wld_scale": 1.20,
        "wld_dy": 0.0,
    },
    "mk2": {
        "label": "US Mk 2 Pineapple",
        "fpv_out": "w_m1granfpv.4ds",
        "wld_out": "w_m1gran.4ds",
        "wld_root": "w_m1gran",
        "tex_fpv": "W_MK2FPV.BMP",
        "tex_wld": "W_MK2W.BMP",
        "donor_fpv": "w_No36aFPV.4ds",
        "donor_wld": "w_No36a.4ds",
        "clip_idle": "#FPV69GBIdle1",
        "clip_shot": "#FPV69GShot",
        "shot_frame": 12,
        "wld_scale": 1.20,
        "wld_dy": 0.0,
    },
    "f1": {
        "label": "Soviet F-1 Limonka",
        "fpv_out": "w_f1granfpv.4ds",
        "wld_out": "w_f1gran.4ds",
        "wld_root": "w_f1gran",
        "tex_fpv": "W_F1FPV.BMP",
        "tex_wld": "W_F1W.BMP",
        "donor_fpv": "w_No36aFPV.4ds",
        "donor_wld": "w_No36a.4ds",
        "clip_idle": "#FPV69GBIdle1",
        "clip_shot": "#FPV69GShot",
        "shot_frame": 12,
        "wld_scale": 1.20,
        "wld_dy": 0.0,
    },
    "m39egg": {
        "label": "German M39 Egg",
        "fpv_out": "w_m39eggfpv.4ds",
        "wld_out": "w_m39egg.4ds",
        "wld_root": "w_m39egg",
        "tex_fpv": "W_M39EGGFPV.BMP",
        "tex_wld": "W_M39EGGW.BMP",
        "donor_fpv": "w_No69FPV.4ds",
        "donor_wld": "w_No69.4ds",
        "clip_idle": "#FPVGnew69Idle1",
        "clip_shot": "#FPVGnew69Shot",
        "shot_frame": 14,
        "wld_scale": 1.00,
        "wld_dy": -0.0112,
    },
}

ALL_ORDER = ("srcm35", "mk2", "f1", "m39egg")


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


def build_one(var: str, paint_only: bool, world_only: bool):
    cfg = VARIANTS[var]
    tag = f"gren_{var}"
    env = os.environ.copy()
    env["GREN_VARIANT"] = var

    py = str(config.PYTHON_EXE)
    bl = str(config.BLENDER_EXE)
    bake_py = str(config.PIPELINE_DIR / "bake.py")
    paint_py = str(config.PIPELINE_DIR / "paint.py")
    gun_py = str(HERE / "new_grenades.py")

    print(f"\n================ {cfg['label']} ({var}) ================")

    # 1. Sculta FPV + 4 carried World LODs
    if not paint_only and not world_only:
        glb_fpv = WORK / f"{tag}.glb"
        rc, out = SC.run(NG.script(var), str(glb_fpv))
        assert rc == 0, out
        print("[1] Sculta FPV:", [l for l in out.splitlines() if l.startswith("OK")][-1])

    if not paint_only:
        lod_tris = []
        for k in range(4):
            og = WORK / f"{tag}_lod{k}.glb"
            rc, out = SC.run(NG.script_world(k, var), str(og))
            assert rc == 0, out
            pts = SC.load(str(og))
            lod_tris.append(sum(len(f) for _, _, f in pts))
        print(f"[2] Sculta World LOD0-3 tris: {lod_tris}")

    # 2. Blender Cycles bake (2048px FPV + 1024px World 4-LODs)
    if not paint_only:
        if not world_only:
            print(f"[3] Baking {var} FPV (2048px)...")
            run_cmd(
                [bl, "-b", "--factory-startup", "-t", "8", "-P", bake_py, "--",
                 gun_py, str(WORK / f"{tag}_fpv.npz"), str(WORK / f"{tag}_fpv_maps.npz"), "2048", "fpv"],
                env=env, log_path=WORK / f"bake_{var}_fpv.log",
            )
        print(f"[3] Baking {var} World 4-LODs (1024px)...")
        run_cmd(
            [bl, "-b", "--factory-startup", "-t", "8", "-P", bake_py, "--",
             gun_py, str(WORK / f"{tag}_world.npz"), str(WORK / f"{tag}_world_maps.npz"), "1024", "world"],
            env=env, log_path=WORK / f"bake_{var}_world.log",
        )

    # 3. Procedural paint
    if not world_only:
        print("  FPV  :", run_cmd([py, paint_py, gun_py, str(WORK / f"{tag}_fpv_maps.npz"), str(WORK / cfg["tex_fpv"])], env=env).strip())
    print("  World:", run_cmd([py, paint_py, gun_py, str(WORK / f"{tag}_world_maps.npz"), str(WORK / cfg["tex_wld"])], env=env).strip())

    # 4. Graft FPV (.4ds)
    fpv_out = PACK_MODELS / cfg["fpv_out"]
    if not world_only:
        fpv_counts = wk.graft_fpv(
            stock_fpv_4ds=config.UNPACKED_MODELS_DIR / cfg["donor_fpv"],
            npz_path=WORK / f"{tag}_fpv.npz",
            tex_name=cfg["tex_fpv"],
            out_4ds=fpv_out,
            clip_base=cfg["clip_idle"],
            drop_envmap=True,
        )
        verify_roundtrip(fpv_out)
        tv = sum(v for v, _ in fpv_counts.values())
        tt = sum(t for _, t in fpv_counts.values())
        print(f"[4] FPV grafted ({cfg['fpv_out']}): {fpv_counts} -> TOTAL {tv} verts / {tt} tris (roundtrip OK)")

    # 5. Graft World (.4ds, 4 LODs) & rename root frame to output stem
    zw = np.load(str(WORK / f"{tag}_world.npz"))
    root_name = cfg["wld_root"]
    lod_meshes = [(zw[f"v|{root_name}|{k}"].astype(float), zw[f"f|{root_name}|{k}"].astype(int)) for k in range(4)]

    X_w = np.eye(4)
    X_w[:3, :3] *= cfg["wld_scale"]
    X_w[3, 1] = cfg["wld_dy"]

    wld_out = PACK_MODELS / cfg["wld_out"]
    wld_counts = wk.graft_world(
        stock_world_4ds=config.UNPACKED_MODELS_DIR / cfg["donor_wld"],
        lod_meshes=lod_meshes,
        tex_name=cfg["tex_wld"],
        out_4ds=wld_out,
        xform_4x4=X_w,
        distances=(25.0, 144.0, 625.0, 0.0),
    )
    # Rename root frame to match output filename stem (required by weapon_check.py)
    m_wld = h4.load(str(wld_out))
    m_wld["frames"][0]["name"] = root_name
    h4.save(m_wld, str(wld_out))
    verify_roundtrip(wld_out)
    print(f"[4] World grafted ({cfg['wld_out']}, root={root_name}, 4 LODs): {wld_counts} (roundtrip OK)")

    # 6. Copy textures to build/pack/Maps/
    if not world_only:
        shutil.copy(WORK / cfg["tex_fpv"], PACK_MAPS / cfg["tex_fpv"])
    shutil.copy(WORK / cfg["tex_wld"], PACK_MAPS / cfg["tex_wld"])


def render_verifications(targets):
    print("\n[5] Rendering verification sheets...")

    # Combined 4x3 closeups & 4x3 in-hands/action sheets whenever all 4 exist in pack
    ready = [v for v in ALL_ORDER if (PACK_MODELS / VARIANTS[v]["fpv_out"]).exists()]
    if ready:
        imgs_close = []
        imgs_hands = []
        for v in ready:
            cfg = VARIANTS[v]
            fpv_p = PACK_MODELS / cfg["fpv_out"]
            tex_p = PACK_MAPS / cfg["tex_fpv"]
            imgs_close += [
                wk.render_view(fpv_p, tex_p, mode="ortho", yaw=180, pitch=0,  W=560, Hh=440),
                wk.render_view(fpv_p, tex_p, mode="ortho", yaw=225, pitch=20, zoom=1.1, W=560, Hh=440),
                wk.render_view(fpv_p, tex_p, mode="ortho", yaw=45,  pitch=20, zoom=1.1, W=560, Hh=440),
            ]
            imgs_hands += [
                wk.render_view(fpv_p, tex_p, mode="hip",   clip_base=cfg["clip_idle"], frame=0,                 with_hands=True, W=580, Hh=440),
                wk.render_view(fpv_p, tex_p, mode="ortho", yaw=215, pitch=16, clip_base=cfg["clip_idle"], frame=0, with_hands=True, zoom=1.05, W=580, Hh=440),
                wk.render_view(fpv_p, tex_p, mode="hip",   clip_base=cfg["clip_shot"], frame=cfg["shot_frame"], with_hands=True, W=580, Hh=440),
            ]
        wk.save_sheet(imgs_close, WORK / "final_closeups.png", cols=3)
        wk.save_sheet(imgs_hands, WORK / "final_in_hands.png", cols=3)

    # Per-variant 4-LOD world sheets
    for v in targets:
        cfg = VARIANTS[v]
        wld_p = PACK_MODELS / cfg["wld_out"]
        tex_w = PACK_MAPS / cfg["tex_wld"]
        imgs_wld = [
            wk.render_view(wld_p, tex_w, mode="ortho", yaw=180, pitch=0, lod=k, W=520, Hh=400)
            for k in range(4)
        ]
        wk.save_sheet(imgs_wld, WORK / f"final_world_lods_{v}.png", cols=2)


def main():
    WORK.mkdir(parents=True, exist_ok=True)
    PACK_MODELS.mkdir(parents=True, exist_ok=True)
    PACK_MAPS.mkdir(parents=True, exist_ok=True)

    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    paint_only = "--paint-only" in sys.argv
    world_only = "--world-only" in sys.argv
    targets = [a.lower() for a in args] if args else list(ALL_ORDER)
    for t in targets:
        assert t in VARIANTS, f"Unknown variant {t!r}"

    for v in targets:
        build_one(v, paint_only=paint_only, world_only=world_only)

    render_verifications(targets)
    print("\nDONE! Built grenades:", ", ".join(targets), "-> staged in", config.BUILD_PACK_DIR)


if __name__ == "__main__":
    main()
