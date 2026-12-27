"""rig.py : finishes a gun with its own clips in build/pack: textures, clips, first-person and carried model. Used by build_nambu.py and build_webley.py."""
from pathlib import Path

import config
import hd2_4ds as h4
import numpy as np
import weapon_kit as wk


def finish(work, tag, clips, fpv, world, frame, tex, dummies, X, world_dummies=None):
    """work/<tag>_{fpv,world}.{npz,bmp} -> the pack. clips: module with BASE and make(); fpv, world: file names of the game's models; tex: (first person, carried); dummies: metres, clip's gun axes; X: carried 4x4."""
    M, T, src = config.BUILD_PACK_DIR / "Models", config.BUILD_PACK_DIR / "Maps", config.UNPACKED_MODELS_DIR
    work = Path(work)
    for half, t in zip(("fpv", "world"), tex):
        (T / t).write_bytes((work / f"{tag}_{half}.bmp").read_bytes())
    print("clips:", *clips.make(M))
    out = M / fpv
    c = wk.graft_fpv(wk._find_ci(src, fpv), work / f"{tag}_fpv.npz", tex[0], out, clips.BASE + "Idle1", models_dir=M, dummies=dummies)
    print("first person", c, "vertices", sum(v for v, _ in c.values()), "triangles", sum(t for _, t in c.values()))
    z = np.load(work / f"{tag}_world.npz")
    L = [(z[f"v|{frame}|{k}"].astype(float), z[f"f|{frame}|{k}"].astype(int)) for k in range(4)]
    print("carried", wk.graft_world(wk._find_ci(src, world), L, tex[1], M / world, np.array(X, float), dummies=world_dummies or {}))
    for f in (out, M / world):
        t = work / "rt.tmp"
        h4.save(h4.load(str(f)), str(t))
        assert t.read_bytes() == f.read_bytes(), f
        t.unlink()
