"""webley_clips.py : hand and clips of webley.py. `py -3 tools/guns/flaregun/webley_clips.py` fits the hand again (fingers.json); make(OUT) writes our copy of the game's d_#FPVFlare clips."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.dont_write_bytecode = True
sys.path[:0] = [str(HERE), str(ROOT)]
import config

config.setup_sys_path()
import hand_fit as HF
import numpy as np
import outline as O
import own_clips as OC
import shapes as SH
import webley as W

BASE, PULL = "d_#FPVFlare", 16.0
G = lambda q: np.array(SH.simp([W.G(u) for u in q], .25))
FLIP = np.diag([-1.0, 1.0, -1.0, 1.0])
FLIP[3, 0] = .010
LEVER = [(478, 208), (480, 222), (452, 240), (412, 270), (404, 282), (392, 286), (384, 279), (388, 268), (424, 240), (454, 210)]


def spec():
    fr, st, gr, pl, ha, le, gu = G(W.FRAME), G(W.STRAP), G(W.GRIP), G(W.PLATE), G(W.HAMR), G(LEVER), np.array([W.G(u) for u in W.GUARD])
    r, z0 = W.m(83.5), W.Z(471)

    def solids(q):
        ring = np.maximum(np.hypot(q[:, 0], q[:, 1] - W.AX) - r, z0 - q[:, 2])
        return np.minimum.reduce([HF.plate(fr, q, -W.WF, W.WF, .9), HF.plate(st, q, -5.6, 5.6, .8), HF.plate(gr, q, 5.7, W.GWR, 5.0), HF.plate(gr, q, -W.GWL, -5.7, 5.0), HF.plate(pl, q, -7.0, 7.0, .4),
                                  HF.plate(ha, q, -3.8, 3.8, .4), HF.plate(le, q, -r - 2.2, -r + .6, .5), HF.strip(gu, q, 2.7, 4.6), ring])

    return HF.Spec(BASE, solids, np.array(SH.simp(O.soft(W.TRIG, .5, 2, 2), .2)), W.G(W.TRIGGER), PULL, half=3.6, flip=FLIP, shot=5, touch_y=W.Y(420), thumb_x=-(W.WF + 6.5), wrap=W.GWL, guard=(np.array([W.G(u) for u in W.GUARD]), 4.6), starts=((0, -6, -10), (0, 0, -12), (0, -12, -13), (2, -3, -7), (0, 5, -12), (0, -16, -15)), hi=(30.0, 72.0, 66.0), lo=(-34.0, -76.0, -100.0))


def make(out):
    back = lambda p: tuple((np.r_[np.array(p, float) * 1e-3, 1.0] @ np.linalg.inv(FLIP))[:3])
    at = lambda q: back((0.0, W.G(q)[1], W.G(q)[0]))
    fj = HERE / "fingers.json"
    return OC.make(out, BASE, {"cock": at(W.TRIGGER), "gunlock": at(W.LATCH), "hammer": at(W.HAMMER), "gunbarrel": at(W.HINGE)}, pull=(PULL, 11.0, -1), follow=("gunbarrel", "magazine", back(W.CART)),
                   fingers=fj if fj.exists() else None, flip=FLIP, grip=(0.0, 0.0, -.045))


if __name__ == "__main__":
    HF.fit(spec, HERE / "fingers.json")
