"""beretta_clips.py : hands and clips of beretta.py, set #FPVBer38, made from the game's PPSh's (#FPVSpag: a rifle's stock, the magazine below, cocked with the right hand).
    beretta_clips.py left | fit [me|k,dx,dy,dz,straighter ...] | way | make      left hands (left.json), right hand (fingers.json, started from our PPSh's), the right hand's way (way.json), clips into the pack
Left hand: at rest and aimed our M1 Carbine's under the fore-end, just before the magazine, in the reload our Thompson's on the magazine, both brought over whole (borrow.py).
Changed besides: a part more, `gunlock01` = cocking handle with its cover: it stands still when the gun fires, comes back with the bolt when it is cocked and runs forward again by itself; the bolt goes 87 mm (the game's 63);
the cocking hand goes to our knob; aimed, gun and arms lie AHEAD mm further forward; the trigger turns when a shot goes off."""
import functools
import json
import os
import shutil
import sys
from concurrent.futures import ProcessPoolExecutor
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
import beretta as M
import borrow as B
import hand_fit as HF
import hands as HD
import hd2_4ds as h4
import left_grip
import left_hand as LH
import numpy as np
import outline as O
import own_clips as OC
import shapes as SH
import weapon_kit as wk

GAME = BASE = "#FPVSpag"
NAME = "#FPVBer38"
STOCK = config.UNPACKED_MODELS_DIR
ORIG = HERE / "work" / "clips"                                                                    # the game's clips with our additional part
F = FI = np.eye(4)
GLB = HERE / "work" / "b38.glb"
PULL, AHEAD = 11.0, M.AHEAD
PIN = M.PIN
FILE = lambda n: HERE / (n + ".json")
load = lambda n, d: json.loads(FILE(n).read_text()) if FILE(n).exists() else d
AWAY = {"reload": [(47, 0), (50, 1), (61, 1), (65, 0)], "arm": [(41, 0), (44, 1), (56, 1), (60, 0)]}  # the right hand is off the grip
KNOB_ = {"reload": [(48, 0), (51, 1), (60, 1), (63, 0)], "arm": [(42, 0), (45, 1), (54, 1), (58, 0)]}  # it has the knob
SHOTS = ("shot", "shotlst", "aimshot", "aimslst")
ROUND = load("way", {})


def ease(f, k):
    t = float(np.interp(f, *zip(*k)))
    return t * t * (3 - 2 * t)


def donor():
    """work/clips: every clip gets the frame gunlock01, a copy of gunlock."""
    ORIG.mkdir(parents=True, exist_ok=True)
    for f in sorted(Path(STOCK).glob("*")):
        if f.name.lower().startswith(GAME.lower()):
            if f.suffix.lower() != ".4ds":
                shutil.copyfile(f, ORIG / f.name)
                continue
            m = h4.load(str(f))
            q = next(q for q in m["frames"] if q["name"].lower() == "gunlock")
            m["frames"].append({**q, "name": "gunlock01"})
            h4.save(m, str(ORIG / f.name))


if not (ORIG / (GAME + "Shot.5DS")).exists():
    donor()
config.UNPACKED_MODELS_DIR = ORIG                                                                 # hand_fit reads the clips there

# ---- right hand
SKIP = ("inner", "mag", "round", "bolt", "handle", "ring", "pin", "spring", "safety")
LO, HI = (-30.0, -96.0, -110.0), (30.0, 66.0, 116.0)
TOUCH = M.Y(196, 976)


@functools.lru_cache(None)
def spec():
    solids = HF.from_mesh(GLB, SKIP + ("trigger",), LO, HI)
    p = np.array(O.smooth(M.GUARD, 1))
    g = np.gradient(p, axis=0)
    n = np.stack([-g[:, 1], g[:, 0]], -1) / np.linalg.norm(g, axis=1)[:, None]
    band = np.vstack([p + n * 1.0, (p - n * 1.0)[::-1]])
    return HF.Spec(BASE, solids, np.array(SH.simp(O.soft(M.TRIG, .5, 2, 2), .2)), PIN, PULL, half=3.3, flip=F, touch_y=TOUCH, thumb_x=-18.5, wrap=13.0, guard=(band, 6.6), lo=LO, hi=HI, thumb_down=(.0, .60), starts=((0, 0, 0),))


