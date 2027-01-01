"""lee_clips.py : hands and clips of the Lee-Enfields and the De Lisle (lee_enfield.py). In the game they share #FPVDeisle... (idle, shot, reload, drawing); only aiming differs: #FPVDeisleAim / AimShot / Daim are the De Lisle's (item 7),
#FPVLeeAim / AimShot / Daim the rifles' (6, 405, 458), #FPVLeeOAim / ODaim the scoped one's (17, 459). So one hold has to suit all: it is fitted to the No.4 and the De Lisle at once.
    lee_clips.py left | fit | way      left hand (left.json), right hand (fingers.json), the right hand's way round the stock (way.json)
make(OUT) writes our copies under the game's names. Changed against the game's:
- both hands lie on our stocks (the game's finger went through the trigger guard, the thumb through the wrist); while it works the bolt the hand has the knob, which it missed by 2 to 4 cm;
- aimed, the rifles are held AHEAD mm further from the eye (12-27: their real rear sights hid twice as much as the game's), the De Lisle also 12.6 mm lower: its sights stand at their real height on the silencer."""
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
import hand_fit as HF
import hands as HD
import left_grip
import left_hand as LH
import numpy as np
import own_clips as OC
import weapon_kit as wk

os.environ.setdefault("LE_VARIANT", "no4")
import lee_enfield as E

BASE = "#FPVDeisle"
STOCK = config.UNPACKED_MODELS_DIR
SRC = HERE / "work" / "clips_all"                                        # the game's clips under one name: the rifles' aiming clips as #FPVDeisleL...
F = np.array([[0, 0, -1, 0], [-1, 0, 0, 0], [0, 1, 0, 0], [E.Y_CTR, 0, 0, 1.0]])               # from the clips' gun axes to the script's (metres)
AHEAD, DL_SIGHT = 55.0, 77.0
GLB = [HERE / "work" / (v + ".glb") for v in ("no4", "delisle")]
SKIP = ("trigger", "core", "shell_brass", "mag_brass", "mag_body", "bolt_handle", "screws", "swivel_b")
Z1 = E.Z1
TRIG = [Z1(*q) for q in ((405, 690), (402, 716), (350, 766), (312, 806), (296, 846), (310, 890), (300, 893), (280, 852), (284, 806), (312, 758), (352, 712), (352, 690))]
GUARD = [Z1(*q) for q in ((214, 700), (211, 785), (232, 859), (282, 917), (380, 943), (472, 927), (533, 876), (564, 796), (569, 700))]
AWAY = {"shot": [(5, 0), (9, 1), (29, 1), (34, 0)], "reload": [(33, 0), (38, 1), (60, 1), (66, 0)]}
KNOB_ = {"shot": [(9, 0), (13, 1), (21, 1), (24, 0)], "reload": [(38, 0), (41, 1), (50, 1), (54, 0)]}         # the hand has the knob
for _e in ("aimshot", "laimshot"):
    AWAY[_e], KNOB_[_e] = AWAY["shot"], KNOB_["shot"]
ROUND = json.loads((HERE / "way.json").read_text()) if (HERE / "way.json").exists() else {}
LO, HI = (-32.0, -62.0, -230.0), (32.0, 60.0, 40.0)
FLO, FHI = (-38.0, -14.0, 118.0), (38.0, 80.0, 330.0)


def gather():
    """The game's clips in one folder, all with the same beginning."""
    if SRC.exists() and any(SRC.iterdir()):
        return
    SRC.mkdir(parents=True, exist_ok=True)
    for f in Path(STOCK).iterdir():
        n = f.name.lower()
        if n.startswith("#fpvdeisle"):
            shutil.copyfile(f, SRC / (BASE + f.name[10:]))
        elif n.startswith("#fpvlee"):
            shutil.copyfile(f, SRC / (BASE + "L" + f.name[7:]))


gather()


def ease(f, k):
    t = float(np.interp(f, *zip(*k)))
    return t * t * (3 - 2 * t)


@functools.lru_cache(None)
def solid():
    a = [HF.from_mesh(g, SKIP, LO, HI) for g in GLB]
    return lambda q: np.minimum(a[0](q), a[1](q))


@functools.lru_cache(None)
def spec():
    p = np.array(GUARD)
    from cast import smooth
    p = np.array([tuple(u) for u in smooth([tuple(q) for q in p], 3)])
    g = np.gradient(p, axis=0)
    n = np.stack([-g[:, 1], g[:, 0]], -1) / np.linalg.norm(g, axis=1)[:, None]
    band = np.vstack([p + n * 1.8, (p - n * 1.8)[::-1]])
    config.UNPACKED_MODELS_DIR = SRC                                     # hand_fit reads the clips there
    return HF.Spec(BASE, solid(), np.array(TRIG), (-8.0, -8.0), 12.0, shot=0, touch_y=Z1(300, 815)[1], thumb_x=-20.0, wrap=14.0, thumb_down=(.0, .60), half=3.4, flip=F, guard=(band, 7.2), lo=LO, hi=HI,
                   starts=((0, 4, 0), (4, 8, -2), (6, 12, -4), (4, 14, 2), (8, 8, 4), (2, 10, -8)))


@functools.lru_cache(None)
def fore_():
    a = [HF.from_mesh(g, SKIP + ("plates",), FLO, FHI) for g in GLB]
    return lambda q: np.minimum(a[0](q), a[1](q))


def fore(q):
    return fore_()(q)


HOLDS = json.loads((HERE / "holds.json").read_text()) if (HERE / "holds.json").exists() else {"fore": {}}


