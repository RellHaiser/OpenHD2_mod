"""zb26_clips.py : hands and clips of zb26.py (item 19), under the game's name #FPVZ26, which has only Aim, AimShot, Daim and Reload there; Idle1, Shot, Arm and Disarm are for the scripts only
    zb26_clips.py left | fit | way | make      left hand (left.json), right hand (fingers.json), clips into source/
The game's ZB 26 borrows the Bren's clips for standing, firing and drawing (our Bren's hands lie elsewhere) and has its own for aiming and reloading: SOURCE puts both together. It is held with one hand there;
ours has the left one under the front of the receiver, as our Bren (arm_pose). Its cocking handle does not fold out (the game shows the Bren's): it goes straight back, 125 mm further back than the game's; the right hand is led there.
The trigger moves; aimed, gun and arms are levelled together on the line of our sights.
This is the gun in a hold of its own, in source/. The finished clips, which go with the Bren's as in the game, are made from it by on_bren.py."""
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
import zb26 as M
import hand_fit as HF
import hands as HD
import hd2_4ds as h4
import hd2_5ds as h5
import left_hand as LH
import numpy as np
import outline as O
import own_clips as OC
import shapes as SH
import weapon_kit as wk

GAME = BASE = "#FPVZ26"
ORIG = config.UNPACKED_MODELS_DIR
SOURCE = HERE / "work" / "source"                                        # the game's clips, all under our name
FROM = {"Idle1": "#FPVBrenIdle1up", "Shot": "#FPVBrenShot", "Arm": "#FPVBrenArm", "Disarm": "#FPVBrenDisarm", **{e: "#FPVZ26" + e for e in ("Aim", "AimShot", "Daim", "Reload")}}
CLIPS = HERE / "work" / "clips_held"
PULL, AHEAD = 10.0, float(os.environ.get("ZB_AHEAD", 45))                 # degrees the trigger turns; mm the gun lies further from the eye when aimed
F = np.eye(4)
LO, HI = (-34.0, -106.0, -70.0), (34.0, 60.0, 130.0)
ON = {**{e: [(0, 1), (99, 1)] for e in ("Idle1", "Shot", "Aim", "AimShot", "Daim", "Arm", "Disarm")}, "Reload": [(0, 1), (5, 0), (37, 0), (45, 1)]}                # when the left hand is under the gun
if not (SOURCE / (GAME + "Aim.5DS")).exists():
    SOURCE.mkdir(parents=True, exist_ok=True)
    for e, n in FROM.items():
        for x in (".4ds", ".5DS"):
            shutil.copy2(wk._find_ci(ORIG, n + x), SOURCE / (GAME + e + x))


def ease(f, k):
    t = float(np.interp(f, *zip(*k)))
    return t * t * (3 - 2 * t)


DONOR = "#FPVThomIdle1"                                                  # our Thompson's left hand: palm up under a fore-end, four fingers up its right side, the thumb on the left
DROP, PALM = (0.0, -72.0), 300.0                                                             # where along the gun the middle of its knuckles lies


def arm_pose():
    """The left arm in the gun's axes: the Thompson's whole arm, moved until its hand lies under the receiver's front."""
    N = {k.lower(): v for k, v in wk.pose_clip(DONOR, 0, models_dir=config.BUILD_PACK_DIR / "Models")[0].items()}
    I = np.linalg.inv(N["fpv_weapon"])
    N = {k: v @ I for k, v in N.items()}
    c = np.mean([N["bip01 l finger" + j][3, :3] for j in "1234"], 0)
    T = np.eye(4)
    T[3, :3] = np.array([c[0] + DROP[0] * 1e-3, (M.AX + DROP[1]) * 1e-3, PALM * 1e-3]) - c
    return {k: v @ T for k, v in N.items() if k.startswith("bip01 l ")}


def held_clips(out):
    """The game's clips with the left arm of arm_pose() while it is at the carrying handle."""
    out.mkdir(parents=True, exist_ok=True)
    P = {**arm_pose(), "fpv_weapon": np.eye(4)}
    arm = [k for k in P if k.startswith("bip01 l ")]
    for f5 in sorted(SOURCE.glob(GAME + "*.5DS")):
        ev = f5.name[len(GAME):-4]
        m, a = h4.load(str(f5)[:-4] + ".4ds"), h5.load(str(f5))
        mx, up = a["frames"], {q["name"].lower(): (m["frames"][q["parent"] - 1]["name"].lower() if q["parent"] else None) for q in m["frames"]}
        W = [{k.lower(): v for k, v in wk.pose_clip(GAME + ev, f, models_dir=SOURCE)[0].items()} for f in range(mx + 1)]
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


if not (CLIPS / (GAME + "Aim.5DS")).exists() or (CLIPS / (GAME + "Aim.5DS")).stat().st_mtime < Path(__file__).stat().st_mtime:
    held_clips(CLIPS)
config.UNPACKED_MODELS_DIR = CLIPS                                       # hand_fit reads the clips there
GLB = HERE / "work" / "zb.glb"
SKIP = ("trigger", "inner", "mag", "round", "handle", "slide", "pin")


