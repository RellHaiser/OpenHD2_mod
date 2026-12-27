"""pistol_hands.py : the game's hand on the four pistols of pistols.py. Their clips are pistol4ds.py's copies of the Colt's, where the trigger slides and the finger never moves.
    py -3 tools/guns/pistols/pistol_hands.py fit p38       (about 40 s; writes fingers_p38.json)
    py -3 tools/guns/pistols/pistol_hands.py apply p38 DIR (build_pistols.py does this right after it has made the clips; once for each making)"""
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.dont_write_bytecode = True
if len(sys.argv) > 2 and sys.argv[1] in ("fit", "apply"):
    os.environ["PISTOL"] = sys.argv[2]
sys.path[:0] = [str(HERE), str(ROOT)]
import config

config.setup_sys_path()
import hand_fit as HF
import numpy as np
import own_clips as OC
import pistols as P
import shapes as SH

GUN = P.GUN
# clips, trigger pin and slide (photo pixels), half as wide: frame, slide, left and right grip, rounding of the grips; degrees the trigger turns; photo row of the fingertip; tuck: the grip is so short that the little finger goes round the magazine's rest afterwards
D = {"p38": dict(starts=((13, -5, 6), (12, -10, 6), (10, -12, 4), (9, -15, 3), (12, -14, 0), (8, -10, 6)), clip="#FPVWp38", q=P.P38, grip="grip", pin=(718, 285), slide=(427, 1146, 92, 226), wf=11.2, gl=13.0, gr=14.8, r=4.0, turn=12.0, row=372, mf=10.0),
     "b34": dict(clip="#FPVBe34", q=P.B34, grip="panel", pin=(640, 322), slide=(161, 1040, 111, 240), wf=11.4, gl=13.2, gr=15.0, r=1.3, turn=11.0, row=425, mf=8.7, under=True, starts=((0, 0, 0), (13, -1, 0), (13, -3, 0), (13, 1, 1), (12, -2, 2), (11, 0, -2))),
     "hp35": dict(clip="#FPVHipw", q=P.HP, grip="panel", pin=(311, 170), slide=(72, 761, 28, 95), wf=11.6, gl=13.3, gr=15.8, r=1.5, turn=11.0, row=212, mf=10.7, tuck=True),
     "m35a": dict(clip="#FPVMl35", q=P.M35, grip="panel", pin=(576, 266), slide=(101, 858, 135, 208), wf=10.8, gl=13.4, gr=14.0, r=1.6, turn=11.0, row=318, mf=8.6)}[GUN]
G = lambda q: np.array(SH.simp([P.G(u) for u in q], .25))


def flip():
    """From the clip's gun axes to the photo's: the small tilt taken back."""
    F = np.eye(4)
    F[1:3, 1:3] = [[P._c, -P._s], [P._s, P._c]]
    a, _ = P._tilt(np.eye(3), np.eye(3))
    assert np.abs(a @ F[:3, :3] - np.eye(3)).max() < 1e-9 or np.abs(a @ F[:3, :3].T - np.eye(3)).max() < 1e-9
    return F if np.abs(a @ F[:3, :3] - np.eye(3)).max() < 1e-9 else np.block([[F[:3, :3].T, np.zeros((3, 1))], [np.zeros((1, 3)), np.ones((1, 1))]])


def spec():
    q = D["q"]
    fr, gr, fl, gu = G(q["frame"]), G(q[D["grip"]]), G(q["floor"]), np.array([P.G(u) for u in q["guard"]])
    x0, x1, y0, y1 = D["slide"]
    sl = np.array([P.G(u) for u in ((x0, y1), (x1, y1), (x1, y0), (x0, y0))])

    def rest(p):
        return HF.plate(fl, p, -D["mf"], D["mf"], .6)

    # a finger rest at the magazine's foot (Beretta): the little finger lies in its curve, in front; under the magazine nothing may be (it also has to come out that way)
    below = np.array([(-100.0, fl[:, 1].max() - .5), (-46.5, fl[:, 1].max()), *[(-43.0, -54.2), (-39.5, -58.3), (-36.2, -61.2)], (-36.2, -95.0), (-100.0, -95.0)]) if D.get("under") else None

    def solids(p):
        return np.minimum.reduce(([] if D.get("tuck") else [rest(p)]) + ([HF.plate(below, p, -D["mf"], D["mf"], .6)] if D.get("under") else []) + [HF.plate(fr, p, -D["wf"], D["wf"], 1.0), HF.plate(sl, p, -P.HW, P.HW, 2.0), HF.plate(gr, p, 6.0, D["gr"], D["r"]), HF.plate(gr, p, -D["gl"], -6.0, D["r"]), HF.strip(gu, p, 2.8, 4.7)])

    hole = np.vstack([gu, [P.G(D["pin"])]])
    return HF.Spec("#FPVColt", solids, G(q["trigger"]), P.G(D["pin"]), D["turn"], half=3.6, flip=flip(), touch_y=P.Y(D["row"]), thumb_x=-(D["gl"] + 6.5), wrap=D["gl"], guard=(hole, 4.7),
                   late=rest if D.get("tuck") else None, loose=("4", "41", "42") if D.get("tuck") else (), starts=D.get("starts", ((0, 0, 0), (12, -4, 0), (12, -9, 2), (13, 1, -2), (12, -3, 6), (12, -8, -5))),
                   lo=(-26.0, -92.0, -128.0), hi=(26.0, 60.0, 34.0))


def apply(folder):
    F = np.linalg.inv(flip())
    z, y = P.G(D["pin"])
    pin = (np.r_[0.0, y * 1e-3, z * 1e-3, 1.0] @ F)[:3]
    g = np.array([P.G(u) for u in D["q"][D["grip"]]]).mean(0)
    return OC.make(folder, D["clip"], {"cock": tuple(pin)}, pull=(D["turn"], .0042, "slides"), fingers=HERE / ("fingers_%s.json" % GUN), flip=flip(), grip=(0.0, g[1] * 1e-3, g[0] * 1e-3), src=folder)


if __name__ == "__main__":
    if sys.argv[1] == "fit":
        HF.fit(spec, HERE / ("fingers_%s.json" % GUN))
    else:
        print(GUN, "hand in", len(apply(sys.argv[3])), "clips")
