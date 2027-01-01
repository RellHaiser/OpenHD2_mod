"""thompson_clips.py : hands and clips of thompson.py (TH_VARIANT). thompson_clips.py fit = right hand on the grip (fingers.json, shared), left = left hand on fore-end and magazine (left.json, shared).
make(OUT) writes our copy of the game's #FPVThom clips; the M1928A1's are called #FPVTh28, because its handle is on top.
The game's clip models carry a scale (gun 0.7 long) that the game never uses, but our tools did: work/clips has copies without it (clips()).
Changed against the game's: both hands lie on our gun; the bolt runs when firing (the game's never does); the right hand pulls our cocking handle; when aiming the gun lies further forward, for a gun of real size has its peep 22 mm before the game's eye."""
import functools
import glob
import os
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.dont_write_bytecode = True
sys.path[:0] = [str(HERE), str(ROOT)]
import config

config.setup_sys_path()
import hand_fit as HF
import hd2_4ds as h4
import left_hand as LH
import numpy as np
import outline as O
import own_clips as OC
import shapes as SH
import left_grip
import sight_line
import thompson as M
import weapon_kit as wk

GAME = "#FPVThom"
BASE = "#FPVThom" if M.M1 else "#FPVTh28"
CLIPS = HERE / "work" / "clips"
PULL, AHEAD = 14.0, 135.0                                                # degrees the trigger turns; mm the gun lies further forward when aimed (40 until 12-28: the sights hid 37 % of the view above the aim, the game's gun 25 %)
F = np.eye(4)
F[3, 0] = -M.XC
LO, HI = (-26.0, -84.0, -134.0), (26.0, 62.0, 46.0)


def clips():
    CLIPS.mkdir(parents=True, exist_ok=True)
    for f in glob.glob(glob.escape(str(config.UNPACKED_MODELS_DIR)) + "/" + GAME + "*"):
        if f.lower().endswith(".4ds"):
            m = h4.load(f)
            for x in m["frames"]:
                if x["name"].lower() in ("fpv_weapon", "magazine"):
                    x["scale"] = (1.0, 1.0, 1.0)
            h4.save(m, str(CLIPS / os.path.basename(f)))
        else:
            shutil.copy2(f, CLIPS)


if not (CLIPS / (GAME + "Rel.5DS")).exists():
    clips()
ORIG = config.UNPACKED_MODELS_DIR
config.UNPACKED_MODELS_DIR = CLIPS                                      # hand_fit reads the clips there


@functools.lru_cache(None)
def spec():
    solids = HF.from_mesh(HERE / "work" / ("th_%s.glb" % M.VAR), ("trigger", "inner", "mag", "round", "bolt", "handle", "swivel"), LO, HI)
    out = [M.G(q) for q in ((588, 330), (588, 400), (745, 400), (745, 330), (722, 357))]
    inn = [M.G(q) for q in ((719, 375), (708, 389), (690, 396), (657, 397), (626, 396), (607, 389), (596, 375), (592, 357), (594, 344))]
    return HF.Spec(GAME, solids, np.array(SH.simp(O.soft(M.TRIG, .5, 2, 2), .2)), M.PIN, PULL, half=3.4, flip=F, touch_y=M.Y(362), thumb_x=-(M.GW + 6.5), wrap=M.GW, guard=(np.array(out + inn), M.WFR), lo=LO, hi=HI, thumb_down=(.10, .55),
                   starts=((0, 0, 0), (0, 0, -8), (0, -4, -14), (1, 4, -6), (3, -6, -6), (0, 6, -12)))


# ---- left hand
def fore(q):
    w = M.WFO
    sec = np.array([(w, M.AX + 1.4), (w, M.AX - 17), (w - 1.4, M.AX - 26), (w - 5.6, M.AX - 32.4), (w - 9, M.AX - 33.4), (-w + 9, M.AX - 33.4), (-w + 5.6, M.AX - 32.4), (-w + 1.4, M.AX - 26), (-w, M.AX - 17), (-w, M.AX + 1.4)], float)
    z0, z1 = M.Z(984), M.Z(M.W(1486, 0)[0])
    d = np.stack([HF.poly(sec, q[:, :2]), np.abs(q[:, 2] - (z0 + z1) / 2) - (z1 - z0) / 2], -1)
    d = np.minimum(d.max(1), 0) + np.linalg.norm(np.maximum(d, 0), axis=1)
    return np.minimum(d, np.hypot(q[:, 0], q[:, 1] - M.AX) - 12.0)


_r = lambda a, b, c, d: np.array([(a, c), (b, c), (b, d), (a, d)], float)
MB = M.G(M.W(960, 545))[1]


def mag(q):
    return np.minimum(HF.plate(_r(M.Z(748), M.Z(838), MB, 78), q, -M.WM - .2, M.WM + .2, 1.2), HF.plate(_r(M.Z(722), M.Z(750), MB, 62), q, -5.6, 5.6, .5))


def gun(q):
    """What stays when the magazine moves."""
    return np.minimum(HF.plate(_r(M.Z(588), M.Z(745), M.Y(400), 66), q, -M.WFR, M.WFR, .6), HF.plate(_r(-190, M.Z(889), M.Y(259), 104), q, -M.WR, M.WR, .6))


