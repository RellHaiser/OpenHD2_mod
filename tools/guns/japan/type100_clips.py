"""type100_clips.py : hands and clips of type100.py, set #FPVT100, made from the game's Sten's (#FPVSten; the only gun with its magazine at the left).
    type100_clips.py fit = right hand on the wrist of the stock (fingers_t100.json, about 30 s; starts from our PPSh's finished hand), both = left hands (left_t100.json, a few seconds)
Left hand: at rest and aimed our Kar 98k's under the fore-end, in the reload our Sten Mk 2's on the magazine, both brought over whole (borrow.py).
Changed besides: the old magazine leaves its curved housing along its own arc and the new one comes in the same way; the cocking hand goes to our knob (53 mm further forward, further up); aimed, gun and arms lie AHEAD mm further forward; the trigger turns when a shot goes off."""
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
import borrow as B
import hand_fit as HF
import left_hand as LH
import numpy as np
import outline as O
import own_clips as OC
import shapes as SH
import type100 as M
import weapon_kit as wk

GAME, BASE = "#FPVSten", "#FPVT100"
ORIG = config.UNPACKED_MODELS_DIR
CLIPS = HERE / "work" / "clips_t100"
PULL, AHEAD = 12.0, 100.0
F = np.diag([-1.0, 1.0, -1.0, 1.0])                                     # the clip's gun axes -> ours
F[3, 0] = M.XC
FI = np.linalg.inv(F)
COCK = {"Reload": [(42, 0), (47, 1), (53, 1), (58, 0)], "Arm": [(32, 0), (38, 1), (45, 1), (49, 0)]}       # when the right hand is at the cocking handle
FJ, LJ, WAY = HERE / "fingers_t100.json", HERE / "left_t100.json", HERE / "way_t100.json"
AWAY = {k.lower(): v for k, v in COCK.items()}                          # for right_way.py
ROUND = json.loads(WAY.read_text()) if WAY.exists() else {}             # the right hand's way round the gun when it leaves the grip and comes back


def ease(f, k):
    """Between the frames k[i] the values v[i], softly."""
    t = float(np.interp(f, *zip(*k)))
    return t * t * (3 - 2 * t)


# ---- the source clips: the game's, with our PPSh's hand and the magazine led along its arc
def arc_way(r0):
    """tracks for the magazine: turned about the centre of its curve for the first 50 mm, then more and more the game's own flight. r0: its rest in the clip's gun axes."""
    tr, C = {}, np.array([M.XM, M.AX, M.ZM0 + M.RM_]) * 1e-3
    for p in sorted(Path(ORIG).glob("*.5DS")):
        if not p.name.lower().startswith(GAME.lower()):
            continue
        ev = p.name[len(GAME):-4]
        _, _, mx = wk.rel_pose(GAME + ev, 0, models_dir=ORIG)
        pos, rot = [], []
        for f in range(mx + 1):
            r, w, _ = wk.rel_pose(GAME + ev, f, models_dir=ORIG)
            if "magazine" not in r:
                break
            m = r["magazine"].copy()
            d = float((m[3, 0] - r0[3, 0]) * 1e3)                        # how far out it is: the clip's +x is our left
            a = np.eye(4)
            a[:3, :3] = OC.turn((0, max(0.0, d - 3) * 1e-3 / (M.RM_ * 1e-3), 0))
            if (np.array([M.XM - M.RM_, 0, M.ZM0 + M.RM_]) * 1e-3 - C)[None, :] @ a[:3, :3][:, 2] < (np.array([M.XM - M.RM_, 0, M.ZM0 + M.RM_]) * 1e-3 - C)[2]:
                a[:3, :3] = a[:3, :3].T                                  # outwards it also goes forward
            a[3, :3] = C - C @ a[:3, :3]
            own = r0 @ F @ a @ FI
            t = ease(np.linalg.norm(m[3, :3] - r0[3, :3]) * 1e3, [(0, 0), (55, 0), (150, 1), (9999, 1)])
            q0, q1 = np.array(wk.quat(own[:3, :3]), float), np.array(wk.quat(m[:3, :3]), float)
            q = q0 * (1 - t) + (q1 if q0 @ q1 >= 0 else -q1) * t
            R, g = OC.mat(q / np.linalg.norm(q)) @ w["fpv_weapon"][:3, :3], w["fpv_weapon"]
            pos.append((f, (np.r_[own[3, :3] * (1 - t) + m[3, :3] * t, 1.0] @ g)[:3]))
            rot.append(np.array(wk.quat(R), float))
        if pos:
            tr[ev, "magazine", "pos"], tr[ev, "magazine", "rot"] = pos, list(enumerate(OC.steady(rot)))
    return tr


