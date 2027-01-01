"""bren_clips.py : hands and clips of bren.py (BREN_VARIANT). bren_clips.py left = left hand under the receiver's front and on the magazine (left_<variant>.json), fit = right hand on the grip (fingers.json, the same for both).
make(OUT) writes our copy of the game's #FPVBren clips; the Mk 3's are called #FPVBre3. The game's Bren is carried in Idle1 (low at the right, no shot possible) and fires only lying, from Idle1up on; Up and Down lead from one to the other.
In Idle1 the left hand carries the gun from below, in front of the magazine: arm_pose() lays it there; the legs stay down and the handle folded as in the game. Lying, aiming and firing it stays there (the game shows no left hand then: BREN_LYING=0). Both hands lie on our gun, the right one cocks at our handle,
the trigger moves; aimed, the gun lies 45 mm further from the eye."""
import functools
import json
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
import bren as M
import hand_fit as HF
import hd2_4ds as h4
import hd2_5ds as h5
import left_grip
import left_hand as LH
import numpy as np
import outline as O
import own_clips as OC
import shapes as SH
import weapon_kit as wk

GAME = "#FPVBren"
BASE = "#FPVBre3" if M.M3 else GAME
ORIG = config.UNPACKED_MODELS_DIR
LYING = os.environ.get("BREN_LYING") != "0"                              # the left hand stays under the gun lying, aiming and firing too: standing it is out of the picture, so the hold would never be seen. 0 = none there, as in the game
CLIPS = HERE / "work" / ("clips_held_" + M.VAR + "_lying" * LYING)
PULL, AHEAD = 10.0, 45.0                                                 # degrees the trigger turns; mm the gun lies further from the eye when aimed: the sight then hides no more than the game's
F = np.eye(4)
LO, HI = (-30.0, -106.0, -60.0), (30.0, 60.0, 130.0)
ON = {"Idle1": [(0, 1), (99, 1)], "Up": [(9, 1), (20, 0)], "Down": [(4, 0), (15, 1)]}                # when the left hand is under the gun
if LYING:
    ON = {**{e: [(0, 1), (99, 1)] for e in ("Idle1", "Up", "Down", "Idle1up", "Shot", "Aim", "AimShot", "Daim", "Arm", "Disarm")}, "Reload": [(0, 1), (7, 0), (62, 0), (76, 1)]}


def ease(f, k):
    t = float(np.interp(f, *zip(*k)))
    return t * t * (3 - 2 * t)


DONOR = "#FPVThomIdle1"                                                  # our Thompson's left hand: palm up under a fore-end, four fingers up its right side, the thumb on the left
DROP, PALM = (0.0, -72.0), 352.0 if M.M3 else 240.0                                                             # where along the gun the middle of its knuckles lies. The Mk 1's further back: there our ZB 26 has its receiver too, which the game's table gives the Bren's Idle1up, Shot, Arm and Disarm (zb26/on_bren.py)


def arm_pose():
    """The left arm in the gun's axes: the Thompson's whole arm, moved until its hand lies under the receiver's front."""
    N = {k.lower(): v for k, v in wk.pose_clip(DONOR, 0, models_dir=config.BUILD_PACK_DIR / "Models")[0].items()}
    I = np.linalg.inv(N["fpv_weapon"])
    N = {k: v @ I for k, v in N.items()}
    c = np.mean([N["bip01 l finger" + j][3, :3] for j in "1234"], 0)
    T = np.eye(4)
    T[3, :3] = np.array([c[0] + DROP[0] * 1e-3, M.Y(DROP[1]) * 1e-3, M.Z(PALM) * 1e-3]) - c
    return {k: v @ T for k, v in N.items() if k.startswith("bip01 l ")}


def held_clips(out):
    """The game's clips with the left arm of arm_pose() while it is at the carrying handle."""
    out.mkdir(parents=True, exist_ok=True)
    P = {**arm_pose(), "fpv_weapon": np.eye(4)}
    arm = [k for k in P if k.startswith("bip01 l ")]
    for f5 in sorted(ORIG.glob(GAME + "*.5DS")):
        ev = f5.name[len(GAME):-4]
        m, a = h4.load(str(f5)[:-4] + ".4ds"), h5.load(str(f5))
        mx, up = a["frames"], {q["name"].lower(): (m["frames"][q["parent"] - 1]["name"].lower() if q["parent"] else None) for q in m["frames"]}
        W = [{k.lower(): v for k, v in wk.pose_clip(GAME + ev, f, models_dir=ORIG)[0].items()} for f in range(mx + 1)]
        ob = {o["name"].lower(): OC.keys_of(a, o) for o in a["objects"]}
        names = {o["name"].lower(): o["name"] for o in a["objects"]}
        for b in arm:
            r, p = [], []
            for f, w in enumerate(W):
                t = ease(f, ON[ev]) if ev in ON else 0.0
                if b.endswith("clavicle"):
                    want = P[b] @ np.linalg.inv(P["fpv_weapon"]) @ w["fpv_weapon"] @ np.linalg.inv(w[up[b]])
                else:
                    want = P[b] @ np.linalg.inv(P[up[b]])
                here = w[b] @ np.linalg.inv(w[up[b]])
                q0, q1 = np.array(wk.quat(here[:3, :3]), float), np.array(wk.quat(want[:3, :3]), float)
                q = q0 * (1 - t) + (q1 if q0 @ q1 >= 0 else -q1) * t
                r.append(q / np.linalg.norm(q))
                p.append((f, tuple(here[3, :3] * (1 - t) + want[3, :3] * t)))
            k = ob.setdefault(b, {})
            names.setdefault(b, next(q["name"] for q in m["frames"] if q["name"].lower() == b))
            k["rot"] = [(f, tuple(map(float, q))) for f, q in enumerate(OC.steady(r))]
            if b.endswith("clavicle"):
                k["pos"] = p
        (out / f5.name).write_bytes(OC.build(mx, [(names[n], k) for n, k in ob.items()], a["raw"][6:14]))
        shutil.copy2(str(f5)[:-4] + ".4ds", out / (f5.name[:-4] + ".4ds"))


