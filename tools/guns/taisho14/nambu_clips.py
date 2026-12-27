"""nambu_clips.py : hand and clips of nambu14.py. `py -3 tools/guns/taisho14/nambu_clips.py` fits the hand again (fingers.json); make(OUT) writes our copy of the game's #FPVTaisho clips."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.dont_write_bytecode = True
sys.path[:0] = [str(HERE), str(ROOT)]
import config

config.setup_sys_path()
import hand_fit as HF
import nambu14 as N
import numpy as np
import outline as O
import own_clips as OC
import shapes as SH

BASE, PULL = "#FPVTaisho", 16.0
G = lambda q: np.array(SH.simp([N.G(u) for u in q], .25))


def spec():
    fr, gr, cap, rec, gu = G(N.FRAME), G(N.GRIP), G(N.CAP + [(303, 606)]), G(N.REC), np.array([N.G(u) for u in N.GUARD])

    def solids(q):
        return np.minimum.reduce([HF.plate(rec, q, -N.WR, N.WR, .8), HF.plate(fr, q, -N.WF, N.WF, .8), HF.plate(gr, q, 6.4, N.GWR, 2.0), HF.plate(gr, q, -N.GWL, -6.4, 2.0), HF.plate(cap, q, -11.6, 11.6, .7), HF.strip(gu, q, 1.9, 4.8)])

    F = np.eye(4)
    F[3, 0] = -N.OFFX * 1e-3
    return HF.Spec(BASE, solids, np.array(SH.simp(O.soft(N.TRIG, .5, 2, 2), .2)), N.G(N.TRIGGER), PULL, flip=F, touch_y=N.Y(368), starts=((0, 0, 0), (0, -5, -4), (0, -9, -9), (0, -3, -8), (-1, -12, -12), (1, -6, 0)), thumb_x=-(N.GWL + 6.5), wrap=N.GWL, guard=(np.array([N.G(u) for u in N.GUARD]), 4.8))


def make(out):
    p = N.G(N.TRIGGER)
    f = N.G(N.WELL)
    way = (0.0, -np.cos(N.TILT), -np.sin(N.TILT))
    stock = (-.055, -.040)                                                                      # foot of the game's magazine (y, z), which the left hand holds
    fj = HERE / "fingers.json"
    return OC.make(out, BASE, {"cock": (N.OFFX * 1e-3, p[1] * 1e-3, p[0] * 1e-3)}, pull=(PULL, 10.0, 1), mag=(way, (0.0, f[1] * 1e-3 - stock[0], f[0] * 1e-3 - stock[1])),
                   fingers=fj if fj.exists() else None, flip=spec().flip)


if __name__ == "__main__":
    HF.fit(spec, HERE / "fingers.json")