def source():
    """The game's clips with the PPSh's finished right hand on our stock: the Sten's is turned for a tube. The fit starts from these."""
    if (CLIPS / (GAME + "Reload.5DS")).exists() and (CLIPS / "hand.json").stat().st_mtime > max(p.stat().st_mtime for p in (HERE / "type100.py", HERE / "type100_clips.py")):
        return
    N = B.hand("#FPVSpag", np.eye(4))
    N0 = wk.pose_clip(GAME + "Idle1", 0, models_dir=ORIG)[0]
    I = np.linalg.inv(N0["fpv_weapon"]) @ F
    C = {k.lower(): v @ I for k, v in N0.items()}
    up = lambda j: "bip01 r hand" if len(j) == 1 else "bip01 r finger" + (j[0] if j[1] in "10" else j[0] + "1")
    H, h, tip = N["bip01 r hand"], C["bip01 r hand"], N["bip01 r finger12"][3, :3]
    want = np.array([tip[0] * 1e3, TOUCH + 1, M.Z(791.4) + tip[2] * 1e3 - 77.9])                           # as far before the trigger as on the PPSh (its blade's front there: 77.9)
    o = {"off": (want - tip * 1e3 + (H[3, :3] - h[3, :3]) * 1e3).tolist(), "h": LH.rot(H[:3, :3] @ h[:3, :3].T).tolist()}
    for j in LH.ALLJ:
        b = "bip01 r finger" + j
        o[j] = LH.rot((N[b] @ np.linalg.inv(N[up(j)]))[:3, :3] @ (C[b] @ np.linalg.inv(C[up(j)]))[:3, :3].T).tolist()
    CLIPS.mkdir(parents=True, exist_ok=True)
    (CLIPS / "hand.json").write_text(json.dumps(o))
    OC.make(CLIPS, GAME, {}, fingers=CLIPS / "hand.json", flip=F, grip=GRIP, firm=True, free=lambda ev, f: (ease(f, COCK[ev]) if ev in COCK else 0.0, np.zeros(3)), tracks=arc_way(wk.rel_pose(GAME + "Idle1", 0, models_dir=ORIG)[0]["magazine"]), src=ORIG)


TOUCH = M.Y(131)                                                        # the finger's height on the trigger
GRIP = (0, M.Y(110) * 1e-3, M.Z(880) * 1e-3)
LO, HI = (-30.0, -84.0, -200.0), (30.0, 76.0, -40.0)


@functools.lru_cache(None)
def spec():
    source()
    config.UNPACKED_MODELS_DIR = CLIPS                                  # hand_fit reads the clips there
    solids = HF.from_mesh(HERE / "work" / "t100.glb", ("trigger", "inner", "mag", "round", "bolt", "handle", "swivel", "ring", "safety"), LO, HI)
    p = np.array(O.smooth(M.GUARD, 1))
    g = np.gradient(p, axis=0)
    n = np.stack([-g[:, 1], g[:, 0]], -1) / np.linalg.norm(g, axis=1)[:, None]
    band = np.vstack([p + n * 1.1, (p - n * 1.1)[::-1]])
    return HF.Spec(GAME, solids, np.array(SH.simp(O.soft(M.TRIG, .5, 2, 2), .2)), M.PIN, PULL, half=3.4, flip=F, touch_y=TOUCH, thumb_x=-19.0, wrap=12.0, guard=(band, 6.8), lo=LO, hi=HI, thumb_down=(.0, .60),
                   starts=((0, 0, 0), (0, -6, -4), (2, 4, -8), (0, -10, 2), (2, 6, 4), (-1, -4, -10)))


# ---- left hand: solids by formula
rbox = lambda q, c, h, r: (lambda d: np.minimum(d.max(1), 0) + np.linalg.norm(np.maximum(d, 0), axis=1) - r)(np.abs(q - np.array(c)) - np.array(h) + r)
CZ = M.ZM0 + M.RM_