def held():
    rest = wk.rel_pose(BASE + "Idle1", 0, models_dir=SRC)[0]["magazine"] @ F
    G = {k: {a: tuple(b) if isinstance(b, list) else b for a, b in v.items()} for k, v in HOLDS.items()}
    return LH.Held(BASE, str(SRC), F, rest, grips={"fore": LH.Grip(fore, fore, **G["fore"])}, holds={"Idle1": {"fore": [0]}}, pin=True)


def weights(ev, f):
    if ev == "Disarm":
        return {"fore": ease(f, [(1, 1), (10, 0)])}
    if ev == "Arm":
        return {"fore": ease(f, [(34, 0), (52, 1)])}
    if ev == "Reload":
        return {"fore": ease(f, [(0, 1), (5, 0), (30, 0), (36, 1)])}
    return {"fore": 1.0}


# ---- the hand on the knob
KN = np.array([36.0, 25.6, -40.4])                                       # the game's knob, closed; ours lies within 2 mm of it


@functools.lru_cache(None)
def to_knob(ev):
    """For each frame: how the hand must move (mm, script's axes) for its nearest skin to lie on the knob."""
    v, _, _, par, inv, vj, names, _ = HD.load(HF.HANDS)
    low = [n.lower() for n in names]
    w = np.array(["" if j == 0 else low[j - 1] for j in vj[:, 0]])
    R = np.nonzero(np.char.find(w, " r finger") >= 0)[0]
    j, wt, P = vj[R, 0], vj[R, 1] / 256.0, np.c_[v[R, :3], np.ones(len(R))]
    r0 = wk.rel_pose(BASE + "Idle1", 0, models_dir=SRC)[0]["gunlock"] @ F
    n = wk.rel_pose(BASE + ev, 0, models_dir=SRC)[2]
    o = []
    for k in range(n + 1):
        N = wk.pose_clip(BASE + ev, k, models_dir=SRC)[0]
        I = np.linalg.inv(N["fpv_weapon"]) @ F
        q = {a.lower(): N[a] @ I for a in N}
        A = np.array([np.eye(4)] + [inv[i] @ q[a] for i, a in enumerate(low)])
        s = np.einsum("ni,nij->nj", P, A[j] * (1 - wt)[:, None, None] + A[np.r_[0, par][j]] * wt[:, None, None])[:, :3] * 1e3
        kn = (np.r_[KN * 1e-3, 1] @ np.linalg.inv(r0) @ q["gunlock"])[:3] * 1e3
        d = kn - s
        l = np.linalg.norm(d, axis=1)
        i = np.argsort(l)[:25]
        m = d[i].mean(0)
        o.append(m * max(0.0, 1 - 10.0 / max(np.linalg.norm(m), 1e-6)))
    o = np.array(o)
    return np.array([o[max(0, k - 1):k + 2].mean(0) for k in range(len(o))])


def free(ev, f):
    k = ev.lower()
    if k not in AWAY:
        return 0.0, np.zeros(3)
    t = max(ease(f, AWAY[k]), 1e-3)
    o = to_knob(ev)[f] * ease(f, KNOB_[k])
    if k in ROUND:
        o = o + np.array(ROUND[k][f]) / t
    return t, (o * 1e-3) @ np.linalg.inv(F)[:3, :3]                      # own_clips wants the clips' gun axes


def make(out):
    m = LH.Moves(held(), HERE / "left.json", weights) if (HERE / "left.json").exists() else None
    if m:
        m.clear(("Arm", "Disarm", "Reload"), cache=HERE / "work" / "detours.json", after=(HERE / "left.json", __file__))
    n = {e: wk.rel_pose(BASE + e, 0, models_dir=SRC)[2] for e in ("Aim", "Daim", "LAim", "LDaim")}

    def shift(ev, f):
        e = ev[1:] if ev[0] == "L" else ev
        t = min(max({"Aim": f / n["Aim"], "AimShot": 1.0, "AShot": 1.0, "Daim": 1 - f / n["Daim"]}.get(e, 0.0), 0.0), 1.0)
        return np.array([0, 0 if ev[0] == "L" else -(DL_SIGHT - 64.4) * 1e-3, AHEAD * 1e-3]) * t * t * (3 - 2 * t)

    pull = [(0, .7), (1, 1), (3, 1), (6, .3), (9, 0)]
    fj = HERE / "fingers.json"
    tmp = HERE / "work" / "clips_out"
    shutil.rmtree(tmp, ignore_errors=True)
    tmp.mkdir(parents=True)
    done = OC.make(tmp, BASE, {}, pull=(None, 1.0, 1), squeeze={e: pull for e in ("Shot", "AimShot", "LAimShot")}, fingers=fj if fj.exists() else None, flip=F, grip=(0, -.020, -.080), firm=True, still=2.5,
                   free=free, shift=shift, src=SRC, **(dict(left=m.left, left_bend=m.bend) if m else {}))
    raw = Path(out).name == "noway"                                      # for right_way.py: all under the one name
    for f in tmp.iterdir():
        e = f.name[len(BASE):]
        shutil.copyfile(f, Path(out) / (f.name if raw or e[0] != "L" else "#FPVLee" + e[1:]))
    for b in (BASE, "#FPVLee"):
        left_grip.closed(out, b, HERE / "grip.json")
    return done


if __name__ == "__main__":
    if "left" in sys.argv:
        LH.fit(held, HERE / "left.json")
    if "fit" in sys.argv:
        HF.fit(spec, HERE / "fingers.json")
    if "way" in sys.argv:
        import right_way
        right_way.find("lee_clips", ("Shot", "AimShot", "LAimShot", "Reload"), HERE / "way.json", HERE / "work" / "noway")
    if "make" in sys.argv:
        print(*make(config.BUILD_PACK_DIR / "Models"))
