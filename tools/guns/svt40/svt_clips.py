"""svt_clips.py : hands and clips of svt40.py, set #FPVSVT40, made from the game's M1 Carbine's (#FPVM1A1: magazine with the left hand, knob at the right with the right one).
    svt_clips.py donor | left | fit | way | make      clips with our magazine's way (work/clips_svt), left hand (left.json: finished hands of our other rifles laid on this one), right hand (fingers.json), its way round the gun (way.json), clips into the pack
Changed against the game's: the magazine goes straight down out of its well before it follows the game's way; the carrier goes back 100 mm (the game's bolt 62), with an aimed shot too; the right hand goes to our knob and back with it;
aimed, the rifle is level and the eye behind our sights."""
import functools
import json
import multiprocessing
import os
import shutil
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1"); os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.dont_write_bytecode = True
sys.path[:0] = [str(HERE), str(ROOT)]
sys.path += [str(ROOT / "new_weapons" / "japan"), str(ROOT / "new_weapons" / "french")]
import config

config.setup_sys_path()
import borrow as B
import hand_fit as HF
import handfit
import hands as HD
import left_hand as LH
import numpy as np
import outline as O
import own_clips as OC
import shapes as SH
import svt40 as M
import weapon_kit as wk

BASE, NAME = "#FPVM1A1", "#FPVSVT40"
STOCK = config.UNPACKED_MODELS_DIR
CLIPS = HERE / "work" / "clips_svt"
F = np.eye(4)
GLB = HERE / "work" / "svt40.glb"
PULL = 11.0
FJ, LJ, WJ = (HERE / n for n in ("fingers.json", "left.json", "way.json"))


def ease(f, k):
    t = float(np.interp(f, *zip(*k)))
    return t * t * (3 - 2 * t)


# ---- the magazine's way
MID = np.array([0, M.AX - 66.0, (M.MAG_Z[0] + M.MAG_Z[1]) / 2])           # its middle (mm)


def donor():
    """work/clips_svt: the game's clips; the magazine leaves straight down, then follows the game's, turning about its own middle."""
    shutil.rmtree(CLIPS, ignore_errors=True)
    CLIPS.mkdir(parents=True)
    c, way = MID * 1e-3, np.array([0, -1.0, 0])
    rest = wk.rel_pose(BASE + "Idle1", 0, models_dir=STOCK)[0]["magazine"][3, :3]
    t_ = {}
    for p in sorted(q for q in STOCK.iterdir() if q.name.lower().startswith(BASE.lower()) and q.suffix.lower() == ".5ds"):
        ev = p.name[len(BASE):-4]
        pos, rot = [], []
        for f in range(wk.rel_pose(BASE + ev, 0, models_dir=STOCK)[2] + 1):
            r, w, _ = wk.rel_pose(BASE + ev, f, models_dir=STOCK)
            g, d = {k.lower(): v for k, v in w.items()}["fpv_weapon"], r["magazine"][3, :3] - rest
            n = np.linalg.norm(d)
            u = 1 - OC.ease(n, .085, .170)                                # 0: still in its well, 1: free
            q0, q1 = np.array(wk.quat(np.eye(3)), float), np.array(wk.quat(r["magazine"][:3, :3]), float)
            q = q0 * (1 - u) + (q1 if q0 @ q1 >= 0 else -q1) * u
            Rm = OC.mat(q / np.linalg.norm(q))
            v = way * (n if n > .004 else 0) * (1 - u) + d * u if ev.lower().startswith("rel") else d * 0
            x = (rest - c) @ Rm + c + v                                   # the frame's origin, so that the middle goes by v and nothing else
            pos.append((f, (np.r_[x, 1.0] @ g)[:3]))
            rot.append(np.array(wk.quat(Rm @ (g[:3, :3] / np.linalg.norm(g[:3, :3], axis=1)[:, None])), float))
        t_[ev, "magazine", "pos"], t_[ev, "magazine", "rot"] = pos, list(enumerate(OC.steady(rot)))
    OC.make(CLIPS, BASE, {}, flip=F, tracks=t_, src=STOCK)


