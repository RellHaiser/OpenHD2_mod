"""ppsh41_clips.py : hands and clips of ppsh41.py. fit = right hand round the stock's wrist (fingers.json), left = left hand on the drum (left.json). make(OUT) writes our copy of the game's #FPVSpag clips.
Changed: both hands lie on our gun and stay there; the trigger turns when a shot goes off; the cocking hand goes to our handle (20 mm further back); aimed, gun and arms lie 50 mm further forward, for the end of a gun of real size stands right before the game's eye."""
import functools
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.dont_write_bytecode = True
sys.path[:0] = [str(HERE), str(ROOT)]
import config

config.setup_sys_path()
import hand_fit as HF
import left_hand as LH
import numpy as np
import outline as O
import own_clips as OC
import ppsh41 as M
import shapes as SH
import weapon_kit as wk

GAME = BASE = "#FPVSpag"
CLIPS = config.UNPACKED_MODELS_DIR
PULL = 13.0
F = np.eye(4)
LO, HI = (-28.0, -84.0, -84.0), (28.0, 66.0, 112.0)


@functools.lru_cache(None)
def spec():
    solids = HF.from_mesh(HERE / "work" / "ppsh.glb", ("trigger", "inner", "drum", "lid", "key", "round", "bolt", "handle", "sling"), LO, HI)
    p = np.array(O.smooth(M.GUARD, 1))
    g = np.gradient(p, axis=0)
    n = np.stack([-g[:, 1], g[:, 0]], -1) / np.linalg.norm(g, axis=1)[:, None]
    band = np.vstack([p + n * 1.1, (p - n * 1.1)[::-1]])
    return HF.Spec(GAME, solids, np.array(SH.simp(O.soft(M.TRIG, .5, 2, 2), .2)), M.PIN, PULL, half=3.2, flip=F, touch_y=M.Y(366), thumb_x=-19.0, wrap=12.0, guard=(band, 6.2), lo=LO, hi=HI, thumb_down=(.0, .60),
                   starts=((0, -12, 0), (0, -16, -8), (2, -8, 4), (0, -20, 4), (2, -14, -14), (-1, -6, -6)))


# ---- left hand on the drum
_a = np.radians(-M.TILT)
_R = np.array([[1, 0, 0], [0, np.cos(_a), -np.sin(_a)], [0, np.sin(_a), np.cos(_a)]])
_C = np.array([0, M.CD[1], M.CD[0]])
rbox = lambda q, c, h, r: (lambda d: np.minimum(d.max(1), 0) + np.linalg.norm(np.maximum(d, 0), axis=1) - r)(np.abs(q - np.array(c)) - np.array(h) + r)


def drum(q):
    v = (q - _C) @ _R
    d = np.stack([np.hypot(v[:, 0], v[:, 1]) - M.RD - .8, np.abs(v[:, 2] - .4) - M.TD - .6], -1) + 1.6
    return np.minimum(d.max(1), 0) + np.linalg.norm(np.maximum(d, 0), axis=1) - 1.6


def gun(q):
    """What stays when the drum moves: housing on both sides of it, catch, guard, wood, jacket."""
    b = lambda X0, X1, Y0, Y1, w: rbox(q, (0, (M.Y(Y0) + M.Y(Y1)) / 2, (M.Z(X0) + M.Z(X1)) / 2), (w, abs(M.Y(Y0) - M.Y(Y1)) / 2, (M.Z(X1) - M.Z(X0)) / 2), 1)
    return np.minimum.reduce([b(782, 848, 250, 341, 18), b(926, 984, 240, 296, 18), b(926, 948, 290, 341, 17.4), b(762, 842, 341, 359, 5.6), b(556, 700, 341, 403, 6.4), b(560, 784, 259, 342, 21), b(984, 1476, 224, 296, 15.6), b(782, 984, 228, 262, 15.6)])


HOLDS = {"mag": dict(foot=(-20, -12, 8), hand=27, turn=.15, sig=(8, 8, 8))}        # its own hand of the game was the best of all (search_hold), only moved out to our larger drum


def held():
    rest = wk.rel_pose(GAME + "Idle1", 0, models_dir=CLIPS)[0]["magazine"] @ F
    return LH.Held(GAME, str(CLIPS), F, rest, grips={"mag": LH.Grip(drum, gun, moves=True, **HOLDS["mag"])}, holds={"Idle1": {"mag": [0]}}, pin=True)


def ease(f, k):
    t = float(np.interp(f, *zip(*k)))
    return t * t * (3 - 2 * t)


def weights(ev, f):
    on = {"Arm": lambda: ease(f, [(26, 0), (42, 1)]), "Disarm": lambda: ease(f, [(1, 1), (10, 0)]), "DisarmLST": lambda: ease(f, [(1, 1), (10, 0)])}.get(ev, lambda: 1.0)()
    return {"mag": on}


COCK = {"Reload": [(48, 0), (50, 1), (61, 1), (65, 0)], "Arm": [(42, 0), (44, 1), (57, 1), (60, 0)]}


def make(out):
    m = LH.Moves(held(), HERE / "left.json", weights)
    m.clear(("Arm", "Disarm", "DisarmLST", "Reload"), cache=HERE / "work" / "detours.json", after=(HERE / "left.json", __file__))
    free = lambda ev, f: (ease(f, COCK[ev]) if ev in COCK else 0.0, np.array([4.0, -5.0, -19.5]) * 1e-3)

    def shift(ev, f):
        t = {"Aim": f / 10, "AimShot": 1.0, "AimSlst": 1.0, "Daim": 1 - f / 10}.get(ev, 0.0)
        t = min(max(t, 0.0), 1.0)
        return np.array([0, 0, M.AHEAD * 1e-3 * t * t * (3 - 2 * t)])

    pull = [(0, 1), (3, 1), (7, 0)]
    fj = HERE / "fingers.json"
    return OC.make(out, GAME, {"cock": (0, M.PIN[1] * 1e-3, M.PIN[0] * 1e-3)}, pull=(PULL, 1.0, 1), squeeze={e: pull for e in ("Shot", "ShotLST", "AimShot", "AimSlst")}, left=m.left, left_bend=m.bend, fingers=fj if fj.exists() else None, flip=F,
                   grip=(0, .012, 0.0), firm=True, free=free, shift=shift, src=CLIPS)


if __name__ == "__main__":
    if "left" in sys.argv:
        LH.fit(held, HERE / "left.json")
    if "fit" in sys.argv:
        HF.fit(spec, HERE / "fingers.json")
