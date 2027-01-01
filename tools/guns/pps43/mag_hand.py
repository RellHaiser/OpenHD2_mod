"""mag_hand.py : the left hand on the magazine through the whole reload of our PPS-43, #FPVPps43Reload, and the new magazine all the way in.

The game's magazine stops 4 mm short of its seat. There our hand touched the well, left_hand.Moves.clear led it 26 mm aside, and it stayed there beside an open hand until the clip ended (found by play, 2026-12-31). Here the
magazine reaches its seat (SEATED: from that frame on) and the hand lies on it as in Idle1, in every frame; the whole arm goes along. Said twice it changes nothing more. pps43_clips.make() ends with it.

    mag_hand.py MODELS"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path[:0] = [str(HERE.parents[1])]
import hd2_4ds as h4
import hd2_5ds as h5
import numpy as np
import own_clips as OC
import weapon_kit as wk

BASE, SEATED = "#FPVPps43", 36
quat = lambda m: np.array(wk.quat(m[:3, :3]), float)
world = lambda d, c, f: {k.lower(): v for k, v in wk.pose_clip(c, f, models_dir=d)[0].items()}


def make(models):
    models = Path(models)
    clip = BASE + "Reload"
    f4, f5 = models / (clip + ".4ds"), models / (clip + ".5DS")
    m, a = h4.load(str(f4)), h5.load(str(f5))
    up = {q["name"].lower(): (m["frames"][q["parent"] - 1]["name"].lower() if q["parent"] else None) for q in m["frames"]}
    keys = {o["name"].lower(): OC.keys_of(a, o) for o in a["objects"]}
    names = {**{q["name"].lower(): q["name"] for q in m["frames"]}, **{o["name"].lower(): o["name"] for o in a["objects"]}}
    H = world(models, BASE + "Idle1", 0)
    hand, clav, mag = "bip01 l hand", "bip01 l clavicle", "magazine"
    grip = H[hand] @ np.linalg.inv(H[mag])
    seat = H[mag] @ np.linalg.inv(H["fpv_weapon"])
    turns, arm, mp, mr = [], [], [], []
    for f in range(a["frames"] + 1):
        w = world(models, clip, f)
        M = seat @ w["fpv_weapon"] if f >= SEATED else w[mag]
        L = M @ np.linalg.inv(w[up[mag]] if up[mag] else np.eye(4))
        mp.append((f, tuple(map(float, L[3, :3]))))
        mr.append(quat(L))
        want = grip @ M
        turns.append(quat(want @ np.linalg.inv(w[up[hand]])))
        go = (want[3, :3] - w[hand][3, :3]) @ np.linalg.inv(w[up[clav]][:3, :3])
        arm.append((f, tuple(map(float, (w[clav] @ np.linalg.inv(w[up[clav]]))[3, :3] + go))))
    flat = lambda q: [(f, tuple(map(float, v))) for f, v in enumerate(OC.steady(q))]
    keys[mag].update(pos=mp, rot=flat(mr))
    keys.setdefault(hand, {})["rot"] = flat(turns)
    keys.setdefault(clav, {})["pos"] = arm
    f5.write_bytes(OC.build(a["frames"], [(names[n], k) for n, k in keys.items()], a["raw"][6:14]))


if __name__ == "__main__":
    make(sys.argv[1])