@functools.lru_cache(None)
def spec():
    solids = HF.from_mesh(GLB, SKIP + ("wood_handle", "harm"), LO, HI)
    p = np.array(O.smooth(M.GUARD, 1))
    g = np.gradient(p, axis=0)
    n = np.stack([-g[:, 1], g[:, 0]], -1) / np.linalg.norm(g, axis=1)[:, None]
    band = np.vstack([p + n * 1.4, (p - n * 1.4)[::-1]])
    return HF.Spec(GAME, solids, np.array(SH.simp(O.soft(M.TRIG, .5, 2, 2), .2)), M.PIN, PULL, shot=0, half=3.4, flip=F, guard=(band, 6.4), touch_y=M.A((698, 438))[1], thumb_x=-(M.WG + 6.5), wrap=M.WG, heel=M.Y(541), lo=LO, hi=HI, thumb_down=(.10, .55),
                   starts=((0, 0, 0), (0, -10, 6), (6, -14, 10), (4, 8, 4), (10, -4, 12), (0, -4, -10)))


# ---- left hand: on the front of the receiver, on the magazine
FLO, FHI = (-38.0, -16.0, 190.0), (38.0, 80.0, 420.0)
MLO, MHI = (-38.0, -16.0, 20.0), (38.0, 120.0, 260.0)


@functools.lru_cache(None)
def _mesh(lo, hi):
    return HF.from_mesh(GLB, SKIP, lo, hi)


def under(q):
    return _mesh(FLO, FHI)(q)


def body(q):
    """The gun, for the hand on the magazine."""
    return _mesh(MLO, MHI)(q)


def mag(q):
    return HF.plate(np.array(M.MAGP, float), q, -11.8, 11.8, 1.6)


HOLDS = json.loads((HERE / "holds.json").read_text()) if (HERE / "holds.json").exists() else {"under": {}, "mag": {}}


def held():
    rest = wk.rel_pose(GAME + "Idle1", 0, models_dir=CLIPS)[0]["magazine"] @ F
    G = {k: {a: tuple(b) if isinstance(b, list) else b for a, b in v.items()} for k, v in HOLDS.items()}
    return LH.Held(GAME, str(CLIPS), F, rest, grips={"under": LH.Grip(under, under, **G["under"]), "mag": LH.Grip(mag, body, moves=True, **G["mag"])}, holds={"Idle1": {"under": [0]}, "Reload": {"mag": [10]}}, pin=True)


def weights(ev, f):
    return {"under": ease(f, ON[ev]) if ev in ON else 0.0, **({"mag": ease(f, [(3, 0), (7, 1), (33, 1), (37, 0)])} if ev == "Reload" else {})}


# ---- cocking: the knob goes straight back
KNOB, TRAVEL = np.array([35.0, *M.A((722, 365))[::-1]]), 96.0             # x, y, z
COCK = {"Reload": [(33, 0), (39, 1), (50, 1), (55, 0)]}                   # the right hand off the grip
AWAY = {"reload": COCK["Reload"]}                                         # for right_way.py
HAS = [(40, 0), (45, 1), (50, 1), (53, 0)]                                # it has the knob
BACK = [(46, 0), (47, .3), (48, .75), (49, 1), (50, .4), (51, 0)]
back = lambda ev, f: float(np.interp(f, *zip(*BACK))) * TRAVEL if ev == "Reload" else 0.0
GRAB = np.array([2.0, -12.0, -12.0])                                    # the fist closes behind the knob, not above it
ROUND = json.loads((HERE / "way.json").read_text()) if (HERE / "way.json").exists() else {}


@functools.lru_cache(None)
def to_knob(ev):
    """For each frame: how the game's right hand must move (mm) for its nearest skin to lie on our knob."""
    v, _, _, par, inv, vj, names, _ = HD.load(HF.HANDS)
    low = [n.lower() for n in names]
    w = np.array(["" if j == 0 else low[j - 1] for j in vj[:, 0]])
    R = np.nonzero(np.char.find(w, " r finger") >= 0)[0]
    j, wt, P = vj[R, 0], vj[R, 1] / 256.0, np.c_[v[R, :3], np.ones(len(R))]
    o = []
    for f in range(wk.rel_pose(BASE + ev, 0, models_dir=CLIPS)[2] + 1):
        N = wk.pose_clip(BASE + ev, f, models_dir=CLIPS)[0]
        I = np.linalg.inv(N["fpv_weapon"])
        q = {a.lower(): N[a] @ I for a in N}
        A = np.array([np.eye(4)] + [inv[i] @ q[a] for i, a in enumerate(low)])
        s = np.einsum("ni,nij->nj", P, A[j] * (1 - wt)[:, None, None] + A[np.r_[0, par][j]] * wt[:, None, None])[:, :3] * 1e3
        at_ = (q["gunlock"] @ np.eye(4))[3, :3] * 1e3                     # the game's handle, which the hand goes for
        d = KNOB + GRAB - [0, 0, back(ev, f)] - s
        n = d[np.argsort(np.linalg.norm(s - at_ - [30, 0, 0], axis=1))[:25]].mean(0)
        o.append(n * max(0.0, 1 - 10.0 / max(np.linalg.norm(n), 1e-6)))
    return np.array(o)