if multiprocessing.parent_process() is None and (not (CLIPS / (BASE + "Reload.5DS")).exists() or "donor" in sys.argv):
    donor()
config.UNPACKED_MODELS_DIR = CLIPS                                       # hand_fit reads the clips there
EVENTS = [(p.name[len(BASE):-4], wk.rel_pose(BASE + p.name[len(BASE):-4], 0, models_dir=CLIPS)[2]) for p in sorted(CLIPS.glob("*.5DS"))]

# ---- right hand
LO, HI = (-34.0, -60.0, -80.0), (40.0, 84.0, 130.0)


@functools.lru_cache(None)
def spec():
    solids = HF.from_mesh(GLB, ("trigger", "inner", "mag", "case", "bullet", "bolt", "carrier", "knob", "screw", "bplate"), LO, HI)
    p = np.array(O.smooth(M.GOUT[2:-2], 1)) + [0, 1.4]
    g = np.gradient(p, axis=0)
    n = np.stack([-g[:, 1], g[:, 0]], -1) / np.linalg.norm(g, axis=1)[:, None]
    band = np.vstack([p + n * 1.3, (p - n * 1.3)[::-1]])
    return HF.Spec(BASE, solids, np.array(SH.simp(O.soft(M.TRIG, .5, 2, 2), .2)), M.PIN, PULL, touch_y=M.Y(-66), thumb_x=-22.0, wrap=14.5, thumb_down=(.0, .60), half=4.0, flip=F, guard=(band, 7.2), lo=LO, hi=HI,
                   starts=((0, 0, 0), (0, 8, -6), (4, 0, -10), (2, -8, -4), (4, 6, 4), (0, 14, -12)))


# ---- left hand
FLO, FHI = (-40.0, -20.0, 130.0), (40.0, 98.0, 620.0)


@functools.lru_cache(None)
def _gun():
    return HF.from_mesh(GLB, ("inner", "case", "bullet", "mag", "trigger", "guard", "safety"), FLO, FHI)


MAGP = np.array([M.A(u) for u in ((438.0, -30), (435.0, -80), (434.6, -118.6), (432.0, -118.6), (431.4, -124.2), (527.6, -111.6), (527.6, -108.4), (524.2, -108), (524.4, -80), (528.4, -44), (529, -30))], float)
gun = lambda q: np.where(((q > np.array(FLO) + 1) & (q < np.array(FHI) - 2)).all(1), _gun()(q), 12.0)
mag = lambda q: HF.plate(MAGP, q, -13.3, 13.3, 1.4)
fore = lambda q: np.minimum(gun(q), mag(q))
H_ = np.diag([-1.0, 1, -1, 1])
FROM = {"fore": [("garand", "#FPVGarand", "Idle1", 0, F), ("g43", "d_#FPVG43", "Idle1", 0, H_), ("m1", BASE, "Idle1", 0, F), ("mosin", "#FPVMosin", "Idle1", 0, F), ("k98", "#FPVK98", "Idle1", 0, F)],
        "mag": [("g43", "d_#FPVG43", "Reload", 36, H_), ("g43b", "d_#FPVG43", "Reload", 18, H_), ("bar", "#FPVBAR", "Reload", 20, F)]}
ZS = {"fore": range(316, 401, 12), "mag": range(196, 266, 8)}
YS = {"fore": range(-10, 40, 4), "mag": range(-80, 1, 8)}