HF.ALL[0] = ("off", (6.0, 8.0, 10.0)); HF.ALL[1] = ("h", (.14, .22, .22))


class Fit(HF.Fit):
    """The fingertip on the trigger counts more: else the finger stays beside it, for the wrist of a rifle's stock is thick."""
    def residual(s, x, detail=False):
        r = super().residual(x, detail)
        r, info = r if detail else (r, None)
        o, e = s.split(x), []
        a = {k: v for k, v in o.items() if k not in ("off", "s11", "s12")}
        for h, t in zip(s.H, (a, {**a, "11": o["s11"], "12": o["s12"]})):
            q = h.samples(h.pose(o["off"], t))[h.m["finger12"]].mean(0)
            e += [(q[0] - 1.0) * .7, (q[1] - s.S.touch_y) * .5]
        r = np.concatenate([r, e])
        return (r, info) if detail else r


def one(q):
    path, src, d, st = q
    j = json.loads(Path(src).read_text())
    f = Fit(spec(), np.load(path), (0, 0, 0))
    x = np.zeros(len(f.sig))
    for i, (k, _) in enumerate(f.keys):
        if k in j: x[3 * i:3 * i + 3] = j[k]
        if k == "off": x[3 * i:3 * i + 3] += d
        if k in ("11", "s11"): x[3 * i + 1] -= st
        if k in ("12", "s12"): x[3 * i + 1] -= st * .5
    f.x0 = x[f.free]
    r0 = f.residual(f.x0)
    s, o, info = f.run(26)
    return s, o, info, "%s %s (began at %.0f)" % (d, st, r0 @ r0)


def fit(args):
    S = spec()
    ax = [np.arange(S.lo[i], S.hi[i] + .1) for i in range(3)]
    g = np.stack(np.meshgrid(*ax, indexing="ij"), -1).reshape(-1, 3)
    path = HERE / "work" / "field.npy"
    P = GUN("ppsh41") / "fingers.json"
    A = [a.split(",") for a in args]
    Q = [(path, FILE("fingers") if a[0] == "me" else P, tuple(float(v) for v in a[1:4]) or (0, 0, 0), float(a[4]) if len(a) > 4 else 0.0) for a in A] or [(path, P, d, st) for d, st in (((0, -8, 0), 0), ((0, -12, 0), .1), ((0, -14, -5), .2), ((1, -10, 6), 0), ((-1, -12, -10), .3), ((2, -16, 2), .1))]
    with ProcessPoolExecutor(6) as ex:
        if not path.exists() or path.stat().st_mtime < GLB.stat().st_mtime:
            np.save(path, np.concatenate(list(ex.map(HF._field, [(spec, c, False) for c in np.array_split(g, 72)]))).reshape([len(a) for a in ax]))
        T = sorted(ex.map(one, Q), key=lambda r: r[0])
    for r in T[:3]:
        print("%.0f from %s  moved %s\n   %s" % (r[0], r[3], np.round(r[1]["off"], 1).tolist(), str(r[2][0])[:420]))
    old = 1e9
    if FILE("fingers").exists():
        j = load("fingers", {})
        f = Fit(S, np.load(path), (0, 0, 0))
        r = f.residual(np.array([v for k, _ in f.keys for v in j.get(k, (0, 0, 0))])[f.free])
        old = float(r @ r)
    print("the one there: %.0f" % old)
    if T[0][0] < old:
        FILE("fingers").write_text(json.dumps(T[0][1], indent=1))
        print("written")