def free(ev, f):
    """(how far the right hand is off the grip, where it goes instead of where the game's goes, metres)."""
    if ev not in COCK:
        return 0.0, np.zeros(3)
    t = max(ease(f, COCK[ev]), 1e-3)
    i = min(max(f, 45), 50)                                               # before and after it has the knob the hand keeps that lead
    return t, (to_knob(ev)[f if i == f else i] * ease(f, HAS) + (np.array(ROUND[ev.lower()][f]) / t if ev.lower() in ROUND else 0)) * 1e-3


def tracks():
    t = {}
    for ev in FROM:
        r, _, n = wk.rel_pose(GAME + ev, 0, models_dir=CLIPS)
        for part in ("gunlock", "gunlock01"):
            p = R0[part][3, :3]
            t[ev, part, "pos"] = [(f, p - [0, 0, back(ev, f) * 1e-3]) for f in range(n + 1)]
            t[ev, part, "rot"] = [(0, np.array(wk.quat(np.eye(3)), float))]
    return t


R0 = wk.rel_pose(GAME + "Idle1", 0, models_dir=CLIPS)[0]
REST = {k: np.array([[1.0, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [*R0[k][3, :3], 1]]) for k in ("gunlock", "gunlock01")}

# ---- aiming: gun and arms turned together until our line of sight is the eye's
norm = lambda a: a[:3, :3] / np.linalg.norm(a[:3, :3], axis=1)[:, None]
EYE_Z = -151.9                                                            # the eye when the game's gun is aimed, on the gun (mm)
_a = np.array(wk.pose_clip(GAME + "Aim", wk.rel_pose(GAME + "Aim", 0, models_dir=CLIPS)[2], models_dir=CLIPS)[0]["fpv_weapon"])
_s = np.array([0, M.line(100.0) - M.line(0.0), 100.0]); _s = _s / np.linalg.norm(_s)
_d = _s @ norm(_a)
LEVEL = np.cross(_d, [0, 0, 1.0])
LEVEL = LEVEL / max(np.linalg.norm(LEVEL), 1e-9) * np.arcsin(min(np.linalg.norm(LEVEL), 1.0))
if (_d @ OC.turn(LEVEL))[2] < (_d @ OC.turn(-LEVEL))[2]:
    LEVEL = -LEVEL
AIMED = -np.array([M.OFF(0), M.line(EYE_Z - AHEAD), EYE_Z - AHEAD]) * 1e-3 @ norm(_a) @ OC.turn(LEVEL) - _a[3, :3]
_n = {e: wk.rel_pose(GAME + e, 0, models_dir=CLIPS)[2] for e in ("Aim", "Daim")}


def aimed(ev, f):
    """0 to 1: how far the gun is at the eye."""
    t = min(max({"Aim": f / _n["Aim"], "AimShot": 1.0, "Daim": 1 - f / _n["Daim"]}.get(ev, 0.0), 0.0), 1.0)
    return t * t * (3 - 2 * t)


def tilt(ev, f):
    t = aimed(ev, f)
    return None if not t else (LEVEL * t, wk.pose_clip(GAME + ev, f, models_dir=CLIPS)[0]["fpv_weapon"][3, :3] + AIMED * t)


def make(out):
    m = LH.Moves(held(), HERE / "left.json", weights)
    m.clear(("Reload",), grid=((-132, 24), (-108, 60), (-72, 60)), cache=HERE / "work" / "detours.json", after=(HERE / "left.json", __file__))
    pull = [(0, 1), (3, 1), (7, 0)]
    fj = HERE / "fingers.json"
    tmp = HERE / "work" / "made"
    shutil.rmtree(tmp, ignore_errors=True)
    tmp.mkdir(parents=True)
    done = OC.make(tmp, GAME, {"cock": (0, M.PIN[1] * 1e-3, M.PIN[0] * 1e-3)}, pull=(PULL, 1.0, 1), squeeze={e: pull for e in ("Shot", "AimShot")}, left=m.left, left_bend=m.bend, fingers=fj if fj.exists() else None, flip=F,
                   grip=(0, -.040, -.008), firm=True, still=1.0, free=free, tracks=tracks(), shift=lambda ev, f: AIMED * aimed(ev, f), tilt=tilt, src=CLIPS)
    for f in tmp.iterdir():
        shutil.copy2(f, Path(out) / f.name)
    return done


if __name__ == "__main__":
    if "left" in sys.argv:
        LH.fit(held, HERE / "left.json")
    if "fit" in sys.argv:
        HF.fit(spec, HERE / "fingers.json")
    if "way" in sys.argv:
        import right_way
        right_way.find("zb26_clips", ("Reload",), HERE / "way.json", HERE / "work" / "noway")
    if "make" in sys.argv:
        print(*make(HERE / "source"))
