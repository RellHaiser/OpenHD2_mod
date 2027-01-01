"""carbine_clips.py : hands and clips of carbine.py (CB_VARIANT). carbine_clips.py left = left hand (left.json, shared by all three), fit = right hand (fingers_m1.json for the M1 and M2, fingers_m1a1.json for the pistol grip).
make(OUT) writes our copy of the game's #FPVM1A1 clips (its M1's name); the folding M1A1's are called #FPVM1Fo, the M2's #FPVM2C (its sight has high cheeks and lies further back: held 40 mm further from the eye).
Changed against the game's: both hands lie on our gun, which is twice as thick; the bolt runs when an aimed shot is fired too (the game's stands still then); aimed, the gun lies 3 mm lower (our sights are at the real height) and further forward."""
import functools
import json
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.dont_write_bytecode = True
sys.path[:0] = [str(HERE), str(ROOT)]
import config

config.setup_sys_path()
import carbine as M
import hand_fit as HF
import left_grip
import left_hand as LH
import numpy as np
import outline as O
import own_clips as OC
import shapes as SH
import weapon_kit as wk

GAME = "#FPVM1A1"
BASE = "#FPVM1Fo" if M.FOLD else "#FPVM2C" if M.LATE else GAME
ORIG = CLIPS = config.UNPACKED_MODELS_DIR
PULL, AHEAD = 9.0, 100.0 if M.LATE else 60.0                                                  # degrees the trigger turns; mm the gun lies further forward when aimed
PIN = M.A((772, 225))
F = np.eye(4)
COCK = {"Reload": [(45, 0), (50, 1), (60, 1), (66, 0)], "Arm": [(31, 0), (37, 1), (53, 1), (60, 0)]}        # when the right hand is off the grip
TRIG = [(761, 222), (774, 222), (775.5, 236), (775, 247), (774, 257), (776, 268), (782, 278), (787.5, 283.6), (783, 286.4), (775, 281.5), (768.5, 271), (766, 258), (767, 246), (764, 236)]
GUARD = [(744, 229), (746.5, 240), (748, 251), (752, 264), (760, 276), (772, 284.5), (786, 288.4), (800, 288.6), (814, 285), (826, 277.4), (835, 267), (841, 254)]


def ease(f, k):
    t = float(np.interp(f, *zip(*k)))
    return t * t * (3 - 2 * t)


def grip_clips(out):
    """For the pistol grip: the game's clips with the Thompson's finished right hand (as for the PPS-43); the fit starts from these."""
    P = wk.pose_clip("#FPVThomIdle1", 0, models_dir=config.BUILD_PACK_DIR / "Models")[0]
    N = {k.lower(): v @ np.linalg.inv(P["fpv_weapon"]) for k, v in P.items()}
    N0 = wk.pose_clip(GAME + "Idle1", 0, models_dir=ORIG)[0]
    I = np.linalg.inv(N0["fpv_weapon"]) @ F
    C = {k.lower(): v @ I for k, v in N0.items()}
    T, up = np.eye(4), lambda j: "bip01 r hand" if len(j) == 1 else "bip01 r finger" + (j[0] if j[1] in "10" else j[0] + "1")
    T[3, :3] = [.0062, 0, 0]                                            # the Thompson lies at x = -6.2
    H, h, tip = N["bip01 r hand"] @ T, C["bip01 r hand"], (N["bip01 r finger12"] @ T)[3, :3]
    want = np.array([tip[0] * 1e3, M.YA(772, 258), M.ZA(774) + 12.5])
    o = {"off": (want - tip * 1e3 + (H[3, :3] - h[3, :3]) * 1e3).tolist(), "h": LH.rot(H[:3, :3] @ h[:3, :3].T).tolist()}
    for j in LH.ALLJ:
        b = "bip01 r finger" + j
        o[j] = LH.rot((N[b] @ np.linalg.inv(N[up(j)]))[:3, :3] @ (C[b] @ np.linalg.inv(C[up(j)]))[:3, :3].T).tolist()
    out.mkdir(parents=True, exist_ok=True)
    (out / "hand.json").write_text(json.dumps(o))
    OC.make(out, GAME, {}, fingers=out / "hand.json", flip=F, grip=(0, -.030, .045), firm=True, still=True, free=lambda ev, f: (ease(f, COCK[ev]) if ev in COCK else 0.0, np.zeros(3)), src=ORIG)


