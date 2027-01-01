"""k98k_clips.py : hands and clips of k98k.py. k98k_clips.py left = left hand on the fore-end (left.json), fit = right hand on the wrist of the stock (fingers.json); both rifles share them.
make(OUT) writes our copy of the game's #FPVK98 clips (items 4 and 13).
Changed against the game's:
- both hands lie on our stock, which is half as wide again; the trigger turns about its pin and the finger goes with it;
- the bolt goes back 102 mm instead of 77 (a round is 80 mm long), the hand with it; sleeve, safety and cocking piece (`gunllock01`) slide back and no longer turn with the handle;
- the empty case comes out on the bolt's face; the clip lies in the magazine only while it is loaded, else inside the butt; the lower rounds stand in the magazine closer than in the clip (`ammo`), or the last would hang below the stock;
- aimed, the rifle lies lower (our sights are at the real height) and further forward."""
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
import hand_fit as HF
import k98k as M
import left_grip
import left_hand as LH
import numpy as np
import outline as O
import own_clips as OC
import shapes as SH
import weapon_kit as wk

BASE = "#FPVK98"
ORIG = config.UNPACKED_MODELS_DIR
PULL, AHEAD = 9.0, 100.0                                                  # degrees the trigger turns; mm the rifle lies further forward when aimed
PIN = M.A((648, 206))
F = np.eye(4)
GLB = HERE / "work" / "k98_k98.glb"
TRIG = [(640, 208), (651, 208), (647.4, 215), (641.6, 222.4), (639, 230), (638.8, 238), (640.6, 246), (644.4, 253.4), (646.6, 257.6), (643.6, 259), (639, 253.4), (635.6, 246), (634, 236), (634.4, 227), (637, 219)]
GUARD = [(600.5, 222), (603.5, 230), (604.6, 238), (605.6, 246), (609.5, 253), (616.5, 258.8), (627, 262.6), (642, 264.4), (658, 264), (671, 261), (681, 255.4), (688, 246), (691.4, 235), (693.6, 226), (697.6, 219)]
AWAY = {"shot": [(3, 0), (8, 1), (29, 1), (34, 0)], "aimshot": [(3, 0), (8, 1), (29, 1), (34, 0)], "oshot": [(3, 0), (8, 1), (29, 1), (34, 0)], "reload": [(0, 0), (5, 1), (84, 1), (90, 0)], "oreload": [(0, 0), (5, 1), (84, 1), (90, 0)]}     # the right hand is off the grip
HELD_ = {"shot": [(8, 0), (12, 1), (18, 1), (20, 0), (22, 0), (24, 1), (28, 1), (31, 0)], "reload": [(5, 0), (9, 1), (16, 1), (19, 0), (73, 0), (77, 1), (84, 1), (87, 0)]}      # it has the knob
HELD_.update(aimshot=HELD_["shot"], oshot=HELD_["shot"], oreload=HELD_["reload"])
CLIP_ = [(26, 0), (30, 1), (60, 1), (70, 0)]                             # it has the clip
GKNOB = np.array([29.7, 32.4, -200.6])                                   # the game's knob, closed (mm)
CLIPS_AT = np.array([0.0, -3.3, 2.0])                                    # our clip and rounds against the game's (mm)
IN_BUTT = np.array([0.0, -.030, -.440])
RAISE = 11.0
# on its way between grip and bolt the right hand goes round the stock, which is thicker than the game's: k98k_way.py works out the shortest clear way, {event: [(mm to the right, up, forward) for each frame]}
ROUND = json.loads((HERE / "way.json").read_text()) if (HERE / "way.json").exists() else {}


def ease(f, k):
    t = float(np.interp(f, *zip(*k)))
    return t * t * (3 - 2 * t)


LO, HI = (-30.0, -62.0, -390.0), (30.0, 78.0, -150.0)


@functools.lru_cache(None)
def spec():
    solids = HF.from_mesh(GLB, ("trigger", "inner", "case", "bullet", "case_stack", "bullet_stack", "clip", "handle", "disc", "screw"), LO, HI)
    p = np.array(O.smooth(GUARD, 1))
    g = np.gradient(p, axis=0)
    n = np.stack([-g[:, 1], g[:, 0]], -1) / np.linalg.norm(g, axis=1)[:, None]
    band = np.vstack([p + n * 1.35, (p - n * 1.35)[::-1]])
    trig = np.array(SH.simp(O.soft(TRIG, .5, 2, 2), .2))
    return HF.Spec(BASE, solids, trig, PIN, PULL, touch_y=M.YA(636, 236), thumb_x=-20.5, wrap=14.0, thumb_down=(.0, .60), half=3.7, flip=F, guard=(band, 5.8), lo=LO, hi=HI,
                   starts=((8, -4, 0), (8, -10, 2), (10, -14, 4), (6, -8, 6), (8, -12, -4), (12, -6, 4)))