# ---- left hand
rbox = lambda q, c, h, r: (lambda d: np.minimum(d.max(1), 0) + np.linalg.norm(np.maximum(d, 0), axis=1) - r)(np.abs(q - np.array(c)) - np.array(h) + r)
FLO, FHI = np.array((-36.0, -40.0, 250.0)), np.array((36.0, 66.0, 450.0))


def mag(q):
    s = q.copy()
    s[:, 2] -= np.interp(q[:, 1], [M.MY1, M.MY0], [M.MZ(M.MY1), M.MZ(M.MY0)])
    return rbox(s, (0, (M.MY0 + M.MY1) / 2, 0), (M.MW + .2, (M.MY0 - M.MY1) / 2 + 1, M.MD + .2), 1.8)


@functools.lru_cache(None)
def fore_():
    return HF.from_mesh(GLB, ("inner", "mag", "round", "bolt", "handle", "spring", "barrel"), tuple(FLO), tuple(FHI))


def gun(q):
    """What stays when the magazine moves; far from it a box round the fore-end."""
    i = ((q > FLO + 1) & (q < FHI - 1)).all(1)
    o = np.maximum(rbox(q, (0, (FLO[1] + FHI[1]) / 2, (FLO[2] + FHI[2]) / 2), (FHI - FLO) / 2, 1), 3.0)
    if i.any():
        o[i] = fore_()(q[i])
    return o


fore = lambda q: np.minimum(gun(q), mag(q))
HOLD_Z, HOLD_Y = 376.0, -86.0                                                                     # where the fore-end is held (root of the middle finger), how far down the magazine


FORE = B.RIFLES["m1"]                                                                              # whose hand holds the fore-end: the M1 Carbine's; all others put their palm into the magazine


def left_hands(names=("fore", "mag")):
    """Both finished hands in our axes: {name: (all left bones, depth and gaps)}."""
    T = np.eye(4)
    T[3, 0] = .0015
    k, o = B.hand(*FORE), {}
    t = B.hand("#FPVThom", T, ev="Rel", f=44)
    s = LH.skin(k) + [0, 0, HOLD_Z - k["bip01 l finger2"][3, 2] * 1e3]
    for n, h, f in (("fore", k, fore), ("mag", t, lambda q: np.minimum(mag(q), gun(q)))):
        if n not in names:
            continue
        g = h["bip01 l finger2"][3, :3] * 1e3
        to = np.array([0, 0, HOLD_Z - g[2]]) if n == "fore" else np.array([0, HOLD_Y - g[1], M.MZ(HOLD_Y) - THZ])
        best = None
        for r in (-12, -6, 0, 6, 12):
            m = B.moved(h, B.turn((0, 0, r) if n == "fore" else (0, r * 1.5, 0), (0, M.AX * 1e-3 - .02, .3) if n == "fore" else (0, g[1] * 1e-3, THZ * 1e-3)))
            s = LH.skin(m) + to
            G = [(x, y, z) for x in range(-8, 9, 4) for y in (range(-28, 29, 4) if n == "fore" else (-8, 0, 8)) for z in ((-6, 0, 6) if n == "fore" else range(-24, 25, 4))]
            c, v = min(((B.score(s + np.array(q), f), q) for q in G), key=lambda e: e[0][0])
            for st in (2, 1):
                c, v = min(((B.score(s + np.array(v) + np.array(q) * st, f), tuple(np.array(v) + np.array(q) * st)) for q in [(a, b, d) for a in (-1, 0, 1) for b in (-1, 0, 1) for d in (-1, 0, 1)]), key=lambda e: e[0][0])
            if best is None or c[0] < best[0][0]:
                best = (c, r, B.moved(m, B.shift((to + np.array(v)) * 1e-3)), v)
        o[n] = best
    return o


THZ = 175.0                                                                                       # set by thz(): the middle of the Thompson's magazine


def thz():
    os.environ.setdefault("TH_VARIANT", "m1a1")
    sys.path.insert(0, str(GUN("thompson")))
    import thompson as T
    return (T.Z(748) + T.Z(838)) / 2