if not (CLIPS / (GAME + "Up.5DS")).exists() or (CLIPS / (GAME + "Up.5DS")).stat().st_mtime < Path(__file__).stat().st_mtime:
    held_clips(CLIPS)
config.UNPACKED_MODELS_DIR = CLIPS                                       # hand_fit reads the clips there


@functools.lru_cache(None)
def spec():
    solids = HF.from_mesh(HERE / "work" / ("br_%s.glb" % M.VAR), ("trigger", "inner", "mag", "round", "handle", "slide", "wood_handle", "harm"), LO, HI)
    p = np.array(O.smooth(M.GUARD, 1))
    g = np.gradient(p, axis=0)
    n = np.stack([-g[:, 1], g[:, 0]], -1) / np.linalg.norm(g, axis=1)[:, None]
    band = np.vstack([p + n * 1.7, (p - n * 1.7)[::-1]])
    return HF.Spec(GAME, solids, np.array(SH.simp(O.soft(M.TRIG, .5, 2, 2), .2)), M.PIN, PULL, half=3.4, flip=F, guard=(band, 6.6), touch_y=M.Y(-75), thumb_x=-(M.WG + 6.5), wrap=M.WG, heel=M.Y(-147), lo=LO, hi=HI, thumb_down=(.10, .55),
                   starts=((0, 0, 0), (0, -16, -4), (6, -20, 2), (12, -24, 4), (14, -18, 2), (0, -4, -14)))


# ---- left hand
A0, A1 = M.handle_axis(0), M.handle_axis(M.HANDLE[-1][0])
_u = (A1 - A0) / np.linalg.norm(A1 - A0)
_p = lambda L: np.array([M.G(q) for q in L], float)


def handle(q):
    """The carrying handle, turned about its axis."""
    s = (q - A0) @ _u
    r = np.linalg.norm(q - A0 - s[:, None] * _u, axis=1)
    d = np.stack([r - np.interp(s, *zip(*M.HANDLE)), s - M.HANDLE[-1][0], -8 - s], -1)
    return np.minimum(d.max(1), 0) + np.linalg.norm(np.maximum(d, 0), axis=1)


def under(q):
    """The receiver's front, which the left hand carries: rails, lower part, sling loop."""
    return np.minimum.reduce([HF.plate(_p([(-90, -37), (361, -37), (361, -14), (-90, -14)]), q, -M.WR, M.WR, 1.0), HF.plate(_p([(56, -51.6), (424, -51.6), (438, -45), (459, -37), (459, -17), (56, -17)]), q, -M.WL, M.WL, 1.0),
                              HF.plate(_p([(62, -59), (384, -58.6), (384, -45), (62, -45)]), q, -13.4, 13.4, .6), HF.plate(_p([(396, -45), (398, -55), (408, -62.6), (422, -61), (431, -47)]), q, -12.6, 12.6, .6)])


def under_zb(q):
    """The ZB 26's there: rail, front body, lower strip. Its bore lies where the Bren's does."""
    p = lambda L: np.array(L, float)
    return np.minimum.reduce([HF.plate(p([(-86, 12.8), (245, 12.8), (245, 29), (-86, 29)]), q, -20.6, 20.6, 1.0), HF.plate(p([(242, 11.5), (312, 11.5), (316, 18), (316, 32), (242, 32)]), q, -17.4, 17.4, 2.0),
                              HF.plate(p([(-86, 6.8), (300, 6.8), (310, 13), (-86, 13)]), q, -13.6, 13.6, .8)])


def both(q):
    return under(q) if M.M3 else np.minimum(under(q), under_zb(q))


def body(q):
    """The gun above: barrel, folded handle, magazine housing, latch."""
    return np.minimum.reduce([handle(q), HF.plate(_p([(-90, -15), (268, -15), (240, 19), (194, 30), (-90, 18)]), q, -M.WR, M.WR, 1.0), np.hypot(q[:, 0], q[:, 1] - M.AX) - 13.8, HF.plate(_p([(204, -66), (223, -66), (223, 18), (204, 18)]), q, -25.4, -20, 1.0)])


