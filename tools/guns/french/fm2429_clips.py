"""fm2429_clips.py : hands and clips of fm2429.py, set #FPVFM24, made from the game's ZB vz. 26's as our own ZB uses them (tools/guns/zb26/work/clips_held: one name for all, left arm under the gun).
    fm2429_clips.py left | fit | way | make      left hands (left_fm.json), right hand (fingers_fm.json, started from our ZB's), the right hand's way to the knob (way_fm.json), clips into the pack
Left hand: on the wooden fore-grip (the best of our rifles' hands, brought over whole), in the reload round the magazine (whose: FM_MAG). Cocked with the right hand, as the real one; the knob lies where the game's handle does.
The trigger moves (the rear one); aimed, gun and arms are laid on the line of our sights."""
import functools
import json
import os
import shutil
import sys
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1"); os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
GUN = lambda n: next(p for p in (HERE.parent / n, HERE.parents[1] / "base_game" / n) if p.exists())      # another gun's folder
sys.dont_write_bytecode = True
sys.path[:0] = [str(HERE), str(ROOT)]
sys.path.append(str(GUN("japan")))
import config

config.setup_sys_path()
import borrow as B
import fm2429 as M
import hand_fit as HF
import handfit
import hands as HD
import left_hand as LH
import numpy as np
import outline as O
import own_clips as OC
import shapes as SH
import weapon_kit as wk

GAME = BASE = "#FPVZ26"
NAME = "#FPVFM24"
ORIG = config.UNPACKED_MODELS_DIR
CLIPS = HERE / "work" / "clips_fm"
if not CLIPS.exists():                                                    # one key a frame: the game's reload has two for some, and the hands jumped there
    import subprocess

    import hd2_5ds as h5
    if not (GUN("zb26") / "work" / "clips_held").exists():               # its script makes them when it starts
        subprocess.run([sys.executable, str(GUN("zb26") / "zb26_clips.py")], check=True)
    shutil.copytree(GUN("zb26") / "work" / "clips_held", CLIPS)
    for p in CLIPS.glob("*.5DS"):
        a = h5.load(str(p))
        p.write_bytes(OC.build(a["frames"], [(o["name"], {t: sorted(dict(k).items()) for t, k in OC.keys_of(a, o).items()}) for o in a["objects"]], a["raw"][6:14]))
config.UNPACKED_MODELS_DIR = CLIPS                                       # hand_fit reads the clips there
PULL = 10.0
F = np.eye(4)
FJ, LJ, WJ = HERE / "fingers_fm.json", HERE / "left_fm.json", HERE / "way_fm.json"
GLB = HERE / "work" / "fm.glb"
LO, HI = (-34.0, -112.0, -75.0), (34.0, 60.0, 130.0)
SKIP = ("trigger", "inner", "mag", "round", "handle", "slide", "ring", "pin", "leg", "foot", "brace")


def ease(f, k):
    t = float(np.interp(f, *zip(*k)))
    return t * t * (3 - 2 * t)


@functools.lru_cache(None)
def spec():
    solids = HF.from_mesh(GLB, SKIP, LO, HI)
    p = np.array(O.smooth(M.GUARD, 1))
    g = np.gradient(p, axis=0)
    n = np.stack([-g[:, 1], g[:, 0]], -1) / np.linalg.norm(g, axis=1)[:, None]
    return HF.Spec(GAME, solids, np.array(SH.simp(O.soft(M.TRIG, .5, 2, 2), .2)), M.PIN, PULL, shot=0, half=3.4, flip=F, guard=(np.vstack([p + n * 1.2, (p - n * 1.2)[::-1]]), 6.4), touch_y=M.Y(505), thumb_x=-(M.WG + 6.5), wrap=M.WG, lo=LO, hi=HI, thumb_down=(.10, .55))


# ---- solids for the left hand: the front of the gun with its fore-grip, the receiver beside the magazine, the magazine
FLO, FHI = (-44.0, -56.0, 130.0), (44.0, 90.0, 400.0)
MLO, MHI = (-44.0, -30.0, 30.0), (44.0, 130.0, 330.0)


@functools.lru_cache(None)
def _mesh(lo, hi):
    return HF.from_mesh(GLB, SKIP, lo, hi)


def _in(lo, hi, q):
    return np.where(((q > np.array(lo) + 1) & (q < np.array(hi) - 2)).all(1), _mesh(lo, hi)(q), 12.0)