def _left(q):
    """A finished left hand of ours laid on this rifle: (cost ...), name, turns, bones."""
    g, (n, base, ev, fr, FF), yaw, pitch, roll = q
    w = LH.skin_of()[1]
    h = B.hand(base, FF, ev, fr)
    c = h["bip01 l finger2"][3, :3]
    h = B.moved(h, B.turn((pitch, yaw, roll), c))
    s = LH.skin(h)
    solid = fore if g == "fore" else lambda u: np.minimum(mag(u), gun(u))

    def cost(p):
        r = B.score(p, solid, w)
        return (r[0] + .5 * max(abs(v) for v in r[3]), *r[1:])

    best = None
    for z in ZS[g]:
        for x in range(-12, 13, 6):
            for y in YS[g]:
                v = np.array([x, y - (c[1] * 1e3 if g == "mag" else 0), z - c[2] * 1e3])
                k = cost(s + v)
                if best is None or k[0] < best[0][0]:
                    best = (k, v)
    k, v = best
    for st in (3.0, 1.5, 1.0, .6):
        for _ in range(3):
            k, v = min(((cost(s + v + np.array(d) * st), v + np.array(d) * st) for d in [(a, b, c_) for a in (-1, 0, 1) for b in (-1, 0, 1) for c_ in (-1, 0, 1)]), key=lambda e: e[0][0])
    return k, n, (yaw, pitch, roll), v, {b: x.round(7).tolist() for b, x in B.moved(h, B.shift(v * 1e-3)).items() if " l " in b}


def left_hand():
    have, o = {p.name.lower() for p in (config.BUILD_PACK_DIR / "Models").iterdir()}, {}
    with ProcessPoolExecutor(6) as ex:
        for g in FROM:
            D = [d for d in FROM[g] if (d[1] + d[2] + ".5ds").lower() in have]
            R = sorted(ex.map(_left, [(g, d, y, p, r) for d in D for y in (-8, 0, 8) for p in (-6, 0, 6) for r in (-8, 0, 8)]), key=lambda r: r[0][0])
            for r in R[:5]:
                print(g, r[1], r[2], np.round(r[0][0], 1), r[0][1:], r[3].round(0), flush=True)
            o[g] = R[0][4]
    LJ.write_text(json.dumps(o))


def held():
    rest = wk.rel_pose(BASE + "Idle1", 0, models_dir=CLIPS)[0]["magazine"] @ F
    return LH.Held(BASE, str(CLIPS), F, rest, grips={"fore": LH.Grip(fore, None), "mag": LH.Grip(mag, gun, moves=True)}, holds={"Idle1": {"fore": [0]}, "Reload": {"mag": [12]}}, pin=True)


def weights(ev, f):
    if ev == "Disarm":
        return {"fore": ease(f, [(1, 1), (12, 0)])}
    if ev == "Arm":
        return {"fore": ease(f, [(10, 0), (24, 1)])}
    if ev != "Reload":
        return {"fore": 1.0}
    a = ease(f, [(1, 0), (9, 1), (34, 1), (44, 0)])
    return {"fore": 1 - a, "mag": a}


def moves():
    L = {k: {b: np.array(v) for b, v in h.items()} for k, h in json.loads(LJ.read_text()).items()}
    p = HERE / "work" / "left_none.json"
    p.write_text("{}")
    m = LH.Moves(held(), p, weights)
    m.T = {g: (h["bip01 l hand"], {j: (h["bip01 l finger" + j] @ np.linalg.inv(h["bip01 l " + LH.UP(j)]))[:3, :3] for j in LH.ALLJ}) for g, h in L.items()}
    return m


