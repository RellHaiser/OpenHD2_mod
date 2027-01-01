"""mag_hand.py : the left hand on the magazine in the ZB 26's reload, source/#FPVZ26Reload, as on our Bren's.

zb26_clips.py's detour round the gun (left_hand.Moves.clear) had pushed the hand 5 cm off the magazine just where it is taken out and put in: it floated beside an open hand (found 2026-12-31). Here the hand lies where the
Bren's does on its magazine, whose frame is at the same place, as long as the magazine moves. The whole arm goes along; the wrist and the fingers take the hold's turns. Said twice it changes nothing more.

    mag_hand.py [MODELS]     MODELS has the Bren's finished clips (build/pack/Models if none is given); then on_bren.py"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path[:0] = [str(HERE)]
import on_bren as B
import hd2_4ds as h4
import hd2_5ds as h5
import numpy as np
import own_clips as OC

CLIP = B.ZB + "Reload"
ON = [(3, 0), (6, 1), (35, 1), (39, 0)]                                  # how much the hand is on the magazine, by frame
BREN_AT = 24                                                             # a frame of the Bren's reload in which it holds the magazine
NEARER = (0.0, 0.0, 0.0)                                                 # mm, the magazine's axes: the ZB 26's is narrower


def make(models):
    f4, f5 = B.SOURCE / (CLIP + ".4ds"), B.SOURCE / (CLIP + ".5DS")
    m, a = h4.load(str(f4)), h5.load(str(f5))
    up = {q["name"].lower(): (m["frames"][q["parent"] - 1]["name"].lower() if q["parent"] else None) for q in m["frames"]}
    keys, names = {o["name"].lower(): OC.keys_of(a, o) for o in a["objects"]}, {q["name"].lower(): q["name"] for q in m["frames"]}
    names.update({o["name"].lower(): o["name"] for o in a["objects"]})
    H = B.world(Path(models), B.BREN + "Reload", BREN_AT)
    hand, clav = "bip01 l hand", "bip01 l clavicle"
    grip = H[hand] @ np.linalg.inv(H["magazine"])
    grip[3, :3] += np.array(NEARER) * 1e-3
    fingers = [b for b in H if b.startswith("bip01 l finger")]
    rot, pos = {b: [] for b in [hand, *fingers]}, []
    for f in range(a["frames"] + 1):
        w, t = B.world(B.SOURCE, CLIP, f), B.ease(f, ON)
        want = grip @ w["magazine"]
        new = np.eye(4)
        for b in rot:
            here = w[b] @ np.linalg.inv(w[up[b]])
            there = want @ np.linalg.inv(w[up[b]]) if b == hand else H[b] @ np.linalg.inv(H[up[b]])
            q0, q1 = B.quat(here), B.quat(there)
            q = q0 * (1 - t) + (q1 if q0 @ q1 >= 0 else -q1) * t
            rot[b].append(q / np.linalg.norm(q))
        go = (want[3, :3] - w[hand][3, :3]) * t @ np.linalg.inv(w[up[clav]][:3, :3])
        pos.append((f, tuple(map(float, (w[clav] @ np.linalg.inv(w[up[clav]]))[3, :3] + go))))
    for b, q in rot.items():
        keys.setdefault(b, {})["rot"] = [(f, tuple(map(float, v))) for f, v in enumerate(OC.steady(q))]
    keys.setdefault(clav, {})["pos"] = pos
    f5.write_bytes(OC.build(a["frames"], [(names[n], k) for n, k in keys.items()], a["raw"][6:14]))


if __name__ == "__main__":
    make(sys.argv[1] if len(sys.argv) > 1 else B.config.BUILD_PACK_DIR / "Models")