under = lambda q: _in(FLO, FHI, q)
gun = lambda q: np.minimum(_in(MLO, MHI, q), _in(FLO, FHI, q))
body = gun                                                               # for the check
mag = lambda q: HF.plate(np.array(M.MAGP, float), q, -12.3, 12.3, 1.2)
HOLD_Z = (M.Z(871) + M.Z(1040)) / 2


def scan(h, grid, cost):
    """The hand h moved to the cheapest of the places in grid (mm), then finer."""
    s = LH.skin(h)
    v = min(grid, key=lambda g: cost(s + np.array(g))[0])
    for step in (2.0, 1.0):
        v = min([tuple(np.array(v) + np.array((a, b, c)) * step) for a in range(-2, 3) for b in range(-2, 3) for c in range(-2, 3)], key=lambda g: cost(s + np.array(g))[0])
    return B.moved(h, B.shift(np.array(v) * 1e-3)), cost(s + np.array(v)), v


def _under(q):
    n, base, F_, roll, dz = q
    w = LH.skin_of()[1]
    h = B.hand(base, F_)
    z0, y0 = h["bip01 l finger2"][3, 2] * 1e3, LH.skin(h)[:, 1].mean()
    h = B.moved(h, B.turn((0, 0, roll), (0, M.AX * 1e-3 - .06, .24)))
    r = scan(h, [(x, y - y0, HOLD_Z + dz - z0) for x in range(-12, 13, 4) for y in range(-90, 0, 5)], lambda s: B.score(s, under, w))
    return r, n, roll, dz


def _mag(q):
    don, ev, fr, yaw, roll = q
    w = LH.skin_of()[1]
    pack = GUN("zb26") / "source" if don == GAME else config.BUILD_PACK_DIR / "Models"
    p = [wk.rel_pose(don + e, f, models_dir=pack)[0]["magazine"] for e, f in ((ev, fr), ("Idle1", 0))]
    h = B.moved(B.hand(don, B.I4, ev, fr, pack), np.linalg.inv(p[0]) @ p[1])
    h = B.moved(h, B.turn((0, yaw, roll), h["bip01 l finger2"][3, :3]))
    m = LH.skin(h).mean(0)

    def close_(s):
        r = B.score(s, lambda u: np.minimum(mag(u), gun(u)), w)
        return (r[0] + .6 * abs(r[3][4]), *r[1:])

    return scan(h, [(x - m[0], y - m[1], z - m[2]) for x in range(-54, 1, 6) for y in (112, 124, 136, 150, 164) for z in range(100, 246, 8)], close_), don, yaw, roll


def left_hands(only=None):
    from concurrent.futures import ProcessPoolExecutor
    o = {}
    with ProcessPoolExecutor(6) as ex:
        if only in (None, "under"):
            Q = [(n, *B.RIFLES[n], r, dz) for n in ("k98", "m1", "aris", "thom", "garand", "g43") for r in (0, 12) for dz in (-8, 8)]
            T = sorted(ex.map(_under, Q), key=lambda r: r[0][1][0])
            for r in T[:5]:
                print("under", r[1:], r[0][1], np.round(r[0][2], 0))
            o["under"] = T[0][0][0]
        if only in (None, "mag"):
            Q = [(d, e, f, y, r) for d, e, f in (("#FPVM1A1", "Reload", 8), ("#FPVType99", "Reload", 14), ("#FPVZ26", "Reload", 14)) for y in (0, 15, 30) for r in (0, 10)]
            T = sorted(ex.map(_mag, Q), key=lambda r: r[0][1][0])
            for r in T[:5]:
                print("mag", r[1:], r[0][1], np.round(r[0][2], 0))
            o["mag"] = T[0][0][0]
    return o


def held():
    rest = wk.rel_pose(GAME + "Idle1", 0, models_dir=CLIPS)[0]["magazine"] @ F
    return LH.Held(GAME, str(CLIPS), F, rest, grips={"under": LH.Grip(under, gun), "mag": LH.Grip(mag, gun, moves=True)}, holds={"Idle1": {"under": [0]}}, pin=True)


def weights(ev, f):
    if ev != "Reload":
        return {"under": 1.0}
    t0, t1 = ease(f, [(0, 0), (7, 1)]), ease(f, [(34, 0), (43, 1)])
    return {"under": max(1 - t0, t1), "mag": t0 * (1 - t1)}


