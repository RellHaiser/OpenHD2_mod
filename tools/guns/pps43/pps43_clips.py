"""pps43_clips.py : hands and clips of pps43.py. fit = right hand on the grip (fingers.json), left = left hand on the magazine (left.json). make(OUT) writes our copy of the game's #FPVPps43 clips.
Changed: both hands lie on our gun and stay there; the trigger turns when a shot goes off; the cocking hand goes to our handle; aimed, gun and arms lie 50 mm further forward, for a gun of real size stands right before the game's eye."""
import functools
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
import mag_hand
import numpy as np
import outline as O
import own_clips as OC
import pps43 as M
import shapes as SH
import weapon_kit as wk

GAME = BASE = "#FPVPps43"
ORIG = config.UNPACKED_MODELS_DIR
PULL = 13.0
F = np.diag([-1.0, 1.0, -1.0, 1.0])
F[3, 0] = M.XC
COCK = {"Reload": [(44, 0), (48, 1), (58, 1), (65, 0)], "Arm": [(31, 0), (36, 1), (52, 1), (59, 0)]}        # when the right hand is off the grip


def ease(f, k):
    t = float(np.interp(f, *zip(*k)))
    return t * t * (3 - 2 * t)


def grip_clips(out):
    """The game's clips with the Thompson's finished right hand on our grip, as for the Sten Mk 5 (sten_clips.py): fitted from the game's own hand it sat 15 mm too low, its thumb in the air. The fit starts from these."""
    import json
    P = wk.pose_clip("#FPVThomIdle1", 0, models_dir=config.BUILD_PACK_DIR / "Models")[0]
    N = {k.lower(): v @ np.linalg.inv(P["fpv_weapon"]) for k, v in P.items()}
    N0 = wk.pose_clip(GAME + "Idle1", 0, models_dir=ORIG)[0]
    I = np.linalg.inv(N0["fpv_weapon"]) @ F
    C = {k.lower(): v @ I for k, v in N0.items()}
    T, up = np.eye(4), lambda j: "bip01 r hand" if len(j) == 1 else "bip01 r finger" + (j[0] if j[1] in "10" else j[0] + "1")
    T[3, :3] = [.0062, 0, 0]                                            # the Thompson lies at x = -6.2
    H, h, tip = N["bip01 r hand"] @ T, C["bip01 r hand"], (N["bip01 r finger12"] @ T)[3, :3]
    want = np.array([tip[0] * 1e3, M.Y(712), M.ZT + 12.5])              # the index's last joint before the trigger, as far as on the Thompson
    o = {"off": (want - tip * 1e3 + (H[3, :3] - h[3, :3]) * 1e3).tolist(), "h": LH.rot(H[:3, :3] @ h[:3, :3].T).tolist()}
    for j in LH.ALLJ:
        b = "bip01 r finger" + j
        o[j] = LH.rot((N[b] @ np.linalg.inv(N[up(j)]))[:3, :3] @ (C[b] @ np.linalg.inv(C[up(j)]))[:3, :3].T).tolist()
    out.mkdir(parents=True, exist_ok=True)
    (out / "hand.json").write_text(json.dumps(o))
    OC.make(out, GAME, {}, fingers=out / "hand.json", flip=F, grip=(0, -.040, -.095), firm=True, free=lambda ev, f: (ease(f, COCK[ev]) if ev in COCK else 0.0, np.zeros(3)), src=ORIG)


CLIPS = HERE / "work" / "clips_grip"
if not (CLIPS / (GAME + "Reload.5DS")).exists():
    grip_clips(CLIPS)
config.UNPACKED_MODELS_DIR = CLIPS                                      # hand_fit reads the clips there
LO, HI = (-26.0, -114.0, -150.0), (26.0, 44.0, 16.0)


@functools.lru_cache(None)
def spec():
    solids = HF.from_mesh(HERE / "work" / "pps.glb", ("trigger", "inner", "mag", "round", "bolt", "handle", "spring", "stock", "butt"), LO, HI)
    p = np.array(O.smooth(M.GUARD, 1))
    g = np.gradient(p, axis=0)
    n = np.stack([-g[:, 1], g[:, 0]], -1) / np.linalg.norm(g, axis=1)[:, None]
    band = np.vstack([p + n, (p - n)[::-1]])
    return HF.Spec(GAME, solids, np.array(SH.simp(O.soft(M.TRIG, .5, 2, 2), .2)), M.PIN, PULL, half=3.2, flip=F, touch_y=M.Y(717), thumb_x=-(M.GW + 6.5), wrap=M.GW, guard=(band, 6.0), lo=LO, hi=HI, thumb_down=(.10, .55),
                   starts=((0, 0, 0), (0, 0, -8), (0, 5, -4), (1, -6, -6), (2, 4, 5), (0, 9, -10)))