if M.FOLD:
    CLIPS = HERE / "work" / "clips_grip"
    if not (CLIPS / (GAME + "Reload.5DS")).exists():
        grip_clips(CLIPS)
    config.UNPACKED_MODELS_DIR = CLIPS                                  # hand_fit reads the clips there
LO, HI = ((-28.0, -84.0, -60.0), (28.0, 66.0, 130.0)) if M.FOLD else ((-28.0, -60.0, -70.0), (28.0, 66.0, 130.0))


@functools.lru_cache(None)
def spec():
    solids = HF.from_mesh(HERE / "work" / ("cb_%s.glb" % M.VAR), ("trigger", "inner", "mag", "round", "bolt", "handle", "swivel", "tubes", "plates", "leather", "fbutt"), LO, HI)
    p = np.array(O.smooth(GUARD, 1))
    g = np.gradient(p, axis=0)
    n = np.stack([-g[:, 1], g[:, 0]], -1) / np.linalg.norm(g, axis=1)[:, None]
    band = np.vstack([p + n * 1.4, (p - n * 1.4)[::-1]])
    A = dict(half=3.5, flip=F, guard=(band, 6.6), lo=LO, hi=HI)
    trig = np.array(SH.simp(O.soft(TRIG, .5, 2, 2), .2))
    if M.FOLD:
        return HF.Spec(GAME, solids, trig, PIN, PULL, touch_y=M.YA(772, 258), thumb_x=-21.0, wrap=14.6, thumb_down=(.10, .55), starts=((0, 0, 0), (0, 0, -8), (0, 5, -4), (1, -6, -6), (2, 4, 5), (0, 9, -10)), **A)
    return HF.Spec(GAME, solids, trig, PIN, PULL, touch_y=M.YA(772, 258), thumb_x=-19.0, wrap=13.0, thumb_down=(.0, .60), starts=((0, 0, 0), (0, 8, -6), (4, 0, -10), (2, -8, -4), (4, 6, 4), (0, 14, -12)), **A)


# ---- left hand
_x = 1230
_sec = lambda grow: np.array([(x, y) for x, y in M.sec(_x, 40)])


def fore(q):
    """The stock before the magazine, with the handguard on it."""
    s = _sec(0); s = np.vstack([s[s[:, 1] < M.WOOD - 1]])
    a = np.arctan2(s[:, 1] - 32, s[:, 0]); s = s[np.argsort(a)]
    z0, z1 = M.ZA(1010), M.ZA(1440)
    d = np.stack([HF.poly(s, q[:, :2]), np.abs(q[:, 2] - (z0 + z1) / 2) - (z1 - z0) / 2], -1)
    d = np.minimum(d.max(1), 0) + np.linalg.norm(np.maximum(d, 0), axis=1)
    return np.minimum(d, np.hypot(q[:, 0], q[:, 1] - 51.0) - 16.6)


_r = lambda a, b, c, d: np.array([(a, c), (b, c), (b, d), (a, d)], float)
MB = M.YA(950, 361)


def mag(q):
    return HF.plate(_r(M.MAG_Z[0], M.MAG_Z[1], MB - 1, 20), q, -7.5, 7.5, 1.2)


def gun(q):
    """What stays when the magazine moves: stock, housing."""
    return np.minimum.reduce([HF.plate(_r(-20, M.ZA(1012), M.YA(950, 221), 51), q, -21.6, 21.6, 6.0), HF.plate(_r(M.ZA(838), M.ZA(900), M.YA(880, 255), 14), q, -8, 8, .6), HF.plate(_r(M.ZA(744), M.ZA(842), M.YA(800, 290), 12), q, -6.6, 6.6, .6)])


HOLDS = json.loads((HERE / "holds.json").read_text()) if (HERE / "holds.json").exists() else {"fore": {}, "mag": {}, "grab": {}}


def held():
    rest = wk.rel_pose(GAME + "Idle1", 0, models_dir=ORIG)[0]["magazine"] @ F
    G = {k: {a: tuple(b) if isinstance(b, list) else b for a, b in v.items()} for k, v in HOLDS.items()}
    return LH.Held(GAME, str(CLIPS), F, rest, grips={"fore": LH.Grip(fore, None, **G["fore"]), "mag": LH.Grip(mag, gun, moves=True, **G["mag"]), "grab": LH.Grip(mag, None, moves=True, **G["grab"])},
                   holds={"Idle1": {"fore": [0]}, "Reload": {"grab": [12], "mag": [31]}}, pin=True)


