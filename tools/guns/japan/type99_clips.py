"""type99_clips.py : hands and clips of type99.py, set #FPVType99, made from our ZB vz. 26's finished ones (tools/guns/zb26, #FPVZb26 in build/pack).
    type99_clips.py both | fit | make      left hands (left_t99.json), right hand (fingers_t99.json), clips into the pack
Left hand, all brought over whole (borrow.py): under gas tube and barrel at rest (the best of our rifles'), on the magazine our ZB's, at the cocking handle our MP 44's, because this gun is cocked at the left. So the right hand stays on the grip while loading.
Aimed, gun and arms are laid on the line of our sights again, the eye as far behind as on the ZB."""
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
import borrow as B
import hand_fit as HF
import left_hand as LH
import numpy as np
import outline as O
import own_clips as OC
import shapes as SH
import type99 as M
import weapon_kit as wk

GAME, BASE = "#FPVZb26", "#FPVType99"
ORIG = config.UNPACKED_MODELS_DIR
CLIPS = HERE / "work" / "clips_t99"                                      # the ZB's finished clips, as they were when this gun was made
if not CLIPS.exists():
    CLIPS.mkdir(parents=True)
    for p in (config.BUILD_PACK_DIR / "Models").iterdir():
        if p.name.lower().startswith(GAME.lower()):
            shutil.copy2(p, CLIPS / p.name)
PULL = 10.0
F = np.eye(4)
SEED = os.environ.get("T99_SEED", "#FPVThom")                             # whose finished right hand the fit starts from: this grip hangs 25 mm lower than the ZB's


def seeded(src, out):
    """The clips with that hand on our grip, its index before our trigger; it stays there while loading."""
    N, N0 = B.hand(SEED, np.eye(4)), wk.pose_clip(GAME + "Idle1", 0, models_dir=src)[0]
    I = np.linalg.inv(N0["fpv_weapon"])
    C = {k.lower(): v @ I for k, v in N0.items()}
    up = lambda j: "bip01 r hand" if len(j) == 1 else "bip01 r finger" + (j[0] if j[1] in "10" else j[0] + "1")
    H, h, tip = N["bip01 r hand"], C["bip01 r hand"], N["bip01 r finger12"][3, :3] * 1e3
    o = {"off": (np.array([tip[0], M.Y(712) + 1, M.Z(537) + 1]) - tip + (H[3, :3] - h[3, :3]) * 1e3).tolist(), "h": LH.rot(H[:3, :3] @ h[:3, :3].T).tolist()}
    for j in LH.ALLJ:
        b = "bip01 r finger" + j
        o[j] = LH.rot((N[b] @ np.linalg.inv(N[up(j)]))[:3, :3] @ (C[b] @ np.linalg.inv(C[up(j)]))[:3, :3].T).tolist()
    out.mkdir(parents=True, exist_ok=True)
    (out / "hand.json").write_text(json.dumps(o))
    OC.make(out, GAME, {}, fingers=out / "hand.json", flip=F, grip=(0, M.Y(800) * 1e-3, -.010), firm=True, still=1.0, src=src)


_s = HERE / "work" / ("clips_t99_" + SEED.strip("#d_").replace("FPV", "").lower())
if not (_s / (GAME + "Reload.5DS")).exists():
    seeded(CLIPS, _s)
CLIPS = _s
config.UNPACKED_MODELS_DIR = CLIPS                                       # hand_fit reads the clips there
FJ, LJ = HERE / os.environ.get("T99_FJ", "fingers_t99.json"), HERE / "left_t99.json"
GLB = HERE / "work" / "t99.glb"
LO, HI = (-34.0, -140.0, -75.0), (34.0, 60.0, 130.0)
SKIP = ("trigger", "inner", "mag", "round", "handle", "slide", "ring", "wood_handle", "harm")


def ease(f, k):
    t = float(np.interp(f, *zip(*k)))
    return t * t * (3 - 2 * t)


