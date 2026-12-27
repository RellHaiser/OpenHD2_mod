"""build_nambu.py : the finished Nambu Type 14 in build/pack. First `py -3 tools/bake_all.py n14`, then paint (tools/paint.py nambu14.py work/n14_fpv_maps.npz work/n14_fpv.bmp, and _world)."""
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path[:0] = [str(Path(__file__).resolve().parent)]
import nambu_clips as C
import nambu14 as N
import numpy as np
import rig

mz = (N.OFFX * 1e-3, N.AX * 1e-3, N.Z(1137) * 1e-3)
X = np.diag([1.075, 1.075, 1.075, 1.0])                                 # the game's carried model against its first-person one
X[3, :3] = (-.0024, .0111, .0092)
rig.finish(C.HERE / "work", "n14", C, "w_taishofpv.4ds", "w_taisho.4ds", "w_taisho", ("W_TAISHOFPV.BMP", "W_TAISHOW.BMP"),
           {"blsdum": mz, "flash": (mz[0], mz[1], mz[2] + .012), "cardum": (N.OFFX * 1e-3, N.Y(158) * 1e-3, N.Z(600) * 1e-3)}, X, {"blsdum": (0, N.AX * 1e-3, N.Z(1137) * 1e-3)})
