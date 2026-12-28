"""Bazooka, Panzerschreck, Panzerfaust: paint and attach to the game's own files. After `py -3 tools/bake_all.py bazooka pschreck pfaust`.
    py -3 tools/guns/launchers/build_launchers.py bazooka ...  [--no-paint]      (none = all three)"""
import os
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
DIST = (25.0, 144.0, 625.0, 0.0)
# first person, carried, its loose round, clip, texture, where the first-person model lies in the carried one (mm), rest of the round there (mm)
V = {
    "bazooka": ("w_bazookFPV", "w_bazooka", "mag2", "#FPVBazIdle1", "W_BAZM9", (0.8, 81.9, -837.0), (-0.8, -3.2, 185.0)),
    "pschreck": ("w_pschrek_FPV", "w_panschr", "mag2", "d_#FPVPanzSIdle1", "W_PSCHR54", (-68.1, -42.0, 19.0), (66.5, 121.0, -345.0)),
    "pfaust": ("w_panzerFPV", "w_panzer", "mag1", "#FPVpanzerIdle1", "W_PFAUST60", (0.0, 0.0, 0.0), None),
}


def save(rig, path):
    h4.save(rig, str(path))
    t = WORK / (path.name + ".rt")
    h4.save(h4.load(str(path)), str(t))
    same = t.read_bytes() == path.read_bytes()
    t.unlink()
    assert same, path


def plain(rig, tex):
    for m in rig["materials"]:
        m["diffuse_map"] = tex
        if m["flags"] & h4.MTL_ENVMAP:
            m["flags"] &= ~h4.MTL_ENVMAP
            m.pop("env_ratio", None)
            m.pop("env", None)


def one(k):
    fpv, wld, mag, clip, tex, move, rest = V[k]
    env = {**os.environ, "LAUNCH_VARIANT": k, "PYTHONDONTWRITEBYTECODE": "1"}
    print(k, flush=True)
    if "--no-paint" not in sys.argv:
        for half, end in (("world", "W"), ("fpv", "FPV")):
            r = subprocess.run([sys.executable, str(config.PIPELINE_DIR / "paint.py"), str(HERE / "launchers.py"), str(WORK / f"lau_{k}_{half}_maps.npz"), str(MAPS / f"{tex}{end}.BMP")], env=env, capture_output=True, text=True)
            assert r.returncode == 0, (r.returncode, r.stderr[-900:])
            print("  painted", half, flush=True)
    U = config.UNPACKED_MODELS_DIR
    src = wk._find_ci(U, fpv + ".4ds")
    f = MODELS / src.name
    n = wk.graft_fpv(src, WORK / f"lau_{k}_fpv.npz", f"{tex}FPV.BMP", f, clip)
    rig = h4.load(str(f))
    rig["frames"][0]["pos"] = h4.load(str(src))["frames"][0]["pos"]               # the Panzerschreck's own frame is not at the origin
    save(rig, f)
    print(f"  first person {f.name}: {sum(a for a, _ in n.values())} v / {sum(b for _, b in n.values())} t {n}")

    z = np.load(WORK / f"lau_{k}_world.npz")
    lods = lambda q: [(z[f"v|{q}|{i}"].astype(float), z[f"f|{q}|{i}"].astype(int)) for i in range(4)]
    src = wk._find_ci(U, wld + ".4ds")
    g = MODELS / src.name
    X = np.eye(4)
    X[3, :3] = np.array(move) / 1e3
    m = wk.graft_world(src, lods(wld), f"{tex}W.BMP", g, X, distances=DIST)
    rig = h4.load(str(g))
    plain(rig, f"{tex}W.BMP")
    fr = next(q for q in rig["frames"] if q["name"].lower() == mag)
    fr["rot"], fr["scale"], fr["instance"] = (0.0, 0.0, 0.0, 1.0), (1.0, 1.0, 1.0), 0
    out = []
    for (v, t), dist in zip(lods(mag), DIST):
        v = v.copy()
        v[:, :3] -= np.array(rest) / 1e3 if rest else np.array(fr["pos"]) - X[3, :3]
        out.append(wk._pack_lod(dist, v, t, 1))
    fr["lods"] = out
    save(rig, g)
    print(f"  carried {g.name}: {m}, {mag} {[(len(v), len(t)) for v, t in lods(mag)]}")
    if k == "bazooka":                                                             # the loose rocket, as long as the game's own
        src = wk._find_ci(U, "w_bazammo.4ds")
        rig = h4.load(str(src))
        plain(rig, f"{tex}W.BMP")
        fr = rig["frames"][0]
        fr["instance"] = 0
        R = wk.trs((0.0, 0.0, 0.0), fr["rot"])
        out = []
        for (v, t), dist in zip(lods(mag), DIST):
            v = v.copy()
            v[:, :3] = (v[:, :3] - np.array(rest) / 1e3) * 0.83
            out.append(wk._pack_lod(dist, wk.into(v, R), t, 1))
        fr["lods"] = out
        save(rig, MODELS / src.name)
        print("  loose rocket", src.name)


if __name__ == "__main__":
    for a in [a for a in sys.argv[1:] if not a.startswith("--")] or list(V):
        one(a)