@functools.lru_cache(None)
def spec():
    solids = HF.from_mesh(GLB, SKIP, LO, HI)
    p = np.array(O.smooth(M.GUARD, 1))
    g = np.gradient(p, axis=0)
    n = np.stack([-g[:, 1], g[:, 0]], -1) / np.linalg.norm(g, axis=1)[:, None]
    return HF.Spec(GAME, solids, np.array(SH.simp(O.soft(M.TRIG, .5, 2, 2), .2)), M.PIN, PULL, shot=0, half=3.4, flip=F, guard=(np.vstack([p + n * 1.2, (p - n * 1.2)[::-1]]), 6.6), touch_y=M.Y(712), thumb_x=-(M.WG + 6.5), wrap=M.WG, lo=LO, hi=HI, thumb_down=(.10, .55),
                   starts=((0, 0, 0), (0, -6, -4), (2, 4, -6), (0, -10, 2), (2, 6, 4), (-1, -4, -10)))


# ---- solids for the left hand
FLO, FHI = (-44.0, -30.0, 240.0), (44.0, 90.0, 440.0)
MLO, MHI = (-44.0, -30.0, 30.0), (44.0, 130.0, 300.0)


@functools.lru_cache(None)
def _mesh(lo, hi):
    return HF.from_mesh(GLB, SKIP + ("pin",), lo, hi)


def _in(lo, hi, q):
    return np.where(((q > np.array(lo) + 1) & (q < np.array(hi) - 2)).all(1), _mesh(lo, hi)(q), 12.0)


under = lambda q: _in(FLO, FHI, q)
gun = lambda q: np.minimum(_in(MLO, MHI, q), _in(FLO, FHI, q))
mag = lambda q: HF.plate(np.array(M.MAGP, float), q, -12.2, 12.2, 1.6)


def bar(q):
    """The cocking handle, drawn forward: an upright bar."""
    d = np.stack([np.hypot(q[:, 0] - M.KNOB[0], q[:, 2] - M.KNOB[2]) - 6.5, np.abs(q[:, 1] - M.KNOB[1]) - 26], -1)
    return np.minimum(d.max(1), 0) + np.linalg.norm(np.maximum(d, 0), axis=1)


HOLD_Z = 330.0


def sgn_z():
    """The way OC.turn has to go so that the MP 44's slanting row of fingers (index inside, little one outside and lower) stands upright."""
    return 1 if abs((np.array([-39.0, -31, 0]) @ OC.turn((0, 0, .5)))[0]) < 39 else -1


def scan(h, grid, cost):
    """The hand h moved to the cheapest of the places in grid (mm), then finer."""
    s = LH.skin(h)
    v = min(grid, key=lambda g: cost(s + np.array(g))[0])
    for step in (2.0, 1.0):
        v = min([tuple(np.array(v) + np.array((a, b, c)) * step) for a in range(-2, 3) for b in range(-2, 3) for c in range(-2, 3)], key=lambda g: cost(s + np.array(g))[0])
    return B.moved(h, B.shift(np.array(v) * 1e-3)), cost(s + np.array(v)), v


