"""mosin_clips.py : hands and clips of mosin.py (item 8), under the game's names #FPVMosin...
    mosin_clips.py left | fit | way | make      left hand (left.json), right hand (fingers.json), the right hand's way round the stock (way.json), clips into the pack
Changed against the game's:
- both hands lie on our stock; the trigger turns about its pin and the finger goes with it;
- the bolt goes back 99 mm instead of 84 (a round is 77 mm long), the handle turns up 76 degrees instead of 45, and the hand is drawn to our knob while it works it;
- the cocking piece slides with the bolt without turning: it is the part `bullets`, whose bullets now move with their cases (`shells`);
- the clip stands in the guide before the bridge, its rounds go down into the magazine, the empty clip leaves with the hand; else it is hidden in the butt;
- the empty case comes out on the bolt's face, its bullet is gone;
- aimed, the rifle stands at the height of our sights, level, M.AHEAD mm further forward."""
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
import outline as O
import own_clips as OC
import shapes as SH
import mosin as M
import weapon_kit as wk

BASE = NAME = "#FPVMosin"
ORIG = config.UNPACKED_MODELS_DIR
F = np.eye(4)                                                                                     # the clips' gun axes are the script's (metres)
FI = np.linalg.inv(F)
GLB = HERE / "work" / "mos.glb"
PULL = 9.0
PIN = M.A((1392, 564))
FILE = lambda n: HERE / (n + ".json")
load = lambda n, d: json.loads(FILE(n).read_text()) if FILE(n).exists() else d
AWAY = {"shot": [(8, 0), (12, 1), (29, 1), (34, 0)], "reload": [(0, 0), (3, 1), (61, 1), (66, 0)]}                                                   # the right hand is off the grip
KNOB_ = {"shot": [(12, 0), (15, 1), (23, 1), (26, 0)], "reload": [(2, 0), (4, 1), (10, 1), (13, 0), (50, 0), (53, 1), (57, 1), (60, 0)]}             # it has the knob
CLIP_ = [(12, 0), (17, 1), (46, 1), (50, 0)]                                                                                                          # it brings the clip
BACK = {"shot": [(16, 0), (17, .25), (18, .65), (19, 1), (21, 1), (22, .5), (23, 0)], "reload": [(7, 0), (8, .15), (9, .45), (10, .92), (11, 1), (53, 1), (54, .93), (55, .45), (56, 0)]}
TURN = {"shot": [(14, 0), (15, .35), (16, .8), (17, 1), (22, 1), (23, .75), (24, .25), (25, 0)], "reload": [(4, 0), (5, .3), (6, .75), (7, 1), (55, 1), (56, .85), (57, .3), (58, 0)]}
SHOTS, LOADS = ("shot", "aimshot"), ("reload",)
for _d in (AWAY, KNOB_, BACK, TURN):
    _d["aimshot"] = _d["shot"]
ROUND = load("way", {})


def ease(f, k):
    t = float(np.interp(f, *zip(*k)))
    return t * t * (3 - 2 * t)


back = lambda k, f: float(np.interp(f, *zip(*BACK[k]))) * M.TRAVEL if k in BACK else 0.0          # mm
turned = lambda k, f: float(np.interp(f, *zip(*TURN[k]))) * M.OPEN if k in TURN else 0.0                   # degrees
G = lambda p: (np.r_[np.array(p, float) * 1e-3, 1.0] @ FI)[:3]                                    # a place on our gun (mm) in the clips' gun axes

# ---- right hand
SKIP = ("inner", "case", "bullet", "case_stack", "bullet_stack", "clip", "disc", "screw", "slot")
LO, HI = (-32.0, -60.0, -84.0), (32.0, 104.0, 176.0)


@functools.lru_cache(None)
def spec():
    solids = HF.from_mesh(GLB, SKIP + ("trigger", "handle"), LO, HI)
    p = np.array(O.smooth(M.GUARD, 1))
    g = np.gradient(p, axis=0)
    n = np.stack([-g[:, 1], g[:, 0]], -1) / np.linalg.norm(g, axis=1)[:, None]
    band = np.vstack([p + n * 1.5, (p - n * 1.5)[::-1]])
    trig = np.array(SH.simp(O.soft(M.TRIG, .5, 2, 2), .2))
    return HF.Spec(BASE, solids, trig, PIN, PULL, shot=0, touch_y=M.YA(1367, 632), thumb_x=-20.5, wrap=14.0, thumb_down=(.0, .60), half=3.7, flip=F, guard=(band, 6.6), lo=LO, hi=HI,
                   starts=((12, 2, -8), (14, -4, -12), (12, 6, -14), (16, -2, -6), (10, 4, -20), (14, 8, -10)))


