"""sten_clips.py : hands and clips of sten.py (ST_VARIANT). Two sets: #FPVSten (Mk 2 and Mk 2(S), the game's own name; it uses one set for both) with the hand round the tube stock, #FPVSt5 (Mk 5 and Mk 6(S)) with the hand on the pistol grip.
    sten_clips.py fit = right hand (fingers_<set>.json, about 30 s), left = left hand on the magazine and, when aiming, under barrel nut or canvas (left_<set>.json)
make(OUT) writes our copy of the game's #FPVSten clips. Changed: both hands lie on our gun and stay there; bolt and cocking hand go our 95 mm instead of the game's 128 (its Sten is 1.3 times too long); the trigger turns when a shot goes off."""
import functools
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
import left_hand as LH
import numpy as np
import outline as O
import own_clips as OC
import shapes as SH
import sten as M
import weapon_kit as wk

GAME = "#FPVSten"
SET = "grip" if M.W5 else "tube"
BASE = "#FPVSt5" if M.W5 else "#FPVSten"
ORIG = CLIPS = config.UNPACKED_MODELS_DIR
PULL = 12.0
F = np.diag([-1.0, 1.0, -1.0, 1.0])                                     # the clip's gun axes -> ours
F[3, 0] = M.XC
COCK = {"Reload": [(42, 0), (47, 1), (53, 1), (58, 0)], "Arm": [(32, 0), (38, 1), (45, 1), (49, 0)]}       # when the right hand is at the cocking handle


def ease(f, k):
    """Between the frames k[i] the values v[i], softly."""
    t = float(np.interp(f, *zip(*k)))
    return t * t * (3 - 2 * t)


def grip_clips(out):
    """The game's clips with the Thompson's finished right hand on our pistol grip: the game's Sten hand is turned for a tube stock and never came round a grip. The fit starts from these."""
    import json
    N = {k.lower(): v @ np.linalg.inv(wk.pose_clip("#FPVThom" + "Idle1", 0, models_dir=config.BUILD_PACK_DIR / "Models")[0]["fpv_weapon"]) for k, v in wk.pose_clip("#FPVThom" + "Idle1", 0, models_dir=config.BUILD_PACK_DIR / "Models")[0].items()}
    N0 = wk.pose_clip(GAME + "Idle1", 0, models_dir=ORIG)[0]
    I = np.linalg.inv(N0["fpv_weapon"]) @ F
    C = {k.lower(): v @ I for k, v in N0.items()}
    T, up = np.eye(4), lambda j: "bip01 r hand" if len(j) == 1 else "bip01 r finger" + (j[0] if j[1] in "10" else j[0] + "1")
    T[3, :3] = [.0062, 0, 0]                                            # the Thompson lies at x = -6.2
    H, h, tip = N["bip01 r hand"] @ T, C["bip01 r hand"], (N["bip01 r finger12"] @ T)[3, :3]
    want = np.array([tip[0] * 1e3, M.G(M.M5(702, 290))[1] + 1, M.ZT + 12.5])                              # the index's last joint before the trigger, as far as on the Thompson
    o = {"off": (want - tip * 1e3 + (H[3, :3] - h[3, :3]) * 1e3).tolist(), "h": LH.rot(H[:3, :3] @ h[:3, :3].T).tolist()}
    for j in LH.ALLJ:
        b = "bip01 r finger" + j
        o[j] = LH.rot((N[b] @ np.linalg.inv(N[up(j)]))[:3, :3] @ (C[b] @ np.linalg.inv(C[up(j)]))[:3, :3].T).tolist()
    out.mkdir(parents=True, exist_ok=True)
    (out / "hand.json").write_text(json.dumps(o))
    OC.make(out, GAME, {}, fingers=out / "hand.json", flip=F, grip=(0, -.010, -.110), firm=True, free=lambda ev, f: (ease(f, COCK[ev]) if ev in COCK else 0.0, np.zeros(3)), src=ORIG)


if M.W5:
    CLIPS = HERE / "work" / "clips_grip"
    if not (CLIPS / (GAME + "Reload.5DS")).exists():
        grip_clips(CLIPS)
    config.UNPACKED_MODELS_DIR = CLIPS                                  # hand_fit reads the clips there
LO, HI = (-26.0, -84.0, -186.0), (26.0, 70.0, -30.0)


