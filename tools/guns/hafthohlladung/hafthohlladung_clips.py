"""hafthohlladung_clips.py OUT : the first-person animations of the Hafthohlladung, #FPVHafthohl..., from the game's own of the stick grenade (#FPVSTHgran...), which is held by a round handle too.
Drawn, held and put away: the game plays no more of a charge that is stuck on a vehicle. The moment it is placed it is gone from the hand and sits on the hull, as with the Clam.
Metres, the eye's axes: x right, y up, z ahead; rows are vectors. 25 frames a second."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path[:0] = [str(HERE), str(HERE.parent / "gammon82"), str(HERE.parent / "breda30"), str(HERE.parents[1])]
import config

config.setup_sys_path()
import gammon82_clips as GC  # the arm that follows a hand
import hafthohlladung_hands  # noqa: F401 (its folder for the hold; after the bomb's)
import breda30_hands as BH
import hd2_4ds as h4
import hd2_5ds as h5
import numpy as np
import own_clips as OC
import weapon_kit as wk

BASE, FROM = "#FPVHafthohl", "#FPVSTHgran"
EVENTS = {"Idle1": "Idle1", "Arm": "Arm", "Disarm": "Disarrm"}
SRC = config.UNPACKED_MODELS_DIR
HAND, FINGERS, _ = BH.load("handle")

# where the middle of the grip is while the player waits, which way the magnets point and how far the charge is turned about its handle
AT, AHEAD, ROLL = np.array([.160, -.182, .440]), np.array([-.22, .56, .80]), 20.0


def source(ev):
    n = wk.pose_clip(FROM + ev, 0, models_dir=SRC)[1]; return [{k.lower(): v for k, v in wk.pose_clip(FROM + ev, f, models_dir=SRC)[0].items()} for f in range(n + 1)]


def held():
    y = AHEAD / np.linalg.norm(AHEAD); x = np.cross(y, [0, 0, 1.0]); x /= np.linalg.norm(x); z = np.cross(x, y); a = np.radians(ROLL); o = np.eye(4); o[:3, :3] = [x * np.cos(a) + z * np.sin(a), y, z * np.cos(a) - x * np.sin(a)]; o[3, :3] = AT; return o


IDLE = source("Idle1")[0]["fpv_weapon"]                     # every frame is turned and shifted as the first one of the idle clip is
SHIFT = AT - IDLE[3, :3]


def write(out, ev):
    frames = source(EVENTS[ev]); m = h4.load(str(SRC / (FROM + EVENTS[ev] + ".4ds"))); raw = h5.load(str(SRC / (FROM + EVENTS[ev] + ".5DS")))["raw"][6:14]; fr = m["frames"]
    assert fr[-1]["name"] == "safe"; fr.pop(); low = [f["name"].lower() for f in fr]; K = {n: {"rot": [], "pos": []} for n in low}              # the stick grenade's screw cap goes
    for f, N in enumerate(frames):
        g = N["fpv_weapon"]; q = np.eye(4); q[:3, :3] = held()[:3, :3] @ IDLE[:3, :3].T @ g[:3, :3]; q[3, :3] = g[3, :3] + SHIFT; W = {**N, "fpv_weapon": q, **GC.arm(N, "r", HAND @ q, FINGERS)}
        for n, p in zip(low, fr):
            L = W[n] if not p["parent"] else W[n] @ np.linalg.inv(W[low[p["parent"] - 1]]); K[n]["rot"].append(wk.quat(L[:3, :3])); K[n]["pos"].append((f, tuple(map(float, L[3, :3]))))
    ob = []
    for n, p in zip(low, fr):
        k = {"rot": [(f, tuple(map(float, v))) for f, v in enumerate(OC.steady(K[n]["rot"]))], "pos": K[n]["pos"], **({"scale": [(0, (1.0, 1.0, 1.0))]} if n == "fpv_weapon" else {})}
        for t in k:
            if np.ptp(np.array([v for _, v in k[t]]), axis=0).max() < 1e-6: k[t] = k[t][:1]
        ob.append((p["name"], k)); p["pos"], p["rot"], p["scale"] = k["pos"][0][1], k["rot"][0][1], (1.0, 1.0, 1.0)
    (out / (BASE + ev + ".5DS")).write_bytes(OC.build(len(frames) - 1, ob, raw)); h4.save(m, str(out / (BASE + ev + ".4ds")))


if __name__ == "__main__":
    o = Path(sys.argv[1]); o.mkdir(parents=True, exist_ok=True)
    for e in EVENTS: write(o, e)
    print("CLIPS", *EVENTS)
