"""springfield_clips.py : hands and clips of springfield.py. Three sets, chosen by SP_VARIANT: a1 / a1un = the game's own names #FPVSpringf... (items 14 and 15; m1903 / unertl, retired, had them before), a3 = #FPVSprAt... (460), a4 = #FPVSprAf... (461):
the A3 aims through a peep at another height, the A4 has another grip.
    springfield_clips.py left | fit | way (m1903 and unertl each) | make      left hand (left_SET.json), right hand (fingers_SET.json), the right hand's way round the stock (way_SET.json), clips into the pack
Changed against the game's:
- both hands lie on our stock; the trigger turns about its pin and the finger goes with it;
- the bolt goes back 107 mm instead of 67 (a round is 85 mm long) and the handle is turned down only as far as it belongs (the game's reload turned it 34 degrees too far); the hand is drawn to our knob while it works it;
- sleeve, safety, cocking piece and extractor (`gunlock01`) slide with the bolt; the game's copy of that part was shrunk to nothing in the clips' models;
- rounds: the hand brings them 76 mm further back, where the real magazine is; case and bullet move as one; the empty case comes out on the bolt's face, its bullet is gone;
- aimed, the rifle stands at the height of our sights and M.AHEAD mm further forward."""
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
import hd2_4ds as h4
import left_grip
import left_hand as LH
import numpy as np
import outline as O
import own_clips as OC
import shapes as SH
import springfield as M
import weapon_kit as wk

BASE = "#FPVSpringf"
SET = {"m1903": "m1903", "unertl": "m1903", "a3": "a3", "a4": "a4", "a1": "a1", "a1un": "a1"}[M.VAR]
NAME = {"m1903": BASE, "a3": "#FPVSprAt", "a4": "#FPVSprAf", "a1": BASE}[SET]
ORIG = config.UNPACKED_MODELS_DIR
F = np.array([[0, 0, -1, 0], [-1, 0, 0, 0], [0, 1, 0, 0], [.0100, 0, 0, 1.0]])                   # from the clips' gun axes to the script's (metres)
FI = np.linalg.inv(F)
GLB = HERE / "work" / ("sp_%s.glb" % M.VAR)
PULL = 9.0
PIN = M.A((917, 1038))
FILE = lambda n: HERE / ("%s_%s.json" % (n, SET))
load = lambda n, d: json.loads(FILE(n).read_text()) if FILE(n).exists() else d
AWAY = {"shot": [(5, 0), (9, 1), (29, 1), (34, 0)], "reload": [(0, 0), (4, 1), (112, 1), (118, 0)]}                                                  # the right hand is off the grip
KNOB_ = {"shot": [(9, 0), (12, 1), (23, 1), (27, 0)], "reload": [(2, 0), (5, 1), (8, 1), (10, 0), (97, 0), (101, 1), (104, 1), (108, 0)]}            # it has the knob
ROUND_ = [(8, 0), (12, 1), (94, 1), (99, 0)]                                                                                                          # it brings rounds
BACK = {"shot": [(14, 0), (15, .3), (16, .65), (17, .92), (18, 1), (19, 1), (20, .7), (21, 0)], "reload": [(4, 0), (5, .15), (6, .7), (7, 1), (99, 1), (100, .6), (101, .25), (102, 0)]}
TURN = {"shot": [(13, 0), (14, 45), (15, 67), (22, 67), (23, 25), (24, 0)], "reload": [(2, 0), (3, 22), (4, 52), (5, 67), (102, 67), (103, 32), (104, 0)]}
for _e in ("aims", "oshot"):
    AWAY[_e], KNOB_[_e], BACK[_e], TURN[_e] = AWAY["shot"], KNOB_["shot"], BACK["shot"], TURN["shot"]
for _d in (AWAY, KNOB_, BACK, TURN):
    _d["oreload"] = _d["reload"]
SHOTS, LOADS = ("shot", "aims", "oshot"), ("reload", "oreload")
ROUND = load("way", {})


def ease(f, k):
    t = float(np.interp(f, *zip(*k)))
    return t * t * (3 - 2 * t)


back = lambda k, f: float(np.interp(f, *zip(*BACK[k]))) * M.TRAVEL if k in BACK else 0.0          # mm
turned = lambda k, f: float(np.interp(f, *zip(*TURN[k]))) if k in TURN else 0.0                   # degrees
G = lambda p: (np.r_[np.array(p, float) * 1e-3, 1.0] @ FI)[:3]                                    # a place on our gun (mm) in the clips' gun axes

# ---- right hand
LO, HI = (-32.0, -70.0, -230.0), (32.0, 116.0 if M.SCOPED else 90.0, 30.0)