def weights(ev, f):
    """Fore-end, the old magazine, the new one."""
    if ev == "Disarm":
        return {"fore": ease(f, [(1, 1), (12, 0)])}
    if ev == "Arm":
        return {"fore": ease(f, [(10, 0), (24, 1)])}
    if ev != "Reload":
        return {"fore": 1.0}
    a, b = ease(f, [(1, 0), (9, 1), (34, 1), (44, 0)]), float(np.interp(f, [24, 27], [1, 0]))
    return {"fore": 1 - a, "grab": a * b, "mag": a * (1 - b)}


ROUND = {"Reload": [(45, 0, 0), (46, 38, 0), (47, 48, 0), (48, 46, 0), (49, 40, 0), (50, 26, 0), (52, 0, 0), (58, 0, 0), (60, 20, 0), (62, 40, 0), (63, 46, 0), (64, 48, 0), (65, 38, 0), (66, 0, 0)],
         "Arm": [(31, 0, 0), (32, 38, 0), (33, 48, 0), (34, 46, 0), (35, 40, 0), (36, 26, 0), (39, 0, 0), (52, 0, 0), (54, 24, 0), (56, 42, 0), (57, 46, 0), (58, 48, 0), (59, 38, 0), (60, 0, 0)]}     # the pistol grip: (frame, mm to the right, mm up), round it instead of through it
KNOB = np.array([6.0, -2.0, -3.0]) * 1e-3                                # our handle against the game's


def make(out):
    m = LH.Moves(held(), HERE / "left.json", weights)
    m.clear(("Arm", "Disarm", "Reload"), cache=HERE / "work" / ("detours_%s.json" % M.VAR), after=(HERE / "left.json", __file__))
    lock = np.array(wk.rel_pose(GAME + "Idle1", 0, models_dir=ORIG)[0]["gunlock"][3, :3])
    eye = -np.array(wk.pose_clip(GAME + "AimShot", 0, models_dir=ORIG)[0]["fpv_weapon"])[3, :3]
    n = {e: wk.rel_pose(GAME + e, 0, models_dir=ORIG)[2] for e in ("Aim", "Daim", "AimShot")}

    def free(ev, f):
        t = ease(f, COCK[ev]) if ev in COCK else 0.0
        if not M.FOLD or ev not in ROUND:
            return t, KNOB
        k, x, y = zip(*ROUND[ev])
        t = max(t, 1e-3)
        return t, KNOB + np.array([np.interp(f, k, x), np.interp(f, k, y), 0]) * 1e-3 / t

    def shift(ev, f):
        t = min(max({"Aim": f / n["Aim"], "AimShot": 1.0, "AShot": 1.0, "Daim": 1 - f / n["Daim"]}.get(ev, 0.0), 0.0), 1.0)
        return np.array([eye[0], eye[1] - M.SIGHT * 1e-3, AHEAD * 1e-3]) * t * t * (3 - 2 * t)

    run = [(0, lock), (1, lock - [0, 0, M.TRAVEL * 1e-3]), (2, lock - [0, 0, M.TRAVEL * .45e-3]), (3, lock), (n["AimShot"], lock)]
    pull = [(0, 1), (3, 1), (7, 0)]
    fj = HERE / ("fingers_%s.json" % ("m1a1" if M.FOLD else "m1"))
    tmp = HERE / "work" / ("made_" + M.VAR)
    shutil.rmtree(tmp, ignore_errors=True)
    tmp.mkdir(parents=True)
    done = OC.make(tmp, GAME, {"cock": (0, PIN[1] * 1e-3, PIN[0] * 1e-3)}, pull=(PULL, 1.0, 1), squeeze={e: pull for e in ("Shot", "AimShot")}, left=m.left, left_bend=m.bend, fingers=fj if fj.exists() else None, flip=F,
                   grip=(0, -.030, .045) if M.FOLD else (0, .010, .010), firm=True, still=1.0, free=free, tracks={("AimShot", "gunlock", "pos"): run}, shift=shift, src=CLIPS)
    for f in tmp.iterdir():
        if f.name.lower().startswith(GAME.lower()):
            shutil.copy2(f, Path(out) / (BASE + f.name[len(GAME):]))
    if BASE == GAME:
        left_grip.closed(out, BASE, HERE / "grip.json")
    return done


if __name__ == "__main__":
    if "left" in sys.argv:
        LH.fit(held, HERE / "left.json")
    if "fit" in sys.argv:
        HF.fit(spec, HERE / ("fingers_%s.json" % ("m1a1" if M.FOLD else "m1")))