# ---- carrier and cocking hand. 1 = at the rear
COCK = {"Reload": [(45, 0), (50, 1), (60, 1), (66, 0)], "Arm": [(31, 0), (37, 1), (53, 1), (60, 0)]}      # the right hand is off the grip
AWAY = {k.lower(): v for k, v in COCK.items()}
KNOB_ = {"reload": [(49, 0), (52.5, 1), (54.6, 1), (59, 0)], "arm": [(37, 0), (41.5, 1), (44.6, 1), (49, 0)]}      # it has the knob
BOLT = {"reload": [(52.6, 0), (54, 1), (54.7, 1), (56, 0)], "arm": [(41.8, 0), (44, 1), (44.7, 1), (46, 0)], "shot": [(0, 0), (1, 1), (2, .45), (3, 0)], "aimshot": [(0, 0), (1, 1), (2, .45), (3, 0)], "ashot": [(0, 0), (1, 1), (2, .45), (3, 0)]}
bolt_at = lambda ev, f: float(np.interp(f, *zip(*BOLT[ev.lower()]))) if ev.lower() in BOLT else 0.0
SHOTS = tuple(e for e, _ in EVENTS if e.lower() in ("shot", "aimshot", "ashot"))
ROUND = json.loads(WJ.read_text()) if WJ.exists() else {}
LOCK = wk.rel_pose(BASE + "Idle1", 0, models_dir=STOCK)[0]["gunlock"][3, :3].copy()
HANDLE = np.array([30.0, 49.0, 190.0])                                    # front of the game's handle, closed (mm)
GRAB = np.array([4.0, 0.0, 8.0])                                          # where that skin lies on our knob


def tracks():
    return {**{(ev, "gunlock", "pos"): [(f, LOCK - [0, 0, bolt_at(ev, f) * M.TRAVEL * 1e-3]) for f in range(n + 1)] for ev, n in EVENTS},
            **{(ev, "gunlock", "rot"): [(0, np.array(wk.quat(np.eye(3)), float)), (n, np.array(wk.quat(np.eye(3)), float))] for ev, n in EVENTS}}


@functools.lru_cache(None)
def to_knob(ev):
    """For each frame: how the game's right hand must move (mm) for the skin that pulls the game's handle to lie on our knob."""
    v, _, _, par, inv, vj, names, _ = HD.load(HF.HANDS)
    low = [n.lower() for n in names]
    w = np.array(["" if j == 0 else low[j - 1] for j in vj[:, 0]])
    R = np.nonzero(np.char.find(w, " r finger") >= 0)[0]
    j, wt, P = vj[R, 0], vj[R, 1] / 256.0, np.c_[v[R, :3], np.ones(len(R))]
    S, Gz = [], []
    for f in range(wk.rel_pose(BASE + ev, 0, models_dir=CLIPS)[2] + 1):
        N = wk.pose_clip(BASE + ev, f, models_dir=CLIPS)[0]
        I = np.linalg.inv(N["fpv_weapon"]) @ F
        q = {a.lower(): N[a] @ I for a in N}
        A = np.array([np.eye(4)] + [inv[i] @ q[a] for i, a in enumerate(low)])
        S.append(np.einsum("ni,nij->nj", P, A[j] * (1 - wt)[:, None, None] + A[np.r_[0, par][j]] * wt[:, None, None])[:, :3] * 1e3)
        Gz.append((N["gunlock"] @ I)[3, 2] * 1e3 - LOCK[2] * 1e3)
    k = KNOB_[ev.lower()]
    lead, last = int(round(np.interp(1, *zip(*[(b, a) for a, b in BOLT[ev.lower()][:2]])))), int(k[2][0])      # that skin is chosen once, when the game's hand has its handle right back
    i = np.argsort(np.linalg.norm(S[lead] - (HANDLE + [0, 0, Gz[lead]]), axis=1))[:25]
    o = []
    for f in range(len(S)):
        u = min(max(f, int(np.ceil(k[1][0]))), last)
        o.append(M.KNOB + GRAB - [0, 0, bolt_at(ev, u) * M.TRAVEL] - S[u][i].mean(0))
    return np.array(o)


def free(ev, f):
    if ev not in COCK:
        return 0.0, np.zeros(3)
    t = max(ease(f, COCK[ev]), 1e-3)
    o = to_knob(ev)[f] * ease(f, KNOB_[ev.lower()])
    if ev.lower() in ROUND:
        o = o + np.array(ROUND[ev.lower()][f]) / t
    return t, o * 1e-3