# ---- left hand
FLO, FHI = (-34.0, -10.0, 20.0), (34.0, 86.0, 240.0)


@functools.lru_cache(None)
def fore_():
    return HF.from_mesh(GLB, ("inner", "case", "bullet", "case_stack", "bullet_stack", "clip", "disc", "screw"), FLO, FHI)


def fore(q):
    return fore_()(q)


HOLDS = json.loads((HERE / "holds.json").read_text()) if (HERE / "holds.json").exists() else {"fore": {}}


def held():
    rest = wk.rel_pose(BASE + "Idle1", 0, models_dir=ORIG)[0]["magazine"] @ F
    G = {k: {a: tuple(b) if isinstance(b, list) else b for a, b in v.items()} for k, v in HOLDS.items()}
    return LH.Held(BASE, str(ORIG), F, rest, grips={"fore": LH.Grip(fore, fore, **G["fore"])}, holds={"Idle1": {"fore": [0]}}, pin=True)


def weights(ev, f):
    if ev == "Disarm":
        return {"fore": ease(f, [(1, 1), (12, 0)])}
    if ev == "Arm":
        return {"fore": ease(f, [(38, 0), (54, 1)])}
    return {"fore": 1.0}


# ---- bolt, rounds, clip
REST = {k: np.array(v[3, :3]) for k, v in wk.rel_pose(BASE + "Idle1", 0, models_dir=ORIG)[0].items() if k in ("gunlock", "gunllock01", "nabojnice", "kulka", "ammo", "ramecek")}
GAME_TRAVEL = 77.0
ID = np.array(wk.quat(np.eye(3)), float)
IDLE_AT = {"ammo": REST["ammo"] + [0, RAISE * 1e-3, 0], "ramecek": IN_BUTT, "nabojnice": REST["nabojnice"], "kulka": REST["kulka"]}


def bolt_at(ev, f):
    """How far the game's bolt is back at that frame (m), and how far it is turned (radians)."""
    g = wk.rel_pose(BASE + ev, f, models_dir=ORIG)[0]["gunlock"]
    return float(REST["gunlock"][2] - g[3, 2]), float(np.arctan2(g[0, 1], g[0, 0]))


def tracks():
    t = {}
    for f5 in sorted(Path(ORIG).glob("*.5DS")):
        if not f5.name.lower().startswith(BASE.lower()):
            continue
        ev = f5.name[len(BASE):-4]
        k_, n = ev.lower(), wk.rel_pose(BASE + ev, 0, models_dir=ORIG)[2]
        moves = k_ in AWAY
        back = [bolt_at(ev, f)[0] * M.TRAVEL / GAME_TRAVEL if moves else 0.0 for f in range(n + 1)]
        t[ev, "gunlock", "pos"] = [(f, REST["gunlock"] - [0, 0, b]) for f, b in enumerate(back)]
        t[ev, "gunllock01", "pos"] = [(f, REST["gunllock01"] - [0, 0, b]) for f, b in enumerate(back)]
        t[ev, "gunllock01", "rot"] = [(0, ID), (n, ID)]
        if "reload" not in k_:
            t[ev, "ramecek", "pos"] = [(0, IDLE_AT["ramecek"]), (n, IDLE_AT["ramecek"])]
            t[ev, "ammo", "pos"] = [(0, IDLE_AT["ammo"]), (n, IDLE_AT["ammo"])]
        else:
            for part in ("ammo", "ramecek", "nabojnice", "kulka"):
                q = []
                for f in range(n + 1):
                    p = wk.rel_pose(BASE + ev, f, models_dir=ORIG)[0][part][3, :3].copy()
                    if part == "ramecek":
                        p = IN_BUTT if f < 28 or f > 72 else p
                    elif p[2] < -.40:
                        p = IN_BUTT
                    elif part == "ammo":                                        # pushed down, the rounds lie closer: the magazine is shallower than the clip is long
                        p = p + [0, RAISE * 1e-3 * (ease(f, [(45, 0), (55, 1)]) if f >= 28 else 1.0), 0]
                    q.append((f, p))
                t[ev, part, "pos"] = q
        if k_ in ("shot", "aimshot", "oshot"):
            up = np.array([0, M.AX - M.TOP, M.FACE + .6 - M.ZR]) * 1e-3          # from its place in the magazine to the chamber
            q = []
            for f in range(n + 1):
                p = wk.rel_pose(BASE + ev, f, models_dir=ORIG)[0]["nabojnice"][3, :3].copy()
                if 12 <= f <= 18:
                    p = REST["nabojnice"] + up - [0, 0, back[f]]
                elif 19 <= f <= 22:                                              # thrown out to the right, clear of the telescope
                    p = p + (np.array([.030, -.045, -.030]) if k_ == "oshot" else np.array([.012, -.010, -.030])) * (22.5 - f) / 3.5
                q.append((f, p))
            t[ev, "nabojnice", "pos"] = q
    return t