@functools.lru_cache(None)
def spec():
    solids = HF.from_mesh(HERE / "work" / ("st_%s.glb" % M.VAR), ("trigger", "inner", "mag", "round", "bolt", "handle", "coil", "coil2", "swivel", "wire"), LO, HI)
    p = np.array(O.smooth(M.GUARD, 1))
    g = np.gradient(p, axis=0)
    n = np.stack([-g[:, 1], g[:, 0]], -1) / np.linalg.norm(g, axis=1)[:, None]
    a, b = p + n, p - n
    band = np.vstack([a, b[::-1]])
    trig = np.array(SH.simp(O.soft(M.TRIG, .5, 2, 2), .2))
    y = M.G(M.M5(702, 296))[1] if M.W5 else M.Y(400, 200)
    if M.W5:
        return HF.Spec(GAME, solids, trig, M.PIN, PULL, half=3.4, flip=F, touch_y=y, thumb_x=-(M.GW + 6.5), wrap=M.GW, guard=(band, 7.4), lo=LO, hi=HI, thumb_down=(.10, .55),
                       starts=((0, 0, 0), (0, 0, -8), (0, -6, -6), (1, 6, -8), (3, -8, 0), (0, 8, -14)))
    # round both tubes behind the mechanism; the thumb goes over the upper one and forward along its left side: standing up behind the cap, as in the game, it covers the sights of a gun of real size.
    # A new fit lays it there; fingers_tube.json has it lower, at the right of the tube (new_thumb.py): over the cap it still hid the front sight's foot
    return HF.Spec(GAME, solids, trig, M.PIN, PULL, half=3.4, flip=F, touch_y=y, thumb=(-10.0, 34.0, -166.0), thumb_pull=1.2, thumb_ahead=8.0, thumb_skin=1.5, wrap=5.0, guard=(band, 7.4), lo=LO, hi=HI, thumb_down=(.10, .75),
                   starts=((4, 0, -4), (6, 6, -8), (8, 10, -4), (4, 8, 2), (8, 0, -10), (6, 14, -10)))


# ---- left hand
RF = 20.2                                                               # between the barrel nut (18.2) and the canvas (22.2): one hold for both
rbox = lambda q, c, h, r: (lambda d: np.minimum(d.max(1), 0) + np.linalg.norm(np.maximum(d, 0), axis=1) - r)(np.abs(q - np.array(c)) - np.array(h) + r)


def mag(q):
    return rbox(q, ((M.MEND - 20) / 2, M.AX, (M.MZ0 + M.MZ1) / 2), ((-20 - M.MEND) / 2, M.WMAG + .2, (M.MZ1 - M.MZ0) / 2 + .2), 1.5)


def gun(q):
    """What stays when the magazine moves: casing, sleeve, magazine housing with catch and lock."""
    h0, h1 = M.Z(846) - 5.6, M.Z(976)
    return np.minimum.reduce([np.hypot(q[:, 0], q[:, 1] - M.AX) - 20.6, rbox(q, (-41, M.AX, (h0 + h1) / 2), (27.6, M.WH, (h1 - h0) / 2), .8), rbox(q, (-48, M.AX + 17, h0 + 7), (8, 6, 7.5), 1), rbox(q, (-60, M.AX, M.Z(997)), (2, 9.6, 9.6), 1), rbox(q, (-38, M.AX, M.Z(1000)), (22, 5.4, 7), 1)])


def fore(q):
    return np.maximum(np.hypot(q[:, 0], q[:, 1] - M.AX) - RF, np.abs(q[:, 2] - (M.S1 + 340) / 2) - (340 - M.S1) / 2)


def held():
    rest = wk.rel_pose(GAME + "Idle1", 0, models_dir=CLIPS)[0]["magazine"] @ F
    g = HOLDS
    return LH.Held(GAME, str(CLIPS), F, rest, grips={"mag": LH.Grip(mag, gun, moves=True, **g["mag"]), "fore": LH.Grip(fore, gun, **g["fore"])}, holds={"Idle1": {"mag": [0]}, "AimShot": {"fore": [0]}}, pin=True)