# ---- aiming: gun and arms turned together until our line of sight is the eye's
norm = lambda a: a[:3, :3] / np.linalg.norm(a[:3, :3], axis=1)[:, None]
EYE_Z = float(os.environ.get("SVT_EYE", 20))                              # the eye on the rifle when it is aimed (mm): 300 behind the notch
_n = {e: wk.rel_pose(BASE + e, 0, models_dir=CLIPS)[2] for e in ("Aim", "Daim")}
_a = np.array(wk.pose_clip(BASE + "Aim", _n["Aim"], models_dir=CLIPS)[0]["fpv_weapon"])
_d = np.array([0, 0, 1.0]) @ norm(_a)
LEVEL = np.cross(_d, [0, 0, 1.0])
LEVEL = LEVEL / max(np.linalg.norm(LEVEL), 1e-9) * np.arcsin(min(np.linalg.norm(LEVEL), 1.0))
if (_d @ OC.turn(LEVEL))[2] < (_d @ OC.turn(-LEVEL))[2]:
    LEVEL = -LEVEL
AIMED = -np.array([0, M.SIGHT, EYE_Z]) * 1e-3 @ norm(_a) @ OC.turn(LEVEL) - _a[3, :3]


def aimed(ev, f):
    t = min(max({"Aim": f / _n["Aim"], "AimShot": 1.0, "AShot": 1.0, "Daim": 1 - f / _n["Daim"]}.get(ev, 0.0), 0.0), 1.0)
    return t * t * (3 - 2 * t)


def tilt(ev, f):
    t = aimed(ev, f)
    return None if not t else (LEVEL * t, wk.pose_clip(BASE + ev, f, models_dir=CLIPS)[0]["fpv_weapon"][3, :3] + AIMED * t)


def make(out):
    m = moves()
    m.clear(("Arm", "Disarm", "Reload"), cache=HERE / "work" / "detours.json", after=(LJ, HERE / "svt40.py", __file__))
    raw = Path(out).name.startswith("noway")
    tmp = HERE / "work" / ("made_raw" if raw else "made")
    shutil.rmtree(tmp, ignore_errors=True)
    tmp.mkdir(parents=True)
    pull = [(0, 1), (3, 1), (7, 0)]
    done = OC.make(tmp, BASE, {"cock": (0, M.PIN[1] * 1e-3, M.PIN[0] * 1e-3)}, pull=(PULL, 1.0, 1), squeeze={e: pull for e in SHOTS}, left=m.left, left_bend=m.bend, fingers=FJ if FJ.exists() else None, flip=F,
                   grip=(0, .010, .010), firm=True, still=1.0, free=free, tracks=tracks(), shift=lambda ev, f: AIMED * aimed(ev, f), tilt=tilt, src=CLIPS)
    for f in tmp.iterdir():
        shutil.copy2(f, Path(out) / ((BASE if raw else NAME) + f.name[len(BASE):]))
    return done


if __name__ == "__main__":
    if "left" in sys.argv:
        left_hand()
    if "fit" in sys.argv:
        J = ROOT / "base_game" / "carbine" / "fingers_m1.json"             # our Carbine's finished hand, the same clips
        handfit.fit(spec, GLB, FJ, [(J, d, st) for d, st in (((0, 0, 0), 0), ((0, 4, -4), 0), ((2, 6, 2), .1), ((0, -4, 4), .1), ((3, 2, 8), 0), ((2, 8, -10), .15), ((-2, 0, -8), 0), ((4, 10, 6), .2), ((0, 0, 14), 0), ((3, -8, 0), 0), ((2, 14, 0), .1), ((0, 6, 12), .2))])
    if "way" in sys.argv:
        import right_way
        right_way.find("svt_clips", ("Reload", "Arm"), WJ, HERE / "work" / "noway_svt")
    if "make" in sys.argv:
        print(NAME, *make(config.BUILD_PACK_DIR / "Models"), "aimed: moved", (AIMED * 1e3).round(1), "turned", np.degrees(LEVEL).round(2))