def held():
    rest = wk.rel_pose(GAME + "Idle1", 0, models_dir=CLIPS)[0]["magazine"] @ F
    # whole hands of the game's (left_hand.search_hand): 95 = the one that loads the flare pistol. Fore-end: 76 = its Panzerfaust's, turned 20 degrees at the wrist so that
    # all four fingers lie side by side on the right face, with the thumb of its Sten (74) in the groove at the left
    return LH.Held(GAME, str(CLIPS), F, rest, grips={"fore": LH.Grip(fore, gun, (-22.0, 13.0, 37.0), hand=76, thumb_of=74, start=(.26, .041, .232), turn=.12, sig=(6, 6, 8)), "mag": LH.Grip(mag, gun, (-12.0, 0, 8.0), hand=95, moves=True, sig=(5, 6, 7)),
                                                     "grab": LH.Grip(mag, None, (-12.0, 0, 8.0), hand=95, moves=True, sig=(10, 6, 10))},
                   holds={"Idle1": {"fore": [0]}, "Rel": {"grab": [17], "mag": [44]}}, pin=True)


def weights(ev, f):
    """Fore-end, the old magazine, the new one."""
    if ev != "Rel":
        return {"fore": 1.0}
    a, b = (lambda t: t * t * (3 - 2 * t))(float(np.interp(f, [4, 13, 53, 61], [0, 1, 1, 0]))), float(np.interp(f, [22, 32], [1, 0]))
    return {"fore": 1 - a, "grab": a * b, "mag": a * (1 - b)}


AROUND = {"Arm": [(0, (0, -34, 0)), (12, (0, -30, 0)), (20, (0, 0, 0)), (60, (0, 0, 0))]}       # the left hand comes to the fore-end from below, not through it


def make(out):
    m = LH.Moves(held(), HERE / "left.json", weights)
    m.clear(("Rel",), cache=HERE / "work" / "detours.json", after=(HERE / "left.json", __file__))
    lock = np.array(wk.rel_pose(GAME + "Idle1", 0, models_dir=CLIPS)[0]["gunlock"][3, :3])
    z_of = functools.lru_cache(None)(lambda ev, f: wk.rel_pose(GAME + ev, f, models_dir=CLIPS)[0]["gunlock"][2 + 1, 2] * 1e3)

    def left(ev, f, turned):
        o = m.left(ev, f, turned)
        if ev in AROUND:
            k, v = zip(*AROUND[ev])
            o = o + np.array([np.interp(f, k, [q[i] for q in v]) for i in range(3)]) * 1e-3 @ m.I
        return o

    def free(ev, f):
        """Arm: the right hand lets go of the grip and pulls the bolt back. Its way was drawn for a gun 0.7 long."""
        if ev != "Arm":
            return 0.0, np.zeros(3)
        t = float(np.interp(f, [20, 24, 43, 48], [0, 1, 1, 0]))
        g = z_of(ev, f)
        t = t * t * (3 - 2 * t)
        return t, np.array([(4.0 if M.M1 else -17.0) + 110 * (1 - t), -3.0 if M.M1 else 17.0, g * .3 + M.HAND_Z + 58]) * 1e-3

    def shift(ev, f):
        t = {"Aim": f / 10, "AimShot": 1.0, "Daim": 1 - f / 10}.get(ev, 0.0)
        t = min(max(t, 0.0), 1.0)
        return np.array([-.39, 0, AHEAD]) * 1e-3 * t * t * (3 - 2 * t)                      # -.39: the game's eye lies that far beside the gun, and the post stood left in the peep

    run = lambda n: [(0, lock), (1, lock + [0, 0, M.TRAVEL * 1e-3]), (2, lock + [0, 0, M.TRAVEL * .45e-3]), (3, lock), (n, lock)]
    fj = HERE / "fingers.json"
    tmp = HERE / "work" / "made"
    tmp.mkdir(exist_ok=True)
    pull = [(0, 1), (3, 1), (7, 0)]
    done = OC.make(tmp, GAME, {"cock": (M.XC, M.PIN[1] * 1e-3, M.PIN[0] * 1e-3)}, pull=(PULL, 1.0, 1), squeeze={"Shot": pull, "AimShot": pull}, left=left, left_bend=m.bend, fingers=fj if fj.exists() else None, flip=F, grip=(M.XC, -.010, -.070), firm=True,
                   free=free, tracks={("Shot", "gunlock", "pos"): run(20), ("AimShot", "gunlock", "pos"): run(14)}, shift=shift, src=CLIPS)
    for f in tmp.iterdir():
        if f.name.lower().startswith(GAME.lower()):
            shutil.copy2(f, Path(out) / (BASE + f.name[len(GAME):]))
    sight_line.lay(out, BASE, M.XC * 1e3, M.SIGHT)
    if M.M1:
        left_grip.closed(out, BASE, HERE / "grip.json")
    return done


if __name__ == "__main__":
    if "left" in sys.argv:
        LH.fit(held, HERE / "left.json", every=3)
    if "fit" in sys.argv:
        HF.fit(spec, HERE / "fingers.json")