def held():
    rest = wk.rel_pose(BASE + "Idle1", 0, models_dir=ORIG)[0]["magazine"] @ F
    return LH.Held(BASE, str(ORIG), F, rest, grips={"mag": LH.Grip(mag, gun, moves=True), "fore": LH.Grip(fore, gun)}, holds={"Idle1": {"fore": [0]}, "Reload": {"mag": [8]}}, pin=True)


def weights(ev, f):
    if ev == "Reload":
        return {"fore": max(ease(f, [(0, 1), (9, 0)]), ease(f, [(42, 0), (53, 1)])), "mag": min(ease(f, [(0, 0), (9, 1)]), ease(f, [(42, 1), (53, 0)]))}
    if ev == "Arm":
        return {"fore": ease(f, [(24, 0), (42, 1)])}
    if ev.startswith("Disarm"):
        return {"fore": ease(f, [(1, 1), (10, 0)])}
    return {"fore": 1.0}


class Way(LH.Moves):
    """The way between fore-end and magazine bends down and to the left."""
    def left(s, ev, f, turned):
        w = weights(ev, f)
        t = 4 * w["fore"] * (1 - w["fore"]) if ev == "Reload" else 0.0
        return super().left(ev, f, turned) + t * np.array((-22, -40, 0)) * 1e-3 @ s.I


def moves():
    """LH.Moves with the borrowed hands instead of fits."""
    L = {k: {b: np.array(v) for b, v in h.items()} for k, h in load("left", {}).items()}
    p = HERE / "work" / "left_none.json"
    p.write_text("{}")
    m = Way(held(), p, weights)
    m.T = {g: (h["bip01 l hand"], {j: (h["bip01 l finger" + j] @ np.linalg.inv(h["bip01 l " + LH.UP(j)]))[:3, :3] for j in LH.ALLJ}) for g, h in L.items()}
    return m


# ---- moving parts
_r = wk.rel_pose(BASE + "Idle1", 0, models_dir=ORIG)[0]
R0, GT = _r["gunlock"][3, :3].copy(), 63.3                                                        # the game's bolt at the rear, its way forward (mm)


@functools.lru_cache(None)
def bolt_at(ev, f):
    """0 at the rear, 1 forward."""
    return float(np.clip((wk.rel_pose(BASE + ev, f, models_dir=ORIG)[0]["gunlock"][3, 2] - R0[2]) * 1e3 / GT, 0, 1))


@functools.lru_cache(None)
def slide_at(ev, f):
    """0 forward, 1 pulled back: with the bolt while the hand has it, then three frames to run forward."""
    k = ev.lower()
    if k not in KNOB_:
        return 0.0
    a = KNOB_[k][1][0]
    end = next(i for i in range(a, 99) if bolt_at(ev, i) < .02)
    return 0.0 if f < a else 1 - bolt_at(ev, f) if f <= end + 2 else float(np.clip(1 - (f - end - 2) / 3, 0, 1))


def events():
    for f5 in sorted(ORIG.glob("*.5DS")):
        ev = f5.name[len(BASE):-4]
        yield ev, wk.rel_pose(BASE + ev, 0, models_dir=ORIG)[2]


def tracks():
    t = {}
    for ev, n in events():
        fr = range(n + 1)
        t[ev, "gunlock", "pos"] = [(f, R0 + [0, 0, bolt_at(ev, f) * M.TRAVEL * 1e-3]) for f in fr]
        t[ev, "gunlock01", "pos"] = [(f, R0 - [0, 0, slide_at(ev, f) * M.TRAVEL * 1e-3]) for f in fr]
    return t


