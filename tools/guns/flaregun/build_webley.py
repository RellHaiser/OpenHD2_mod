"""build_webley.py : the finished Webley signal pistol in build/pack. First `py -3 tools/bake_all.py web`, then paint (tools/paint.py webley.py work/web_fpv_maps.npz work/web_fpv.bmp, and _world)."""
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path[:0] = [str(Path(__file__).resolve().parent)]
import webley_clips as C
import numpy as np
import rig
import webley as W

mz = lambda dz=0.0: (.010, W.AX * 1e-3, -(W.Z(1081) + dz) * 1e-3)
rig.finish(C.HERE / "work", "web", C, "w_flaregunfpv.4ds", "w_flare.4ds", "w_flare", ("D_FLAREFPV.BMP", "W_FLAREW.BMP"), {"blsdum": mz()}, np.eye(4), {"blsdum": (-.010, W.AX * 1e-3, W.Z(1081) * 1e-3)})
