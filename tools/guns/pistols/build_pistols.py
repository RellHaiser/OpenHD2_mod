"""build_pistols.py [p38] [b34] [hp35] [m35a] : the finished new pistols (models, their own copies of the Colt's clips, textures) in config.BUILD_PACK_DIR.
Before it: `python tools/bake_all.py p38 b34 hp35 m35a`, then for each gun and half `PISTOL=p38 python tools/paint.py tools/guns/pistols/pistols.py tools/guns/pistols/work/pis_p38_fpv_maps.npz tools/guns/pistols/work/pis_p38_fpv.bmp`."""
import shutil
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1])]
import config
import guns as G

M, T = config.BUILD_PACK_DIR / "Models", config.BUILD_PACK_DIR / "Maps"
for g in [a for a in sys.argv[1:] if a in G.GUNS] or G.GUNS:
    print(g, G.models(str(M), g)[:2], G.carried(str(M), g))
    shutil.copy(G.N + g + "_fpv.bmp", T / ("w_%sFPV.bmp" % g))
    shutil.copy(G.N + g + "_world.bmp", T / ("w_%s.bmp" % g))
    subprocess.run([sys.executable, "-B", str(HERE / "pistol_hands.py"), "apply", g, str(M)], check=True)      # the hand laid on the grip, the finger on the trigger
subprocess.run([sys.executable, "-B", str(HERE.parents[1] / "mips.py"), str(config.BUILD_PACK_DIR)], check=True)