# ---- left hand
FLO, FHI = (-38.0, -30.0, 180.0), (38.0, 100.0, 420.0)


@functools.lru_cache(None)
def fore_():
    return HF.from_mesh(GLB, SKIP, FLO, FHI)


def fore(q):
    return fore_()(q)


HOLDS = load("holds", {"fore": {}})


def held():
    rest = wk.rel_pose(BASE + "Idle1", 0, models_dir=ORIG)[0]["magazine"] @ F
    g = {k: {a: tuple(b) if isinstance(b, list) else b for a, b in v.items()} for k, v in HOLDS.items()}
    return LH.Held(BASE, str(ORIG), F, rest, grips={"fore": LH.Grip(fore, fore, **g["fore"])}, holds={"Idle1": {"fore": [0]}}, pin=True)


def weights(ev, f):
    if ev == "Disarm":
        return {"fore": ease(f, [(1, 1), (12, 0)])}
    if ev == "Arm":
        return {"fore": ease(f, [(38, 0), (54, 1)])}
    return {"fore": 1.0}


# ---- where our moving parts are
_r = wk.rel_pose(BASE + "Idle1", 0, models_dir=ORIG)[0]
norm = lambda m: m[:3, :3] / np.linalg.norm(m[:3, :3], axis=1)[:, None]


def place(rot, p):
    m = np.eye(4)
    m[:3, :3], m[3, :3] = rot, G(p)
    return m


Z0 = float((_r["gunlock"] @ F)[3, 2] * 1e3)
SEAT = np.array([0.0, M.TOP, M.ZR + 21.0])                                                        # the uppermost round's pivot in the magazine; clip and other rounds are moved by the same point
REST = {"gunlock": place(np.eye(3), (0, M.AX, Z0)), "bullets": place(np.eye(3), (0, M.AX, Z0)), "cock": place(np.eye(3), (0, PIN[1], PIN[0])), **{k: place(np.eye(3), SEAT) for k in ("shell01", "bullet01", "shells", "ammoframe")}}
BUTT = np.array([0.0, 14.0, -150.0])                                                              # hidden inside the butt
GSEAT, GFRAME = np.array([0.0, 50.0, 159.0]), (_r["ammoframe"] @ F)[3, :3] * 1e3                  # the game's uppermost round, its clip at rest
GUIDE = 13.0                                                                                      # with the clip in its guide the rounds stand this much further forward than the game's, against the magazine
CL = SEAT + [0, 0, GUIDE] - GSEAT                                                                 # so the hand goes there
KNOB = np.array(M.KNOB)
quat = lambda r: np.array(wk.quat(r), float)


def lathe(a):
    """Turn by a degrees about the bore, as the handle is raised, in the clips' gun axes."""
    c, s = np.cos(np.radians(a)), np.sin(np.radians(a))
    t = np.array([[c, s, 0], [-s, c, 0], [0, 0, 1.0]])                                           # row vectors, script's axes
    return F[:3, :3] @ t @ FI[:3, :3]


def knob_at(k, f):
    a = np.radians(turned(k, f))
    x, y = KNOB[0], KNOB[1] - M.AX
    return np.array([x * np.cos(a) - y * np.sin(a), M.AX + x * np.sin(a) + y * np.cos(a), KNOB[2] - back(k, f)])


SIGN = 1 if (np.array([0, -1.0, 0]) @ OC.turn((.1, 0, 0)))[2] < 0 else -1                         # the trigger's tip goes back
# the empty case, from frame 20 on (mm): steeply up, clear of the hand on the bolt, then over to the right. Thrown straight to the right it was behind the hand (found by play, 2027-01-01)
THROWN = [(22, 100, 120), (28, 165, 160), (38, 215, 205), (54, 250, 245), (78, 268, 280), (115, 270, 308), (168, 254, 330), (238, 222, 345), (325, 172, 352), (425, 104, 352)]
PULLED = [(0, 0), (1, 1), (3, 1), (7, 0)]


def events():
    for f5 in sorted(Path(ORIG).glob("*.5DS")):
        if f5.name.lower().startswith(BASE.lower()):
            ev = f5.name[len(BASE):-4]
            yield ev, ev.lower(), wk.rel_pose(BASE + ev, 0, models_dir=ORIG)[2]