BEND = np.array([-70.0, -14.0, 0.0])                                      # between the two holds the hand swings out to the left


class Way(LH.Moves):
    def left(s, ev, f, turned):
        w = weights(ev, f)
        return super().left(ev, f, turned) + 4 * sum(v * (1 - v) for v in w.values()) / 2 * BEND * 1e-3 @ s.I


def moves():
    L = {k: {b: np.array(v) for b, v in h.items()} for k, h in json.loads(LJ.read_text()).items()}
    p = HERE / "work" / "left_none.json"
    p.write_text("{}")
    m = Way(held(), p, weights)
    m.T = {g: (h["bip01 l hand"], {j: (h["bip01 l finger" + j] @ np.linalg.inv(h["bip01 l " + LH.UP(j)]))[:3, :3] for j in LH.ALLJ}) for g, h in L.items()}
    return m


# ---- cocking: the knob goes straight back
KNOB, TRAVEL = np.array([33.0, M.KNOB[1], M.KNOB[2]]), M.TRAVEL
COCK = {"Reload": [(33, 0), (39, 1), (50, 1), (55, 0)]}                   # the right hand off the grip
AWAY = {"reload": COCK["Reload"]}                                         # for right_way.py
HAS = [(40, 0), (45, 1), (50, 1), (53, 0)]                                # it has the knob
BACK = [(46, 0), (47, .3), (48, .75), (49, 1), (50, .4), (51, 0)]
back = lambda ev, f: float(np.interp(f, *zip(*BACK))) * TRAVEL if ev == "Reload" else 0.0
GRAB = np.array([8.0, 0.0, 9.0])                                          # that skin lies in front of the knob: the fingers hook it and pull
LEAD = 46
ROUND = json.loads(WJ.read_text()) if WJ.exists() else {}


@functools.lru_cache(None)
def to_knob(ev):
    """For each frame: how the game's right hand must move (mm) for its nearest skin to lie on our knob."""
    v, _, _, par, inv, vj, names, _ = HD.load(HF.HANDS)
    low = [n.lower() for n in names]
    w = np.array(["" if j == 0 else low[j - 1] for j in vj[:, 0]])
    R = np.nonzero(np.char.find(w, " r finger") >= 0)[0]
    j, wt, P = vj[R, 0], vj[R, 1] / 256.0, np.c_[v[R, :3], np.ones(len(R))]
    S = []
    for f in range(wk.rel_pose(BASE + ev, 0, models_dir=CLIPS)[2] + 1):
        N = wk.pose_clip(BASE + ev, f, models_dir=CLIPS)[0]
        I = np.linalg.inv(N["fpv_weapon"])
        q = {a.lower(): N[a] @ I for a in N}
        A = np.array([np.eye(4)] + [inv[i] @ q[a] for i, a in enumerate(low)])
        S.append(np.einsum("ni,nij->nj", P, A[j] * (1 - wt)[:, None, None] + A[np.r_[0, par][j]] * wt[:, None, None])[:, :3] * 1e3)
    i = np.argsort(np.linalg.norm(S[LEAD] - KNOB, axis=1))[:25]           # the skin that has the game's handle when the hand has closed (the knob lies there too): it keeps ours all the way
    o = []
    for f in range(len(S)):
        u = min(max(f, LEAD), 50)
        n = KNOB + GRAB - [0, 0, back(ev, u)] - S[u][i].mean(0)
        o.append(n)
    return np.array(o)


def free(ev, f):
    if ev not in COCK:
        return 0.0, np.zeros(3)
    t = max(ease(f, COCK[ev]), 1e-3)
    return t, (to_knob(ev)[f] * ease(f, HAS) + (np.array(ROUND[ev.lower()][f]) / t if ev.lower() in ROUND else 0)) * 1e-3