@functools.lru_cache(None)
def spec():
    solids = HF.from_mesh(GLB, ("trigger", "inner", "case", "bullet", "follower", "handle", "disc", "screw"), LO, HI)
    p = np.array(O.smooth(M.GUARD, 1))
    g = np.gradient(p, axis=0)
    n = np.stack([-g[:, 1], g[:, 0]], -1) / np.linalg.norm(g, axis=1)[:, None]
    band = np.vstack([p + n * 1.5, (p - n * 1.5)[::-1]])
    trig = np.array(SH.simp(O.soft(M.TRIG, .5, 2, 2), .2))
    return HF.Spec(BASE, solids, trig, PIN, PULL, shot=0, touch_y=M.YA(912, 1078), thumb_x=-20.5, wrap=14.0, thumb_down=(.0, .60), half=3.7, flip=F, guard=(band, 6.6), lo=LO, hi=HI,
                   starts=((12, 2, -8), (14, -4, -12), (12, 6, -14), (16, -2, -6), (10, 4, -20), (14, 8, -10)))


# ---- left hand
FLO, FHI = (-38.0, -24.0, 90.0), (38.0, 86.0, 330.0)


@functools.lru_cache(None)
def fore_():
    return HF.from_mesh(GLB, ("inner", "case", "bullet", "follower", "disc", "screw"), FLO, FHI)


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
SEAT = np.array([0.0, M.TOP, M.ZR + 26.0])                                                        # the round's middle in the magazine
REST = {"gunlock": place(norm(_r["gunlock"]), (0, M.AX, Z0)), "gunlock01": place(norm(_r["gunlock"]), (0, M.AX, Z0)), "nabojnice": place(norm(_r["nabojnice"]), SEAT), "kulka": place(norm(_r["nabojnice"]), SEAT), "cock": place(np.eye(3), (0, PIN[1], PIN[0]))}
BUTT = np.array([0.0, -55.0, -330.0])                                                             # hidden inside the butt
CL = np.array([1.0, SEAT[1] - 38.0, SEAT[2] - 85.0])                                              # the game's hand puts the round's middle at (-1, 38, 85)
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


# the empty case, from frame 19 on (mm): up, forward and to the right, clear of the telescope. Thrown straight to the right it was behind the hand after one frame: nobody saw it (found by play, 2026-12-31)
THROWN = [(30, 62, 20), (46, 104, 62), (62, 138, 104), (80, 163, 144), (100, 180, 182), (128, 188, 214), (172, 180, 238), (232, 152, 254), (312, 104, 262), (412, 36, 262)]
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
        for part in ("gunlock", "gunlock01"):
            t[ev, part, "pos"] = [(f, G((0, M.AX, Z0 - back(k, f)))) for f in fr]
        t[ev, "gunlock", "rot"] = list(enumerate(OC.steady(quat(REST["gunlock"][:3, :3] @ lathe(turned(k, f))) for f in fr)))
        t[ev, "gunlock01", "rot"] = [(0, quat(REST["gunlock01"][:3, :3])), (n, quat(REST["gunlock01"][:3, :3]))]
        a = [PULL * float(np.interp(f, *zip(*PULLED))) if k in SHOTS else 0.0 for f in fr]
        t[ev, "cock", "rot"] = [(f, quat(OC.turn((0, -np.radians(v), 0)))) for f, v in enumerate(a)]
        for part in ("nabojnice", "kulka"):
            p, r = [], []
            for f in fr:
                q, w = SEAT, norm(REST["nabojnice"])
                if k in SHOTS and 14 <= f <= 19 + len(THROWN):
                    if part == "kulka" or f == 19 + len(THROWN):
                        q = BUTT
                    elif f <= 18:                                                                 # on the bolt's face
                        q = np.array([0, M.AX, M.FACE - 1.5 + 26 - back(k, f)])
                    else:
                        q = np.array(THROWN[f - 19], float)
                        w = norm(wk.rel_pose(BASE + ev, min(f, 22), models_dir=ORIG)[0]["nabojnice"]) @ lathe(-38.0 * max(0, f - 22))
                elif k in LOADS and f < 95:
                    g = wk.rel_pose(BASE + ev, f, models_dir=ORIG)[0]["nabojnice"]
                    q = (g @ F)[3, :3] * 1e3
                    q = BUTT if f < 12 or q[2] < -200 else q + CL * ease(f, ROUND_)
                    w = norm(g) if f >= 12 else w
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
        o = o + (CL + np.array(HOLDS.get("round", (0, 0, 0)))) * ease(f, ROUND_)
    if k in ROUND:
        o = o + np.array(ROUND[k][f]) / t
    return t, (o * 1e-3) @ FI[:3, :3]