def tracks():
    t = {}
    for ev, k, n in events():
        fr = range(n + 1)
        for part in ("gunlock", "bullets"):
            t[ev, part, "pos"] = [(f, G((0, M.AX, Z0 - back(k, f)))) for f in fr]
        t[ev, "gunlock", "rot"] = list(enumerate(OC.steady(quat(REST["gunlock"][:3, :3] @ lathe(turned(k, f))) for f in fr)))
        t[ev, "bullets", "rot"] = [(0, quat(np.eye(3))), (n, quat(np.eye(3)))]
        a = [PULL * float(np.interp(f, *zip(*PULLED))) if k in SHOTS else 0.0 for f in fr]
        t[ev, "cock", "rot"] = [(f, quat(OC.turn((SIGN * np.radians(v), 0, 0)))) for f, v in enumerate(a)]
        rel = [wk.rel_pose(BASE + ev, f, models_dir=ORIG)[0] for f in fr] if k in SHOTS + LOADS else None
        for part in ("shell01", "bullet01", "shells", "ammoframe"):
            p, r = [], []
            for f in fr:
                q, w = SEAT if part != "ammoframe" else BUTT, np.eye(3)
                if k in SHOTS and 15 <= f <= 20 + len(THROWN) and part in ("shell01", "bullet01"):
                    if part == "bullet01" or f == 20 + len(THROWN):
                        q = BUTT
                    elif f <= 19:                                                                 # on the bolt's face
                        q = np.array([0, M.AX, M.FACE - 1.4 + 21 - back(k, f)])
                    else:
                        q = np.array(THROWN[f - 20], float)
                        w = norm(rel[min(f, 21) + 1]["shell01"]) @ lathe(-38.0 * max(0, f - 21))
                elif k in LOADS:
                    s_ = rel[f]["shell01"]
                    d = (s_ @ F)[3, :3] * 1e3 - GSEAT
                    if f < 17:
                        q = BUTT
                    elif part != "ammoframe":
                        q = SEAT if f >= 48 else SEAT + d + [0, 0, GUIDE if f <= 45 else {46: GUIDE - 4, 47: -4}[f]]
                        w = norm(s_)
                    elif f <= 53:
                        e = rel[f]["ammoframe"]
                        q = SEAT + (e @ F)[3, :3] * 1e3 - GFRAME + [0, 0, GUIDE - 3]
                        w = norm(_r["ammoframe"]).T @ norm(e)
                        if f <= 47:                                                               # still full: exactly with the rounds; while they are pushed down it stands in its guide
                            s_ = rel[min(f, 41)]["shell01"]
                            q, w = SEAT + (s_ @ F)[3, :3] * 1e3 - GSEAT + [0, 0, GUIDE], norm(s_)
                p.append((f, G(q)))
                r.append(quat(w))
            t[ev, part, "pos"], t[ev, part, "rot"] = p, list(enumerate(OC.steady(r)))
    return t


# ---- the hand on the knob
@functools.lru_cache(None)
def to_knob(ev):
    """For each frame: how the game's hand must move (mm, script's axes) for its nearest skin to lie on our knob."""
    v, _, _, par, inv, vj, names, _ = HD.load(HF.HANDS)
    low = [n.lower() for n in names]
    w = np.array(["" if j == 0 else low[j - 1] for j in vj[:, 0]])
    R = np.nonzero(np.char.find(w, " r finger") >= 0)[0]
    j, wt, P = vj[R, 0], vj[R, 1] / 256.0, np.c_[v[R, :3], np.ones(len(R))]
    o = []
    for f in range(wk.rel_pose(BASE + ev, 0, models_dir=ORIG)[2] + 1):
        if not ease(f, KNOB_[ev.lower()]):
            o.append(np.zeros(3))
            continue
        N = wk.pose_clip(BASE + ev, f, models_dir=ORIG)[0]
        I = np.linalg.inv(N["fpv_weapon"]) @ F
        q = {a.lower(): N[a] @ I for a in N}
        A = np.array([np.eye(4)] + [inv[i] @ q[a] for i, a in enumerate(low)])
        s = np.einsum("ni,nij->nj", P, A[j] * (1 - wt)[:, None, None] + A[np.r_[0, par][j]] * wt[:, None, None])[:, :3] * 1e3
        d = knob_at(ev.lower(), f) - s
        m = d[np.argsort(np.linalg.norm(d, axis=1))[:25]].mean(0)
        o.append(m * max(0.0, 1 - 10.0 / max(np.linalg.norm(m), 1e-6)))
    o = np.array(o)
    return np.array([o[max(0, i - 1):i + 2].mean(0) if np.any(o[i]) else o[i] for i in range(len(o))])


