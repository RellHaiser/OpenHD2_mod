"""Mines and charges: paint, attach to the game's own files, pictures. After `py -3 tools/bake_all.py smine tmine limpet clam dynamite bag`.
    py -3 tools/guns/explosives/build_explosives.py smine clam ...  [--no-paint]      (none = all six, two at a time)"""
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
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


def place(scale, move, turn=np.eye(3)):
    X = np.eye(4)
    X[:3, :3] = np.array(turn, float) * scale
    X[3, :3] = np.array(move) / 1e3
    return X


# the limpet's shape has the magnets' poles at z = 0, the game's at z = 47, away from the player and towards what it is stuck to: turned half round in both models (12-28)
HALF_TURN = place(1.0, (0, 0, 47), [[-1, 0, 0], [0, 1, 0], [0, 0, -1]])
# first person, carried, clip, textures, where the first-person model lies in the carried one (rows: where x, y, z go)
V = {
    "smine": ("w_antimanfpv", "w_antiman", "#FPVAntimanIdle1", "W_SMINE", place(1.30, (0, -3, 0))),
    "tmine": ("w_antitankfpv", "w_antitank", "#FPVAttmIdle1", "W_TMINE", place(0.63, (0, 24, 0))),
    "limpet": ("d_magmineFPV", "d_magmine", "#FPVMgMineIdle1", "W_LIMPET", HALF_TURN),
    "clam": ("w_chargefpv", "w_charge", "#FPVClamIdle1", "W_CLAMMK3", place(0.90, (0, 16, 0))),
    "dynamite": ("w_dynamitefpv", "w_dynamite", "#FPVDynaIdle1", "W_DYNACLK", place(1.0, (0, 0, 0), [[1, 0, 0], [0, 0, -1], [0, 1, 0]])),
    "bag": ("d_explbagfpv", "d_explbag", "#FPVexploIdle1", "W_EXPBAG", place(0.90, (0, 14, -5), [[1, 0, 0], [0, 0, 1], [0, -1, 0]])),
}


def roundtrip(path):
    raw = path.read_bytes()
    t = WORK / (path.name + ".rt")
    h4.save(h4.load(str(path)), str(t))
    same = t.read_bytes() == raw
    t.unlink()
    assert same, path


def one(k):
    fpv, wld, clip, tex, X = V[k]
    env = {**os.environ, "EXPL_VARIANT": k, "PYTHONDONTWRITEBYTECODE": "1"}
    out = [k]
    if "--no-paint" not in sys.argv:
        for half, end in (("world", "W"), ("fpv", "FPV")):
            r = subprocess.run([sys.executable, str(config.PIPELINE_DIR / "paint.py"), str(HERE / "explosives.py"), str(WORK / f"expl_{k}_{half}_maps.npz"), str(MAPS / f"{tex}{end}.BMP")], env=env, capture_output=True, text=True)
            assert r.returncode == 0, r.stderr[-900:]
            out.append("  " + r.stdout.strip().rsplit("(", 1)[-1])
    U = config.UNPACKED_MODELS_DIR
    # the moving parts are drawn in their own frames: put them where they lie in the idle clip, the tool takes that out again
    z = dict(np.load(WORK / f"expl_{k}_fpv.npz"))
    if k == "limpet":
        z["v|fpv_weapon|0"] = wk.xform_verts(z["v|fpv_weapon|0"].astype(float), HALF_TURN)
    R0, _, _ = wk.rel_pose(clip, 0, models_dir=U)
    over = {}
    for key in [q for q in z if q.startswith("v|") and "|fpv_weapon|" not in q]:
        part = key.split("|")[1].lower()
        if part not in R0:
            over[part] = np.eye(4)                                     # rests in the weapon itself (the Clam's first pencil)
        z[key] = wk.xform_verts(z[key].astype(float), R0.get(part, over.get(part)))
    np.savez(WORK / f"expl_{k}_fpv_placed.npz", **z)
    f = MODELS / f"{wk._find_ci(U, fpv + '.4ds').name}"
    n = wk.graft_fpv(wk._find_ci(U, fpv + ".4ds"), WORK / f"expl_{k}_fpv_placed.npz", f"{tex}FPV.BMP", f, clip, part_overrides=over, keep_scale=True)
    roundtrip(f)
    out.append(f"  first person {f.name}: {sum(a for a, _ in n.values())} v / {sum(b for _, b in n.values())} t {list(n)}")
    zw = np.load(WORK / f"expl_{k}_world.npz")
    g = MODELS / f"{wk._find_ci(U, wld + '.4ds').name}"
    m = wk.graft_world(wk._find_ci(U, wld + ".4ds"), [(zw[f"v|{wld}|{i}"].astype(float), zw[f"f|{wld}|{i}"].astype(int)) for i in range(4)], f"{tex}W.BMP", g, X)
    roundtrip(g)
    out.append(f"  carried {g.name}: {m}")
    return "\n".join(out)


if __name__ == "__main__":
    want = [a for a in sys.argv[1:] if not a.startswith("--")] or list(V)
    with ThreadPoolExecutor(2) as ex:
        for r in ex.map(one, want):
            print(r, flush=True)
