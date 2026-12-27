"""stock_hands.py : the game's hand on the Colt M1911A1, the TT-33 and both P08s, whose clips stay the game's own apart from the right hand. The TT-33's reload is the Colt's, whose grip leans more: its magazine leaves along its own grip (mag).
    py -3 tools/guns/stock_hands.py fit colt|tok|p08      (fingers_<gun>.json beside the gun's script)
    py -3 tools/guns/stock_hands.py apply colt|tok|p08    (our copy of the clips into build/pack/Models)"""
import functools
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.dont_write_bytecode = True
if len(sys.argv) > 2 and sys.argv[1] in ("fit", "apply"):
    os.environ["STOCK_HAND"] = sys.argv[2]
GUN = os.environ.get("STOCK_HAND", "colt")
# mag: way out of the magazine and how far its foot lies from the Colt's (own_clips.py). heel: bottom of the grip.
# folder, module, shape, clips, trigger outline and guard (photo pixels of the gun's script), row of the fingertip, how the trigger moves, middle of the gun (x, mm)
D = {"colt": dict(dir="colt1911", mod="colt1911", glb="colt1911.glb", base="#FPVColt", heel=-60.0, slide=4.2, row=396, pin=(905, 296), x=0.0,
                  trig=[(876, 322), (918, 322), (938, 366), (936, 424), (912, 466), (878, 474), (870, 464), (898, 434), (908, 396), (898, 354)],
                  guard=[(665, 300), (740, 298), (925, 305), (930, 495), (865, 506), (775, 506), (710, 476), (684, 412), (684, 344), (660, 306)], gw=5.6),
     "tok": dict(dir="tokarev", mod="tokarev", glb="tokarev.glb", base="#FPVTok", mag=((0, -1, -.188), (0, 0, .010)), heel=-61.0, slide=4.2, row=496, pin=(1090, 350), x=0.0,
                 trig=[(1042, 386), (1134, 386), (1166, 458), (1162, 546), (1126, 608), (1016, 616), (1006, 604), (1046, 558), (1062, 496), (1048, 434)],
                 guard=[(782, 368), (855, 368), (1182, 374), (1182, 636), (1085, 642), (960, 642), (866, 610), (824, 524), (812, 434)], gw=5.2),
     "p08": dict(dir="p08", mod="p08", glb="p08.glb", base="#FPVParab", heel=None, slide=None, row=556, pin=None, x=1.3,
                 trig=[(930, 444), (962, 444), (986, 496), (988, 558), (962, 608), (918, 636), (906, 628), (944, 594), (962, 548), (956, 502), (930, 474)],
                 guard=[(906 + 109 * c, 560 + 109 * s) for c, s in ((1, 0), (.87, .5), (.5, .87), (0, 1), (-.5, .87), (-.87, .5), (-1, 0), (-.87, -.5), (-.5, -.87), (0, -1), (.5, -.87), (.87, -.5))], gw=5.4)}[GUN]
sys.path[:0] = [str(HERE), str(HERE / D["dir"]), str(ROOT)]
import config

config.setup_sys_path()
import importlib

import hand_fit as HF
import numpy as np
import own_clips as OC
import sculta as SC

M = importlib.import_module(D["mod"])
OUT = Path(os.environ.get("HAND_OUT") or HERE / D["dir"] / ("fingers_%s.json" % GUN))
LO, HI = (-26.0, -92.0, -132.0), (26.0, 62.0, 30.0)


def flip():
    F = np.eye(4)
    F[3, 0] = -D["x"] * 1e-3
    return F


@functools.lru_cache(None)
def spec():
    glb = HERE / D["dir"] / "work" / D["glb"]
    grip = np.concatenate([np.asarray(v)[:, 0] * 1e3 - D["x"] for n, v, _ in SC.load(str(glb)) if n == "grip"])
    left = -float(np.percentile(grip, 2))
    solids = HF.from_mesh(glb, ("trigger", "round", "follow", "core"), LO, HI, (-D["x"], 0.0, 0.0))
    pin = M.G3(*D["pin"]) if D["pin"] else (-9.1, 35.5)                                          # the P08's: where the clips turn it
    return HF.Spec(D["base"], solids, np.array([M.G3(*q) for q in D["trig"]], float), pin, D["slide"] or 11.0, slides=bool(D["slide"]), half=3.4, flip=flip(), touch_y=M.G3(0, D["row"])[1], thumb_x=-(left + 6.5), wrap=left,
                   heel=D["heel"], guard=(np.array([M.G3(*q) for q in D["guard"]], float), D["gw"]), lo=LO, hi=HI, starts=((0, 0, 0), (4, -1, 0), (8, -2, 0), (4, -6, -1), (2, 3, -1), (6, -4, -4)) if D["heel"] is None else ((8, 0, -2), (4, -3, -1), (10, 2, 0), (10, -5, -6), (13, -4, -9), (12, -8, -3)))


def apply(out=None):
    S = spec()
    return OC.make(out or config.BUILD_PACK_DIR / "Models", D["base"], {}, mag=D.get("mag"), pull=(None, .0042, "slides") if D["slide"] else (None, 11.0, 1), fingers=OUT, flip=flip(), grip=(0.0, -.015, -.070))


if __name__ == "__main__":
    if sys.argv[1] == "fit":
        HF.fit(spec, OUT)
    else:
        print(GUN, "hand in", len(apply(sys.argv[3] if len(sys.argv) > 3 else None)), "clips")