def free(ev, f):
    """(how far the right hand is off the grip, where it goes instead of where the game's goes)."""
    k = ev.lower()
    if k not in AWAY:
        return 0.0, np.zeros(3)
    t = max(ease(f, AWAY[k]), 1e-3)
    o = to_knob(ev)[f] * ease(f, KNOB_[k])
    if k in LOADS:
        o = o + (CL + np.array(HOLDS.get("clip", (0, 0, 0)))) * ease(f, CLIP_)
    if k in ROUND:
        o = o + np.array(ROUND[k][f]) / t
    return t, (o * 1e-3) @ FI[:3, :3]


# ---- aiming: the game's aimed rifle may point a little up and its eye sits at the height of its own sights; ours is level, with the eye behind our sights
EYE_Z = -17.0                                                                                     # the eye when the game's rifle is aimed, on the gun (mm)
_a = wk.pose_clip(BASE + "Aim", wk.rel_pose(BASE + "Aim", 0, models_dir=ORIG)[2], models_dir=ORIG)[0]["fpv_weapon"]
_d = np.array([0, 0, 1.0]) @ FI[:3, :3] @ norm(_a)
LEVEL = np.cross(_d, [0, 0, 1.0])
LEVEL = LEVEL / max(np.linalg.norm(LEVEL), 1e-9) * np.arcsin(min(np.linalg.norm(LEVEL), 1.0))
if (_d @ OC.turn(LEVEL))[2] < (_d @ OC.turn(-LEVEL))[2]:
    LEVEL = -LEVEL
AIMED = -(np.r_[np.array([0, M.SIGHT, EYE_Z - M.AHEAD]) * 1e-3, 1.0] @ FI)[:3] @ norm(_a) @ OC.turn(LEVEL) - _a[3, :3]
_n = {e: wk.rel_pose(BASE + e, 0, models_dir=ORIG)[2] for e in ("Aim", "Daim")}


def aimed(ev, f):
    """0 to 1: how far the rifle is at the eye."""
    t = min(max({"Aim": f / _n["Aim"], "AimShot": 1.0, "AShot": 1.0, "Daim": 1 - f / _n["Daim"]}.get(ev, 0.0), 0.0), 1.0)
    return t * t * (3 - 2 * t)


def make(out):
    left = {}
    if FILE("left").exists():
        m = LH.Moves(held(), FILE("left"), weights)
        m.clear(("Arm", "Disarm"), cache=HERE / "work" / "detours.json", after=(FILE("left"), __file__))
        left = dict(left=m.left, left_bend=m.bend)
    tr = tracks()
    for ev, _, n in events():
        if ev in ("Aim", "AimShot", "AShot", "Daim"):
            tr[ev, "fpv_weapon", "rot"] = list(enumerate(OC.steady(quat(norm(wk.pose_clip(BASE + ev, f, models_dir=ORIG)[0]["fpv_weapon"]) @ OC.turn(LEVEL * aimed(ev, f))) for f in range(n + 1))))
    shift = lambda ev, f: AIMED * aimed(ev, f)
    pull = [(0, .6), (1, 1), (3, 1), (7, 0)]
    fj = FILE("fingers")
    tmp = HERE / "work" / "made"
    shutil.rmtree(tmp, ignore_errors=True)
    tmp.mkdir(parents=True)
    done = OC.make(tmp, BASE, {"cock": REST["cock"][3, :3]}, pull=(None, 1.0, 1), squeeze={e: pull for e in ("Shot", "AimShot")}, fingers=fj if fj.exists() else None, flip=F, grip=(0, .0146, .012), firm=True, still=2.5,
                   free=free, tracks=tr, shift=shift, src=ORIG, **left)
    raw = Path(out).name.startswith("noway")                                                      # for right_way.py: under the game's name
    for f in tmp.iterdir():
        shutil.copyfile(f, Path(out) / ((BASE if raw else NAME) + f.name[len(BASE):]))
    left_grip.closed(out, BASE, HERE / "grip.json")
    return done


if __name__ == "__main__":
    if "left" in sys.argv:
        LH.fit(held, FILE("left"))
    if "fit" in sys.argv:
        HF.fit(spec, FILE("fingers"))
    if "way" in sys.argv:
        import right_way
        right_way.find("mosin_clips", ("Shot", "AimShot", "Reload"), FILE("way"), HERE / "work" / "noway")
    if "make" in sys.argv:
        print(*make(config.BUILD_PACK_DIR / "Models"))