# ---- left hand on the magazine
MAGP = np.array(SH.simp([M.G(q) for q in M.MAG], .4))
WELLP = np.array([M.G(q) for q in ((981, 688), (1057, 688), (1059, 716), (1070, 776), (1070, 785), (986, 795), (978, 735))])
CATCHP = np.array([M.G(q) for q in ((945, 690), (983, 690), (990, 775), (962, 768), (950, 752), (949, 720))])
LEVERP = np.array([M.G(q) for q in ((941, 768), (945, 757), (955, 753), (981, 772), (1018, 769), (1025, 774), (1022, 783), (988, 792), (970, 795), (956, 791), (946, 782))])
BODYP = np.array([M.G(q) for q in ((480, 604), (1200, 622), (1460, 632), (1520, 674), (1240, 665), (1168, 697), (480, 688))])


def mag(q):
    return HF.plate(MAGP, q, -M.WMAG, M.WMAG, 1.4)


def gun(q):
    """What stays when the magazine moves: its well, the catch with its lever, receiver, jacket."""
    return np.minimum.reduce([HF.plate(WELLP, q, -M.WH - 1, M.WH + 1, .8), HF.plate(CATCHP, q, -10.4, 10.4, .8), HF.plate(LEVERP, q, -M.WH - 1.6, M.WH + 1.6, .8), HF.plate(BODYP, q, -M.WL, M.WL, 1.0)])


# a hand of the game's Sten (left_hand.search_hold): all four fingers side by side round the front, thumb closed round the back. With its own hand (102) index and little finger went behind the magazine
HOLDS = {"mag": dict(foot=(-20, -34, 14), hand=45, start=(0.282, -0.087, -0.024), turn=.10, sig=(4, 4, 4))}


def held():
    rest = wk.rel_pose(GAME + "Idle1", 0, models_dir=CLIPS)[0]["magazine"] @ F
    return LH.Held(GAME, str(CLIPS), F, rest, grips={"mag": LH.Grip(mag, gun, moves=True, **HOLDS["mag"])}, holds={"Idle1": {"mag": [0]}}, pin=True)


def weights(ev, f):
    return {"mag": {"Arm": lambda: ease(f, [(16, 0), (30, 1)]), "Disarm": lambda: ease(f, [(1, 1), (10, 0)])}.get(ev, lambda: 1.0)()}


ROUND = {"Reload": [(42, 0, 0), (43, 8, 0), (44, 30, -4), (45, 42, -4), (46, 32, -10), (47, 26, -6), (49, 6, 0), (51, 10, 0), (54, 0, -10), (57, 0, 0), (59, 6, -4), (60, 18, -8), (61, 34, -6), (62, 42, -8), (63, 36, -8), (64, 22, -4), (65, 6, 0), (66, 0, 0)],
         "Arm": [(29, 0, 0), (30, 10, 0), (31, 34, 0), (32, 42, 0), (33, 36, -4), (34, 24, -10), (35, 12, -8), (37, 4, 0), (39, 10, 0), (42, 0, 0), (51, 0, 0), (53, 14, 0), (54, 26, -4), (55, 34, -10), (56, 42, -6), (57, 42, -6), (58, 34, -4), (59, 12, 0), (60, 0, 0)]}     # (frame, mm to the right, mm up): off the grip and back round it, not through it
KNOB = np.array([-2.0, -4.0, -4.0]) * 1e-3                                                                 # our handle against the game's, the clip's axes


def make(out):
    m = LH.Moves(held(), HERE / "left.json", weights)
    m.clear(("Arm", "Disarm"), cache=HERE / "work" / "detours.json", after=(HERE / "left.json", __file__))

    def free(ev, f):
        if ev not in COCK:
            return 0.0, KNOB
        k, x, y = zip(*ROUND[ev])
        t = max(ease(f, COCK[ev]), 1e-3)
        return t, KNOB + np.array([-np.interp(f, k, x), np.interp(f, k, y), 0]) * 1e-3 / t

    def shift(ev, f):
        t = min(max({"Aim": f / 10, "AimSh": 1.0, "Daim": 1 - f / 10}.get(ev, 0.0), 0.0), 1.0)
        return np.array([0, 0, M.AHEAD * 1e-3 * t * t * (3 - 2 * t)])

    pull = [(0, 1), (3, 1), (7, 0)]
    fj = HERE / "fingers.json"
    done = OC.make(out, GAME, {"cock": (M.XC, M.PIN[1] * 1e-3, -M.PIN[0] * 1e-3)}, pull=(PULL, 1.0, -1), squeeze={e: pull for e in ("Shot", "AimSh")}, left=m.left, left_bend=m.bend, fingers=fj if fj.exists() else None, flip=F,
                   grip=(0, -.040, -.095), firm=True, free=free, shift=shift, src=CLIPS, tracks=OC.open_bolt(GAME, wk.rel_pose(GAME + "Idle1", 0, models_dir=CLIPS)[0]["gunlock"][3, :3], 128.0, {"Reload": 51, "Arm": 39}, src=CLIPS))
    mag_hand.make(out)
    return done


if __name__ == "__main__":
    if "left" in sys.argv:
        LH.fit(held, HERE / "left.json")
    if "fit" in sys.argv:
        HF.fit(spec, HERE / "fingers.json")