def free(ev, f):
    """(how far the right hand is off the grip, where it goes instead of where the game's goes)."""
    k = ev.lower()
    if k not in AWAY:
        return 0.0, np.zeros(3)
    b, a = bolt_at(ev, f)
    c, s = np.cos(a), np.sin(a)
    ax = np.array([0.0, M.AX])
    ours, theirs = np.array(M.KNOB[:2]) - ax, GKNOB[:2] - ax
    d = ours - theirs
    d = np.array([d[0] * c - d[1] * s, d[0] * s + d[1] * c])
    knob = np.array([d[0], d[1], M.KNOB[2] - GKNOB[2]]) * 1e-3 - [0, 0, b * (M.TRAVEL / GAME_TRAVEL - 1)]
    o = knob * ease(f, HELD_[k]) + np.array(HOLDS.get("knob", (0, 0, 0))) * 1e-3 * ease(f, HELD_[k])
    if "reload" in k:
        o = o + (CLIPS_AT + np.array(HOLDS.get("clip", (0, 0, 0)))) * 1e-3 * ease(f, CLIP_)
    t = max(ease(f, AWAY[k]), 1e-3)
    return t, o + (np.array(ROUND[k][f]) * 1e-3 / t if k in ROUND else 0.0)


def make(out):
    left = {}
    if (HERE / "left.json").exists():
        m = LH.Moves(held(), HERE / "left.json", weights)
        m.clear(("Arm", "Disarm", "Oaim", "ODaim"), cache=HERE / "work" / "detours.json", after=(HERE / "left.json", __file__))
        left = dict(left=m.left, left_bend=m.bend)
    eye = -np.array(wk.pose_clip(BASE + "AimShot", 0, models_dir=ORIG)[0]["fpv_weapon"])[3, :3]
    n = {e: wk.rel_pose(BASE + e, 0, models_dir=ORIG)[2] for e in ("Aim", "Daim")}

    def shift(ev, f):
        t = min(max({"Aim": f / n["Aim"], "AimShot": 1.0, "Daim": 1 - f / n["Daim"]}.get(ev, 0.0), 0.0), 1.0)
        return np.array([eye[0], eye[1] - M.SIGHT * 1e-3, AHEAD * 1e-3]) * t * t * (3 - 2 * t)

    pull = [(0, 1), (3, 1), (7, 0)]
    fj = HERE / "fingers.json"
    tmp = HERE / "work" / "made"
    shutil.rmtree(tmp, ignore_errors=True)
    tmp.mkdir(parents=True)
    done = OC.make(tmp, BASE, {"cock": (0, PIN[1] * 1e-3, PIN[0] * 1e-3)}, pull=(PULL, 1.0, 1), squeeze={e: pull for e in ("Shot", "AimShot", "OShot")}, fingers=fj if fj.exists() else None, flip=F, grip=(0, 0.0, -.290), firm=True, still=2.5,
                   free=free, tracks=tracks(), shift=shift, src=ORIG, **left)
    for f in tmp.iterdir():
        shutil.copy2(f, Path(out) / (BASE + f.name[len(BASE):]))
    left_grip.closed(out, BASE, HERE / "grip.json")
    return done


if __name__ == "__main__":
    if "left" in sys.argv:
        LH.fit(held, HERE / "left.json")
    if "fit" in sys.argv:
        HF.fit(spec, HERE / "fingers.json")