def left_hands(only=None):
    """only = ("mag",): the others stay as they are."""
    w, o = LH.skin_of()[1], {}
    R = {**B.RIFLES, "zb": (GAME, B.I4)}
    best = None
    for n in ("k98", "m1", "aris", "zb"):
        h = B.hand(*R[n])
        z0, y0 = h["bip01 l finger2"][3, 2] * 1e3, LH.skin(h)[:, 1].mean()
        for roll in (0, 10):
            q = B.moved(h, B.turn((0, 0, roll), (0, M.AX * 1e-3 - .015, .3)))
            r = scan(q, [(x, y - y0, HOLD_Z - z0) for x in range(-8, 9, 4) for y in range(-60, 30, 4)], lambda s: B.score(s, under, w))
            if best is None or r[1][0] < best[1][0]:
                best = (*r, n, roll)
        if only:
            break
    if not only:
        o["under"] = best
    a = np.mean([M.MR[4], M.MF[4]], 0)
    don, fr, yaw = os.environ.get("T99_MAG", "#FPVM1A1:8:15").split(":")      # a finished hand that closes round a box magazine (the ZB's only pushes at the side): all of ours were tried
    q = [wk.rel_pose(don + e, f, models_dir=config.BUILD_PACK_DIR / "Models")[0]["magazine"] for e, f in (("Reload", int(fr)), ("Idle1", 0))]
    h = B.moved(B.hand(don, B.I4, "Reload", int(fr)), np.linalg.inv(q[0]) @ q[1])
    h = B.moved(h, B.turn((0, float(yaw), 0), h["bip01 l finger2"][3, :3]))
    m = LH.skin(h).mean(0)

    def close_(s):
        r = B.score(s, lambda q: np.minimum(mag(q), gun(q)), w)
        return (r[0] + .6 * abs(r[3][4]), *r[1:])

    o["mag"] = scan(h, [(x - m[0], y - m[1], z - m[2]) for x in range(-54, 1, 6) for y in (125, 137, 150, 162, 175) for z in range(86, 200, 6)], close_)
    if only:
        return o
    h0 = B.hand("#FPVSturm", B.I4, "Reload", 51)
    T = [w == "bip01 l finger" + n for n in ("12", "22", "32")]

    def cost(s):
        e, g = bar(s), gun(s)
        t = [float(np.sort(e[k])[:8].mean()) for k in T]
        front = sum(max(0.0, M.KNOB[2] + 5 - s[k, 2].mean()) for k in T)
        deep = max(0, -min(e.min(), g.min()))
        return 2.0 * deep + sum(map(abs, t)) + .5 * front + .05 * abs(s[T[1], 1].mean() - M.KNOB[1]), round(float(deep), 1), 0.0, [round(v, 1) for v in t]

    for roll in (35, 50, 65):
        for yaw in (-15, 0, 15):
            h = B.moved(h0, B.turn((0, 0, sgn_z() * roll), h0["bip01 l finger1"][3, :3]) @ B.turn((0, yaw, 0), h0["bip01 l finger1"][3, :3]))
            t = LH.skin(h)[T[1]].mean(0)
            r = scan(h, [(M.KNOB[0] + x - t[0], M.KNOB[1] + y - t[1], M.KNOB[2] + z - t[2]) for x in (-10, -4, 2, 8) for y in (-8, 0, 8) for z in (6, 11, 16)], cost)
            if "cock" not in o or r[1][0] < o["cock"][1][0]:
                o["cock"] = (*r, roll, yaw)
    return o


# ---- the reload: the ZB's right hand cocked at frames 39 to 50, here the left one does it
BACK = [(46, 0), (47, .3), (48, .75), (49, 1), (50, .4), (51, 0)]
back = lambda ev, f: float(np.interp(f, *zip(*BACK))) * M.TRAVEL if ev == "Reload" else 0.0


def place(ev, f):
    m = np.eye(4)
    m[3, 2] = -back(ev, f) * 1e-3
    return m


def held():
    rest = wk.rel_pose(GAME + "Idle1", 0, models_dir=CLIPS)[0]["magazine"] @ F
    return LH.Held(GAME, str(CLIPS), F, rest, grips={"under": LH.Grip(under, gun), "mag": LH.Grip(mag, gun, moves=True), "cock": LH.Grip(bar, gun, place=place)}, holds={"Idle1": {"under": [0]}}, pin=True)


def weights(ev, f):
    if ev != "Reload":
        return {"under": 1.0}
    t0, t1, t2 = ease(f, [(0, 0), (7, 1)]), ease(f, [(34, 0), (43, 1)]), ease(f, [(50, 0), (55, 1)])
    return {"under": max(1 - t0, t2), "mag": t0 * (1 - t1), "cock": t1 * (1 - t2)}


BEND = np.array([-70.0, -20.0, 0.0])                                      # between two holds the hand swings out to the left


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


