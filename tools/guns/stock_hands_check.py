"""stock_hands_check.py colt|tok|p08 [folder of the clips] : in every clip, how deep the right hand lies in the gun (mm), whether a lower finger is in the trigger guard, and in the reload whether the magazine passes through the fingers. '-' = the game's own clips."""
import os
import sys

os.environ["STOCK_HAND"] = sys.argv[1]
sys.dont_write_bytecode = True
import stock_hands as C
import config
import glob
import hand_fit as HF
import numpy as np
import weapon_kit as wk

D = sys.argv[2] if len(sys.argv) > 2 else str(config.BUILD_PACK_DIR / "Models")
D = str(config.UNPACKED_MODELS_DIR) if D == "-" else D
S, B = C.spec(), C.D["base"]
glb = C.HERE / C.D["dir"] / "work" / C.D["glb"]
names = {n for n, _, _ in C.SC.load(str(glb))}
mag = HF.from_mesh(glb, names - {"mag", "magbase", "magbtn"}, (-26., -92., -132.), (26., 62., 30.), (-C.D["x"], 0., 0.))
h = HF.Hand(S, "Idle1", 0)
part = {"thumb": "finger0", "index": "finger1", "palm": "hand", "middle": "finger2", "ring": "finger3", "little": "finger4"}
at = {k: np.nonzero(np.char.find(h.of, v) >= 0)[0] for k, v in part.items()}
M0 = h.N["magazine"]
for f5 in sorted(glob.glob(glob.escape(os.path.join(D, B)) + "*.5DS")):
    ev = os.path.basename(f5)[len(B):-4]
    mx = wk.pose_clip(B + ev, 0, models_dir=D)[1]
    deep, guard, m, when = {k: 0.0 for k in part}, 0.0, 0.0, None
    for f in range(0, mx + 1, 1 if ev.startswith(("Shot", "AimS")) else 2 if ev == "Reload" else 5):
        H = HF.Hand(S, ev, f, D)
        q = H.samples(H.N)
        d = S.solids(q)
        for k, i in at.items():
            deep[k] = max(deep[k], round(float(-d[i].min()), 1))
        guard = max(guard, float(-HF.plate(S.guard[0], q[h.others], -S.guard[1], S.guard[1], .3).min()))
        if ev == "Reload":                                                                       # the fingers in the magazine's own axes
            J = np.linalg.inv(H.N["magazine"]) @ M0
            p = (np.c_[q[h.others] * 1e-3, np.ones(len(h.others))] @ J)[:, :3] * 1e3
            v = float(-mag(p).min())
            if v > m:
                m, when = v, (f, str(h.of[h.others][mag(p).argmin()])[8:])
    print("%-5s %-10s in the gun %s  guard %.1f%s" % (C.GUN, ev, deep, max(0, guard), "  magazine through the fingers %.1f mm %s" % (m, when) if ev == "Reload" else ""))