BACK = M.K * (M.XT - 200)                                               # so much further back lies the Mk 5's receiver: its trigger sits further forward
# whole hands of the game's (left_hand.search_hold): on the magazine 102 = its PPS-43's with the thumb of its PPSh (27): palm on top, four fingertips on the front, thumb closed behind; under the barrel nut the grip of the Thompson (76 with thumb 74)
HOLDS = {"mag": dict(foot=(-55.0, -12.0, -22.0 - BACK), hand=102, thumb_of=27, start=(-.006, .510, -.369), turn=.20, sig=(8, 8, 8)),
         "fore": dict(foot=(-30.3, 38.6, -36.5 - BACK), hand=76, thumb_of=74, start=(.959, -.393, .823), turn=.15, sig=(8, 8, 8))}


def weights(ev, f):
    a = {"Aim": lambda: ease(f, [(1, 0), (9, 1)]), "Daim": lambda: ease(f, [(1, 1), (9, 0)]), "AimShot": lambda: 1.0, "AimShtl": lambda: 1.0}.get(ev, lambda: 0.0)()
    on = {"Arm": lambda: ease(f, [(12, 0), (33, 1)]), "Disarm": lambda: ease(f, [(1, 1), (9, 0)]), "DisarmLST": lambda: ease(f, [(1, 1), (9, 0)])}.get(ev, lambda: 1.0)()
    return {"mag": (1 - a) * on, "fore": a * on}


def make(out):
    m = LH.Moves(held(), HERE / ("left_%s.json" % SET), weights)
    m.clear(("Aim", "Daim", "Arm", "Disarm", "DisarmLST", "Reload"), cache=HERE / "work" / ("detours_%s.json" % SET), after=(HERE / ("left_%s.json" % SET), __file__))
    pose = functools.lru_cache(None)(lambda ev, f: wk.rel_pose(GAME + ev, f, models_dir=CLIPS)[0]["gunlock"][3, :3].copy())
    lock = pose("Idle1", 0)
    way = lambda ev, f: float(np.clip((lock[2] - pose(ev, f)[2]) / .128, 0, 1))                      # 0 bolt back, 1 forward
    end = np.array([M.XC * 1e3 - 37.5, M.AX + 16.7, -M.HAND_Z])                                       # our knob, the bolt at the rear, in the clip's axes; the game's: -34.8, 54.8, 26.9

    def free(ev, f):
        if ev not in COCK:
            return 0.0, np.zeros(3)
        t = way(ev, f)
        return ease(f, COCK[ev]), (end - np.array([-34.8, 54.8, 26.9]) + [0, 0, (128 - M.TRAVEL) * t]) * 1e-3

    def shift(ev, f):
        t = {"Aim": f / 10, "AimShot": 1.0, "AimShtl": 1.0, "Daim": 1 - f / 10}.get(ev, 0.0)
        t = min(max(t, 0.0), 1.0)
        return np.array([0, 0, (105e-3 if M.W5 else 50e-3) * t * t * (3 - 2 * t)])

    evs = [p.name[len(GAME):-4] for p in Path(CLIPS).iterdir() if p.name.lower().startswith(GAME.lower()) and p.suffix.lower() == ".5ds"]
    tr = {}
    for ev in evs:
        mx = wk.rel_pose(GAME + ev, 0, models_dir=CLIPS)[2]
        tr[ev, "gunlock", "pos"] = [(f, lock - [0, 0, M.TRAVEL * 1e-3 * way(ev, f)]) for f in range(mx + 1)]
    pull = [(0, 1), (3, 1), (7, 0)]
    fj = HERE / ("fingers_%s.json" % SET)
    tmp = HERE / "work" / ("made_" + SET)
    tmp.mkdir(exist_ok=True)
    done = OC.make(tmp, GAME, {"cock": (M.XC, M.PIN[1] * 1e-3, -M.PIN[0] * 1e-3)}, pull=(PULL, 1.0, -1), squeeze={e: pull for e in ("Shot", "ShotLST", "AimShot", "AimShtl")}, left=m.left, left_bend=m.bend, fingers=fj if fj.exists() else None, flip=F,
                   grip=(0, -.010, -.150), firm=True, free=free, tracks=tr, shift=shift, src=CLIPS)
    for f in tmp.iterdir():
        if f.name.lower().startswith(GAME.lower()):
            shutil.copy2(f, Path(out) / (BASE + f.name[len(GAME):]))
    return done


if __name__ == "__main__":
    if "left" in sys.argv:
        LH.fit(held, HERE / ("left_%s.json" % SET))
    if "fit" in sys.argv:
        HF.fit(spec, HERE / ("fingers_%s.json" % SET))