@functools.lru_cache(None)
def to_knob(ev):
    """For each frame: how the game's hand must move (mm) for its nearest skin to lie on our knob."""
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
        I = np.linalg.inv(N["fpv_weapon"])
        q = {a.lower(): N[a] @ I for a in N}
        A = np.array([np.eye(4)] + [inv[i] @ q[a] for i, a in enumerate(low)])
        s = np.einsum("ni,nij->nj", P, A[j] * (1 - wt)[:, None, None] + A[np.r_[0, par][j]] * wt[:, None, None])[:, :3] * 1e3
        g = np.array([GK[0], GK[1], GK[2] + bolt_at(ev, f) * GT])                                 # skin that lies nearest the game's knob goes to ours
        k = np.array([M.KNOB[0], M.KNOB[1], M.KNOB[2] - slide_at(ev, f) * M.TRAVEL])
        i = np.argsort(np.linalg.norm(s - g, axis=1))[:25]
        d = k - s[i]
        m = d.mean(0)
        o.append(m * max(0.0, 1 - 9.0 / max(np.linalg.norm(m), 1e-6)))
    o = np.array(o)
    return np.array([o[max(0, i - 1):i + 2].mean(0) if np.any(o[i]) else o[i] for i in range(len(o))])


GK = np.array([40.0, 46.0, 97.5])                                                                 # the game's knob, bolt at the rear (mm)


def free(ev, f):
    k = ev.lower()
    if k not in AWAY:
        return 0.0, np.zeros(3)
    t = max(ease(f, AWAY[k]), 1e-3)
    o = to_knob(ev)[f] * ease(f, KNOB_[k])
    if k in ROUND:
        o = o + np.array(ROUND[k][f]) / t
    return t, o * 1e-3


def shift(ev, f):
    t = {"Aim": f / 10, "AimShot": 1.0, "AimSlst": 1.0, "Daim": 1 - f / 10}.get(ev, 0.0)
    t = min(max(t, 0.0), 1.0)
    return np.array([0, 0, AHEAD * 1e-3 * t * t * (3 - 2 * t)])


def make(out):
    m = moves()
    m.clear(("Arm", "Disarm", "DisarmLST", "Reload"), cache=HERE / "work" / "detours.json", after=(FILE("left"), HERE / "beretta.py", __file__))
    pull = [(0, 1), (3, 1), (7, 0)]
    raw = Path(out).name.startswith("noway")                                                      # for right_way.py: under the game's name
    tmp = HERE / "work" / ("made_raw" if raw else "made")
    shutil.rmtree(tmp, ignore_errors=True)
    tmp.mkdir(parents=True)
    done = OC.make(tmp, BASE, {"cock": (0, PIN[1] * 1e-3, PIN[0] * 1e-3)}, pull=(PULL, 1.0, 1), squeeze={e: pull for e in ("Shot", "ShotLST", "AimShot", "AimSlst")}, left=m.left, left_bend=m.bend, fingers=FILE("fingers"), flip=F,
                   grip=(0, .004, -.012), firm=True, free=free, tracks=tracks(), shift=shift, src=ORIG)
    for f in tmp.iterdir():
        shutil.copyfile(f, Path(out) / ((BASE if raw else NAME) + f.name[len(BASE):]))
    if not raw:
        left_grip.closed(out, NAME, FILE("grip"))                                                 # the left hand closed round the fore-end
    return done


if __name__ == "__main__":
    if "donor" in sys.argv:
        donor()
    if "left" in sys.argv:
        THZ = thz()
        o = left_hands()
        for n, (c, r, h, v) in o.items():
            print(n, "turned %d, moved %s: in it fingers %.1f, palm %.1f; tips (index to little, thumb) %s" % (r, v, c[1], c[2], c[3]))
        FILE("left").write_text(json.dumps({n: {b: v.round(7).tolist() for b, v in h.items() if " l " in b} for n, (_, _, h, _) in o.items()}))
    if "fit" in sys.argv:
        fit([a for a in sys.argv[1:] if "," in a])
    if "way" in sys.argv:
        import right_way
        right_way.find("beretta_clips", ("Reload", "Arm"), FILE("way"), HERE / "work" / "noway")
    if "make" in sys.argv:
        print(NAME, *make(config.BUILD_PACK_DIR / "Models"))