R0 = wk.rel_pose(GAME + "Idle1", 0, models_dir=CLIPS)[0]
REST = {k: np.array([[1.0, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [*R0[k][3, :3], 1]]) for k in ("gunlock", "gunlock01")}
EVENTS = [p.name[len(GAME):-4] for p in sorted(CLIPS.glob("*.5DS"))]


def tracks():
    t = {}
    for ev in EVENTS:
        n = wk.rel_pose(GAME + ev, 0, models_dir=CLIPS)[2]
        for part in ("gunlock", "gunlock01"):
            t[ev, part, "pos"] = [(f, R0[part][3, :3] - [0, 0, back(ev, f) * 1e-3]) for f in range(n + 1)]
            t[ev, part, "rot"] = [(0, np.array(wk.quat(np.eye(3)), float))]
    return t


# ---- aiming: gun and arms turned together until our line of sight is the eye's
norm = lambda a: a[:3, :3] / np.linalg.norm(a[:3, :3], axis=1)[:, None]
EYE_Z = M.Z(M.RS) - float(os.environ.get("FM_EYE", 290))                  # the eye on the gun when it is aimed (mm)
_n = {e: wk.rel_pose(GAME + e, 0, models_dir=CLIPS)[2] for e in ("Aim", "Daim")}
_a = np.array(wk.pose_clip(GAME + "Aim", _n["Aim"], models_dir=CLIPS)[0]["fpv_weapon"])
_s = np.array([0, M.line(100.0) - M.line(0.0), 100.0]); _s = _s / np.linalg.norm(_s)
_d = _s @ norm(_a)
LEVEL = np.cross(_d, [0, 0, 1.0])
LEVEL = LEVEL / max(np.linalg.norm(LEVEL), 1e-9) * np.arcsin(min(np.linalg.norm(LEVEL), 1.0))
if (_d @ OC.turn(LEVEL))[2] < (_d @ OC.turn(-LEVEL))[2]:
    LEVEL = -LEVEL
AIMED = -np.array([M.OFF(0), M.line(EYE_Z), EYE_Z]) * 1e-3 @ norm(_a) @ OC.turn(LEVEL) - _a[3, :3]


def aimed(ev, f):
    t = min(max({"Aim": f / _n["Aim"], "AimShot": 1.0, "Daim": 1 - f / _n["Daim"]}.get(ev, 0.0), 0.0), 1.0)
    return t * t * (3 - 2 * t)


def tilt(ev, f):
    t = aimed(ev, f)
    return None if not t else (LEVEL * t, wk.pose_clip(GAME + ev, f, models_dir=CLIPS)[0]["fpv_weapon"][3, :3] + AIMED * t)


def make(out):
    m = moves()
    m.clear(("Reload",), grid=((-120, 24), (-72, 60), (-60, 60)), cache=HERE / "work" / "detours_fm.json", after=(LJ, HERE / "fm2429.py", __file__))
    raw = Path(out).name.startswith("noway")                              # for right_way.py: under the game's name
    tmp = HERE / "work" / ("made_fm_raw" if raw else "made_fm")
    shutil.rmtree(tmp, ignore_errors=True)
    tmp.mkdir(parents=True)
    pull = [(0, 1), (3, 1), (7, 0)]
    done = OC.make(tmp, GAME, {"cock": (0, M.PIN[1] * 1e-3, M.PIN[0] * 1e-3)}, pull=(PULL, 1.0, 1), squeeze={e: pull for e in ("Shot", "AimShot")}, left=m.left, left_bend=m.bend, fingers=FJ, flip=F,
                   grip=(0, M.Y(565) * 1e-3, 0), firm=True, still=1.0, free=free, tracks=tracks(), shift=lambda ev, f: AIMED * aimed(ev, f), tilt=tilt, src=CLIPS)
    for f in tmp.iterdir():
        shutil.copy2(f, Path(out) / ((GAME if raw else NAME) + f.name[len(GAME):]))
    return done


if __name__ == "__main__":
    if "left" in sys.argv:
        o = left_hands(next((a for a in sys.argv if a in ("under", "mag")), None))
        LJ.write_text(json.dumps({**(json.loads(LJ.read_text()) if LJ.exists() else {}), **{n: {b: v.round(7).tolist() for b, v in h.items() if " l " in b} for n, h in o.items()}}))
    if "fit" in sys.argv:
        Z = GUN("zb26") / "fingers.json"
        handfit.fit(spec, GLB, FJ, [(Z, d, st) for d, st in (((0, 0, 0), 0), ((0, -4, 8), -.2), ((0, 0, 12), -.3), ((0, -8, 4), -.1), ((0, 4, 8), -.2), ((1, 0, 16), -.4))])
    if "way" in sys.argv:
        import right_way
        right_way.find("fm2429_clips", ("Reload",), WJ, HERE / "work" / "noway_fm")
    if "make" in sys.argv:
        print(NAME, *make(config.BUILD_PACK_DIR / "Models"), "aimed: moved", (AIMED * 1e3).round(1), "turned", np.degrees(LEVEL).round(2))