def mag(q):
    """The curved magazine in its place: a box along the arc."""
    v = np.stack([M.XM - q[:, 0], CZ - q[:, 2]], -1)
    a0, a1 = np.radians(M.TH0), np.radians(M.TH1)
    along = np.arctan2(v[:, 0], v[:, 1])
    return rbox(np.stack([np.hypot(*v.T) - M.RM_, q[:, 1] - M.AX, (along - (a0 + a1) / 2) * M.RM_], -1), (0, 0, 0), (M.MD + .2, M.MH + .2, (a1 - a0) / 2 * M.RM_), 1.6)


@functools.lru_cache(None)
def fore_():
    return HF.from_mesh(HERE / "work" / "t100.glb", ("mag", "round", "bolt", "handle", "inner", "ring", "trigger"), (-46., -30., -10.), (46., 104., 190.))


def handle(q, sweep=True):
    """The cocking knob and the way it goes when the gun fires."""
    a = np.radians(M.UP)
    u, v = np.array([np.sin(a), np.cos(a)]), q[:, :2] - [0, M.AX]
    return np.stack([np.abs(v @ [u[1], -u[0]]) - 7, np.abs(v @ u - 26) - 12, np.abs(q[:, 2] - (M.HAND_Z + M.TRAVEL / 2)) - M.TRAVEL / 2 - 7], -1).max(1)


def fore(q):
    lo, hi = np.array((-45., -29., -9.)), np.array((45., 102., 188.))
    return np.minimum(np.where(((q > lo) & (q < hi)).all(1), fore_()(q), 12.0), handle(q))


def gun(q):
    """What stays when the magazine moves: housing with its lip, sleeve, wood, jacket."""
    zc = M.zmid(-38)
    return np.minimum.reduce([rbox(q, (-38, M.AX, zc), (23, 13.8, 20.5), 1), rbox(q, (-56, M.AX, M.zmid(-56)), (2.6, 16.2, 21.2), 1), rbox(q, (-36, M.AX, zc - 25), (15, 7, 7), 1), np.hypot(q[:, 0], q[:, 1] - M.AX) - 17.6,
                              rbox(q, (0, M.Y(77), M.Z(560)), (20.4, 17, 155), 6)])


HOLD_Z, HOLD_A = 76.0, 28.0                                            # where the fore-end is held (root of the middle finger), how far round the magazine


def left_hands():
    """Both finished hands in our axes: {name: (all left bones, depth and gaps)}."""
    k = B.moved(B.hand("#FPVK98", np.eye(4)), B.turn((0, 0, 6), (0, M.AX * 1e-3 - .02, .08)))
    st = np.eye(4) * [-1, 1, -1, 1]
    st[3, 0] = -.0035
    s = B.hand("#FPVSten", st)
    x = float(s["bip01 l finger2"][3, 0])
    X, Z_ = M.arc(M.RM_, HOLD_A)
    s = B.moved(s, B.shift((-x, (M.AX - 49.3) * 1e-3, -.1273)) @ B.turn((0, sgn_y() * HOLD_A, 0), (0, 0, 0)) @ B.shift((X * 1e-3, 0, Z_ * 1e-3)))
    o = {}
    for n, h, f, G in (("fore", k, fore, [(x_, y_, z_) for x_ in range(-4, 5, 2) for y_ in range(-16, 5, 2) for z_ in range(-4, 5, 4)]), ("mag", s, lambda q: np.minimum(mag(q), gun(q)), [(x_, y_, z_) for x_ in (-4, -2, 0, 2, 4) for y_ in (-4, -2, 0, 2, 4) for z_ in (-4, -2, 0, 2, 4)])):
        q = LH.skin(h) + ([0, 0, HOLD_Z - h["bip01 l finger2"][3, 2] * 1e3] if n == "fore" else 0)
        c, v = min(((B.score(q + np.array(g), f), g) for g in G), key=lambda t: t[0][0])
        c, v = min(((B.score(q + np.array(v) + np.array(g) * .5, f), tuple(np.array(v) + np.array(g) * .5)) for g in [(a, b_, d) for a in range(-2, 3) for b_ in range(-2, 3) for d in range(-1, 2)]), key=lambda t: t[0][0])
        o[n] = B.moved(h, B.shift((np.array(v) + ([0, 0, HOLD_Z - h["bip01 l finger2"][3, 2] * 1e3] if n == "fore" else 0)) * 1e-3)), c
    return o


def sgn_y():
    """The way OC.turn has to go so that the Sten's magazine (to -x) points forward."""
    return 1 if (np.array([-1.0, 0, 0]) @ OC.turn((0, .1, 0)))[2] > 0 else -1