# ---- aiming
R0 = wk.rel_pose(GAME + "Idle1", 0, models_dir=CLIPS)[0]
REST = {k: np.array([[1.0, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [*R0[k][3, :3], 1]]) for k in ("gunlock", "gunlock01")}
norm = lambda a: a[:3, :3] / np.linalg.norm(a[:3, :3], axis=1)[:, None]
EYE_Z = -270.0                                                            # the eye on the gun when it is aimed (mm)
_n = {e: wk.rel_pose(GAME + e, 0, models_dir=CLIPS)[2] for e in ("Aim", "Daim")}
_a = np.array(wk.pose_clip(GAME + "Aim", _n["Aim"], models_dir=CLIPS)[0]["fpv_weapon"])
_d = np.array([0, 0, 1.0]) @ norm(_a)
LEVEL = np.cross(_d, [0, 0, 1.0])
LEVEL = LEVEL / max(np.linalg.norm(LEVEL), 1e-9) * np.arcsin(min(np.linalg.norm(LEVEL), 1.0))
if (_d @ OC.turn(LEVEL))[2] < (_d @ OC.turn(-LEVEL))[2]:
    LEVEL = -LEVEL
AIMED = -np.array([M.OFF(0), M.line(0), EYE_Z]) * 1e-3 @ norm(_a) @ OC.turn(LEVEL) - _a[3, :3]


def aimed(ev, f):
    t = min(max({"Aim": f / _n["Aim"], "AimShot": 1.0, "Daim": 1 - f / _n["Daim"]}.get(ev, 0.0), 0.0), 1.0)
    return t * t * (3 - 2 * t)


def tilt(ev, f):
    t = aimed(ev, f)
    return None if not t else (LEVEL * t, wk.pose_clip(GAME + ev, f, models_dir=CLIPS)[0]["fpv_weapon"][3, :3] + AIMED * t)


def tracks():
    t = {}
    for p in CLIPS.glob("*.5DS"):
        ev = p.name[len(GAME):-4]
        n = wk.rel_pose(GAME + ev, 0, models_dir=CLIPS)[2]
        for part in ("gunlock", "gunlock01"):
            t[ev, part, "pos"] = [(f, R0[part][3, :3] - [0, 0, back(ev, f) * 1e-3]) for f in range(n + 1)]
            t[ev, part, "rot"] = [(0, np.array(wk.quat(np.eye(3)), float))]
    return t


def make(out):
    m = moves()
    m.clear(("Reload",), grid=((-96, 24), (-72, 48), (-48, 48)), cache=HERE / "work" / "detours_t99.json", after=(LJ, HERE / "type99.py", __file__))
    pull = [(0, 1), (3, 1), (7, 0)]
    tmp = HERE / "work" / "made_t99"
    shutil.rmtree(tmp, ignore_errors=True)
    tmp.mkdir(parents=True)
    done = OC.make(tmp, GAME, {"cock": (0, M.PIN[1] * 1e-3, M.PIN[0] * 1e-3)}, pull=(PULL, 1.0, 1), squeeze={e: pull for e in ("Shot", "AimShot")}, left=m.left, left_bend=m.bend, fingers=FJ, flip=F,
                   grip=(0, M.Y(800) * 1e-3, -.010), firm=True, still=1.0, tracks=tracks(), shift=lambda ev, f: AIMED * aimed(ev, f), tilt=tilt, src=CLIPS)
    for f in tmp.iterdir():
        shutil.copy2(f, Path(out) / (BASE + f.name[len(GAME):]))
    return done


if __name__ == "__main__":
    if "both" in sys.argv or "mag" in sys.argv:
        o = left_hands(("mag",) if "mag" in sys.argv else None)
        for n, r in o.items():
            print(n, "in it: fingers %.1f, palm %.1f; tips %s" % r[1][1:4], "moved", np.round(r[2], 1), *r[3:], flush=True)
        LJ.write_text(json.dumps({**(json.loads(LJ.read_text()) if LJ.exists() else {}), **{n: {b: v.round(7).tolist() for b, v in r[0].items() if " l " in b} for n, r in o.items()}}))
    if "fit" in sys.argv:
        HF.fit(spec, FJ)
    if "make" in sys.argv:
        print(BASE, *make(config.BUILD_PACK_DIR / "Models"), "aimed: moved", (AIMED * 1e3).round(1), "turned", np.degrees(LEVEL).round(2))