def rest_of(q):
    """All of it, for the hand on the magazine."""
    return np.minimum(under(q), body(q))


def mag(q):
    return HF.plate(_p(M.MF + M.MR[::-1]), q, -13.2, 13.2, 1.6)


HOLDS = json.loads((HERE / "holds.json").read_text()) if (HERE / "holds.json").exists() else {"under": {}, "mag": {}}


def held():
    rest = wk.rel_pose(GAME + "Idle1", 0, models_dir=CLIPS)[0]["magazine"] @ F
    G = {k: {a: tuple(b) if isinstance(b, list) else b for a, b in v.items()} for k, v in HOLDS.items()}
    return LH.Held(GAME, str(CLIPS), F, rest, grips={"under": LH.Grip(both, body, **G["under"]), "mag": LH.Grip(mag, rest_of, moves=True, **G["mag"])}, holds={"Idle1": {"under": [0]}, "Reload": {"mag": [16]}}, pin=True)


def weights(ev, f):
    if ev != "Reload":
        return {"under": ease(f, ON[ev]) if ev in ON else 0.0}
    return {"mag": ease(f, [(5, 0), (12, 1), (56, 1), (62, 0)]), **({"under": ease(f, ON[ev])} if LYING else {})}


COCK = {"Reload": [(56, 0), (62, 1), (83, 1), (89, 0)]}                  # the right hand off the grip
ROUND = [(55, 0), (56, 54), (57, 62), (58, 56), (59, 40), (61, 12), (63, 0), (84, 0), (85, 20), (86, 44), (87, 56), (88, 52), (89, 0)]      # and how far to the right it goes round the grip, frame by frame
OUTSIDE = {4: (-25, 0, 0), 5: (-55, 15, 10), 6: (-20, 5, 0), 8: (-4, 0, 0), 9: (-3, 0, 0)}      # and the left one round the carrying handle on its way to the magazine, mm
KNOB = np.array([-1.0, 8.0, -58.0]) * 1e-3                              # our cocking handle against the game's


def make(out):
    m = LH.Moves(held(), HERE / ("left_%s.json" % M.VAR), weights)
    m.clear(("Reload", "Up", "Down"), grid=((-132, 24), (-108, 60), (-72, 60)) if LYING else ((-60, 60),) * 3, cache=HERE / "work" / ("detours_%s%s.json" % (M.VAR, "_lying" * LYING)), after=(HERE / ("left_%s.json" % M.VAR), __file__))
    if LYING:
        for f, o in OUTSIDE.items():
            m.C["Reload"][f] = m.C["Reload"][f] + o
    A = np.array(wk.pose_clip(GAME + "AimShot", 0, models_dir=CLIPS)[0]["fpv_weapon"])
    n = {e: wk.rel_pose(GAME + e, 0, models_dir=CLIPS)[2] for e in ("Aim", "Daim")}
    at0 = (np.array([M.OFF(0) * 1e-3, M.line(0) * 1e-3, 0, 1]) @ A)[:3]  # where our line of sight passes the eye

    def free(ev, f):
        if ev not in COCK:
            return 0.0, KNOB
        t = max(ease(f, COCK[ev]), 1e-3)
        return t, KNOB + np.array([np.interp(f, *zip(*ROUND)), 0, 0]) * 1e-3 / t

    def shift(ev, f):
        t = min(max({"Aim": f / n["Aim"], "AimShot": 1.0, "Daim": 1 - f / n["Daim"]}.get(ev, 0.0), 0.0), 1.0)
        return np.array([-at0[0], -at0[1], AHEAD * 1e-3]) * t * t * (3 - 2 * t)

    pull = [(0, 1), (3, 1), (7, 0)]
    fj = HERE / "fingers.json"
    tmp = HERE / "work" / ("made_" + M.VAR + "_lying" * LYING)
    shutil.rmtree(tmp, ignore_errors=True)
    tmp.mkdir(parents=True)
    done = OC.make(tmp, GAME, {"cock": (0, M.PIN[1] * 1e-3, M.PIN[0] * 1e-3)}, pull=(PULL, 1.0, 1), squeeze={e: pull for e in ("Shot", "AimShot")}, left=m.left, left_bend=m.bend, fingers=fj if fj.exists() else None, flip=F,
                   grip=(0, -.045, -.012), firm=True, still=1.0, free=free, shift=shift, src=CLIPS)
    for f in tmp.iterdir():
        shutil.copy2(f, Path(out) / (BASE + f.name[len(GAME):]))
    if not M.M3:
        left_grip.closed(out, BASE, HERE / "grip.json")
    return done


if __name__ == "__main__":
    if "left" in sys.argv:
        LH.fit(held, HERE / ("left_%s.json" % M.VAR))
    if "fit" in sys.argv:
        HF.fit(spec, HERE / "fingers.json")