def held():
    source()
    rest = wk.rel_pose(GAME + "Idle1", 0, models_dir=CLIPS)[0]["magazine"] @ F
    return LH.Held(GAME, str(CLIPS), F, rest, grips={"mag": LH.Grip(mag, gun, moves=True), "fore": LH.Grip(fore, gun)}, holds={"Idle1": {"fore": [0]}, "Reload": {"mag": [12]}}, pin=True)


def weights(ev, f):
    if ev == "Reload":
        return {"fore": max(ease(f, [(0, 1), (10, 0)]), ease(f, [(44, 0), (60, 1)])), "mag": min(ease(f, [(0, 0), (10, 1)]), ease(f, [(44, 1), (60, 0)]))}
    return {"fore": 1.0}


class Way(LH.Moves):
    """The way between two holds bends down and to the left, round housing and stock, instead of straight through them."""
    def left(s, ev, f, turned):
        w = weights(ev, f)
        t = 4 * w["fore"] * (1 - w["fore"])
        return super().left(ev, f, turned) + t * np.array(BEND.get(ev, (0, 0, 0))) * 1e-3 @ s.I


BEND = {"Reload": (-25, -62, 0)}


def moves():
    """LH.Moves with the borrowed hands instead of fits."""
    L = {k: {b: np.array(v) for b, v in h.items()} for k, h in json.loads(LJ.read_text()).items()}
    m = Way(held(), LJ_DUMMY(), weights)
    m.T = {g: (h["bip01 l hand"], {j: (h["bip01 l finger" + j] @ np.linalg.inv(h["bip01 l " + LH.UP(j)]))[:3, :3] for j in LH.ALLJ}) for g, h in L.items()}
    return m


def LJ_DUMMY():
    p = HERE / "work" / "left_none.json"
    p.write_text("{}")
    return p


def make(out):
    m = moves()
    m.clear(("Reload",), cache=HERE / "work" / "detours_t100.json", after=(LJ, HERE / "type100.py", __file__))
    a = np.radians(M.UP)
    knob = (np.array([27.5 * np.sin(a), M.AX + 27.5 * np.cos(a), M.HAND_Z, 1000.0]) * 1e-3 @ FI)[:3]
    go = knob - np.array([-34.8, 54.8, 26.9]) * 1e-3                    # from the game's knob to ours, both with the bolt at the rear

    def shift(ev, f):
        t = {"Aim": f / 10, "AimShot": 1.0, "AimShtl": 1.0, "Daim": 1 - f / 10}.get(ev, 0.0)
        t = min(max(t, 0.0), 1.0)
        return np.array([0, 0, AHEAD * 1e-3 * t * t * (3 - 2 * t)])

    def free(ev, f):
        t = ease(f, COCK[ev]) if ev in COCK else 0.0
        k = ROUND.get(ev.lower())
        return t, go + (np.array(k[f]) * 1e-3 / t @ FI[:3, :3] if k and t > 1e-6 else 0)

    pull = [(0, 1), (3, 1), (7, 0)]
    tmp = HERE / "work" / "made_t100"
    tmp.mkdir(exist_ok=True)
    done = OC.make(tmp, GAME, {"cock": (M.XC, M.PIN[1] * 1e-3, -M.PIN[0] * 1e-3)}, pull=(PULL, 1.0, -1), squeeze={e: pull for e in ("Shot", "ShotLST", "AimShot", "AimShtl")}, left=m.left, left_bend=m.bend, fingers=FJ, flip=F,
                   grip=GRIP, firm=True, free=free, shift=shift, src=CLIPS)
    for f in tmp.iterdir():
        if f.name.lower().startswith(GAME.lower()):
            shutil.copy2(f, Path(out) / (BASE + f.name[len(GAME):]))
    return done


if __name__ == "__main__":
    if "both" in sys.argv:
        o = left_hands()
        for n, (h, c) in o.items():
            print(n, "in it: fingers %.1f, palm %.1f; tips (index to little, thumb) %s" % (c[1], c[2], c[3]))
        LJ.write_text(json.dumps({n: {b: v.round(7).tolist() for b, v in h.items() if " l " in b} for n, (h, _) in o.items()}))
    if "fit" in sys.argv:
        HF.fit(spec, FJ)
    if "way" in sys.argv:
        import right_way
        right_way.find("type100_clips", ("Reload", "Arm"), WAY, HERE / "work" / "noway_t100")
    if "make" in sys.argv:
        print(BASE, *make(config.BUILD_PACK_DIR / "Models"))
