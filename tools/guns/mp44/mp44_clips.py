"""mp44_clips.py : hands and clips of mp44.py. mp44_clips.py left = left hand on the magazine housing (left.json), fit = right hand on the grip (fingers.json).
make(OUT) writes our copy of the game's #FPVSturm clips. Changed against the game's: both hands lie on our gun; the left one cocks at our handle, 48 mm further forward; the trigger moves; aimed, the gun stands 0.24 mm to the side, or the post is left of the notch."""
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
import mp44 as M
import numpy as np
import outline as O
import own_clips as OC
import shapes as SH
import weapon_kit as wk

GAME = BASE = "#FPVSturm"
CLIPS = config.UNPACKED_MODELS_DIR
PULL = 11.0
F = np.eye(4)
LO, HI = (-28.0, -84.0, -90.0), (28.0, 66.0, 110.0)


def ease(f, k):
    t = float(np.interp(f, *zip(*k)))
    return t * t * (3 - 2 * t)


@functools.lru_cache(None)
def spec():
    solids = HF.from_mesh(HERE / "work" / "mp44.glb", ("trigger", "inner", "mag", "round", "bolt", "handle"), LO, HI)
    p = np.array(O.smooth(M.BOW, 1))
    g = np.gradient(p, axis=0)
    n = np.stack([-g[:, 1], g[:, 0]], -1) / np.linalg.norm(g, axis=1)[:, None]
    band = np.vstack([p + n * 1.7, (p - n * 1.7)[::-1]])
    return HF.Spec(GAME, solids, np.array(SH.simp(O.soft(M.TRIG, .4, 2, 2), .2)), M.PIN, PULL, half=3.4, flip=F, guard=(band, 7.0), touch_y=M.Y(808), thumb_x=-(M.WGR + 6.5), wrap=M.WGR, lo=LO, hi=HI, thumb_down=(.10, .55),
                   starts=((0, 0, 0), (0, -6, -4), (0, 5, -6), (1, -12, 2), (2, 4, 6), (0, -10, -12)))


# ---- left hand on the magazine housing: palm at the front left, fingers round the front to the right side
_r = lambda a, b, c, d: np.array([(a, c), (b, c), (b, d), (a, d)], float)
BLOCKP = np.array(SH.simp(M.pts([q[:2] for q in M.BLOCK]), .3))


def well(q):
    """The housing, with the round tube and the handguard's end above it."""
    return np.minimum.reduce([HF.plate(BLOCKP, q, -M.WB - .6, M.WB + .6, 1.2), HF.plate(_r(M.Z(1098), M.Z(805), 74, 112), q, -16.2, 16.2, 5.0), HF.plate(_r(M.Z(805), M.Z(500), 60, 108), q, -18.2, 18.2, 6.0)])


def mag(q):
    a = np.array([(M.MF(y), y) for y in np.linspace(M.Y(1132), M.Y(784), 9)] + [(M.MR(y), y) for y in np.linspace(M.Y(784), M.Y(1172), 9)])
    return HF.plate(a, q, -12.8, 12.8, 1.2)


def rest_gun(q):
    return np.minimum(well(q), HF.plate(_r(M.Z(1330), M.Z(1100), M.Y(768), 74), q, -M.WL, M.WL, 1.0))


HOLDS = json.loads((HERE / "holds.json").read_text()) if (HERE / "holds.json").exists() else {"well": {}, "mag": {}}


def held():
    rest = wk.rel_pose(GAME + "Idle1", 0, models_dir=CLIPS)[0]["magazine"] @ F
    G = {k: {a: tuple(b) if isinstance(b, list) else b for a, b in v.items()} for k, v in HOLDS.items()}
    return LH.Held(GAME, str(CLIPS), F, rest, grips={"well": LH.Grip(lambda q: np.minimum(well(q), mag(q)), None, **G["well"]), "mag": LH.Grip(mag, rest_gun, moves=True, **G["mag"])},
                   holds={"Idle1": {"well": [0]}, "Reload": {"mag": [34]}}, pin=True)


COCK = {"Reload": [(44, 0), (49, 1), (56, 1), (62, 0)], "Arm": [(32, 0), (37, 1), (43, 1), (49, 0)]}       # the left hand at the handle


def weights(ev, f):
    if ev == "Arm":
        return {"well": ease(f, [(50, 0), (60, 1)])}
    if ev == "Disarm":
        return {"well": ease(f, [(1, 1), (12, 0)])}
    if ev != "Reload":
        return {"well": 1.0}
    a, b = ease(f, [(3, 0), (9, 1), (36, 1), (42, 0)]), ease(f, [(42, 1), (47, 0), (59, 0), (66, 1)])
    return {"well": (1 - a) * (1.0 if f < 40 else b), "mag": a}


KNOB = np.array([-6.0, 2.0, 48.0])                                       # our handle against the game's, mm
NUDGE = {"Reload": {50: (0, -3, 2), 51: (0, -6, 3), 52: (0, -5, 3), 53: (0, -4, 3), 54: (0, -2, 3), 57: (-4, 0, 0), 58: (-5, 0, 0)},
         "Arm": {36: (0, 0, 4), 37: (0, 0, 8), 38: (0, 0, 6), 39: (0, 0, 7), 40: (0, 0, 31), 41: (12, 0, -18), 42: (4, 0, 0)}}       # so that the index finger lies in front of the handle, not in it, mm a frame


def make(out):
    m = LH.Moves(held(), HERE / "left.json", weights)
    m.clear(("Arm", "Disarm", "Reload"), cache=HERE / "work" / "detours.json", after=(HERE / "left.json", __file__))
    n = {e: wk.rel_pose(GAME + e, 0, models_dir=CLIPS)[2] for e in ("Aim", "Daim")}
    A = np.array(wk.pose_clip(GAME + "AimSh", 0, models_dir=CLIPS)[0]["fpv_weapon"])
    side = float((np.array([0, M.line(0) * 1e-3, 0, 1]) @ A)[0])        # how far the sights stand beside the eye

    def left(ev, f, turned):
        t = ease(f, COCK[ev]) if ev in COCK else 0.0
        return m.left(ev, f, turned) + (KNOB * t + np.array(NUDGE.get(ev, {}).get(f, (0, 0, 0)), float)) * 1e-3 @ m.I

    def shift(ev, f):
        t = min(max({"Aim": f / n["Aim"], "AimSh": 1.0, "Daim": 1 - f / n["Daim"]}.get(ev, 0.0), 0.0), 1.0)
        return np.array([-side, 0, 0]) * t * t * (3 - 2 * t)

    pull = [(0, 1), (3, 1), (7, 0)]
    fj = HERE / "fingers.json"
    return OC.make(out, GAME, {"cock": (0, M.PIN[1] * 1e-3, M.PIN[0] * 1e-3)}, pull=(PULL, 1.0, 1), squeeze={e: pull for e in ("Shot", "AimSh")}, left=left, left_bend=m.bend, fingers=fj if fj.exists() else None, flip=F,
                   grip=(0, -.020, .010), firm=True, still=1.0, shift=shift, src=CLIPS)


if __name__ == "__main__":
    if "left" in sys.argv:
        LH.fit(held, HERE / "left.json")
    if "fit" in sys.argv:
        HF.fit(spec, HERE / "fingers.json")