# ---- aiming: the game's aimed rifle points 0.12 degrees up and its eye sits at the height of its own sights; ours is level, with the eye behind our sights
EYE_Z = -118.7                                                                                    # the eye when the game's rifle is aimed, on the gun (mm)
_a = wk.pose_clip(BASE + "Aim", wk.rel_pose(BASE + "Aim", 0, models_dir=ORIG)[2], models_dir=ORIG)[0]["fpv_weapon"]
_d = np.array([0, 0, 1.0]) @ FI[:3, :3] @ norm(_a)
LEVEL = np.cross(_d, [0, 0, 1.0])
LEVEL = LEVEL / max(np.linalg.norm(LEVEL), 1e-9) * np.arcsin(min(np.linalg.norm(LEVEL), 1.0))
if (_d @ OC.turn(LEVEL))[2] < (_d @ OC.turn(-LEVEL))[2]:
    LEVEL = -LEVEL
AIMED = -(np.r_[np.array([0, M.SIGHT, EYE_Z - M.AHEAD]) * 1e-3, 1.0] @ FI)[:3] @ norm(_a) @ OC.turn(LEVEL) - _a[3, :3]
_n = {e: wk.rel_pose(BASE + e, 0, models_dir=ORIG)[2] for e in ("Aim", "Daim")}


LOADING = np.array([-.012, .012, .060])                                                          # while rounds go in the rifle is held further forward (metres, the eye's axes): our magazine lies further back, it was at the edge of the screen


def aimed(ev, f):
    """0 to 1: how far the rifle is at the eye."""
    t = min(max({"Aim": f / _n["Aim"], "AimS": 1.0, "AShot": 1.0, "Daim": 1 - f / _n["Daim"]}.get(ev, 0.0), 0.0), 1.0)
    return t * t * (3 - 2 * t)


def make(out):
    left = {}
    if FILE("left").exists():
        m = LH.Moves(held(), FILE("left"), weights)
        m.clear(("Arm", "Disarm", "OAim", "ODim"), cache=HERE / "work" / ("detours_%s.json" % SET), after=(FILE("left"), __file__))
        left = dict(left=m.left, left_bend=m.bend)
    tr = tracks()
    for ev, _, n in events():
        if ev in ("Aim", "AimS", "AShot", "Daim"):
            tr[ev, "fpv_weapon", "rot"] = list(enumerate(OC.steady(quat(norm(wk.pose_clip(BASE + ev, f, models_dir=ORIG)[0]["fpv_weapon"]) @ OC.turn(LEVEL * aimed(ev, f))) for f in range(n + 1))))
    shift = lambda ev, f: AIMED * aimed(ev, f) + (LOADING * ease(f, [(5, 0), (14, 1), (90, 1), (100, 0)]) if ev.lower() in LOADS else 0.0)
    pull = [(0, .6), (1, 1), (3, 1), (7, 0)]
    fj = FILE("fingers")
    tmp = HERE / "work" / ("made_" + SET)
    shutil.rmtree(tmp, ignore_errors=True)
    tmp.mkdir(parents=True)
    done = OC.make(tmp, BASE, {"cock": REST["cock"][3, :3]}, pull=(None, 1.0, 1), squeeze={e: pull for e in ("Shot", "AimS", "OShot")}, fingers=fj if fj.exists() else None, flip=F, grip=(0, .003, -.116), firm=True, still=2.5,
                   free=free, tracks=tr, shift=shift, src=ORIG, **left)
    for f in tmp.glob("*.4ds"):                                                                   # the sleeve was shrunk to a five-hundredth
        m = h4.load(str(f))
        for q in m["frames"]:
            if q["name"].lower() == "gunlock01":
                q["scale"] = (1.0, 1.0, 1.0)
        h4.save(m, str(f))
    raw = Path(out).name.startswith("noway")                                                      # for right_way.py: under the game's name
    for f in tmp.iterdir():
        shutil.copyfile(f, Path(out) / ((BASE if raw else NAME) + f.name[len(BASE):]))
    if NAME == BASE:
        left_grip.closed(out, BASE, HERE / "grip.json")
    return done


if __name__ == "__main__":
    if "left" in sys.argv:
        LH.fit(held, FILE("left"))
    if "fit" in sys.argv:
        HF.fit(spec, FILE("fingers"))
    if "way" in sys.argv:
        import right_way
        evs = {"m1903": ("Shot", "AimS", "Reload"), "a3": ("Shot", "AimS", "Reload"), "unertl": ("OShot", "OReload"), "a4": ("OShot", "OReload"), "a1": ("Shot", "AimS", "Reload"), "a1un": ("OShot", "OReload")}[M.VAR]      # the scoped rifles' own clips are fitted round the telescope
        new = HERE / "work" / ("way_%s.json" % M.VAR)
        right_way.find("springfield_clips", evs, new, HERE / "work" / ("noway_" + M.VAR))
        FILE("way").write_text(json.dumps({**load("way", {}), **json.loads(new.read_text())}))
    if "make" in sys.argv:
        print(*make(config.BUILD_PACK_DIR / "Models"))
