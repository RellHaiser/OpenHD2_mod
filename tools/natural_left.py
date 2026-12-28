"""natural_left.py : every pose of the left thumb (root and end joint together) in the game's own first-person clips -> natural_left.npz: R0, R01 (turns of the joints in their parent bones, rows, as local matrices);
and of all five fingers together -> natural_left_all.npz: R (pose, joint, 3, 3), joints as in left_hand.ALLJ."""
import glob
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

H = Path(__file__).resolve().parent
sys.path[:0] = [str(H)]
import numpy as np

import config
import weapon_kit as wk


ALLJ = ("0", "01", "1", "11", "12", "2", "21", "22", "3", "31", "32", "4", "41", "42")


def one(f):
    b, o = os.path.basename(f)[:-4], []
    try:
        mx = wk.pose_clip(b, 0, models_dir=config.UNPACKED_MODELS_DIR)[1]
        for fr in sorted({int(round(k)) for k in np.linspace(0, mx, 7)}):
            N = {k.lower(): v for k, v in wk.pose_clip(b, fr, models_dir=config.UNPACKED_MODELS_DIR)[0].items()}
            h, a, c = (N["bip01 l " + k] for k in ("hand", "finger0", "finger01"))
            al = np.array([(N["bip01 l finger" + j] @ np.linalg.inv(N["bip01 l " + ("hand" if len(j) == 1 else "finger" + (j[0] if j[1] == "1" else j[0] + "1"))]))[:3, :3] for j in ALLJ]) if all("bip01 l finger" + j in N for j in ALLJ) else None
            o.append(((a @ np.linalg.inv(h))[:3, :3], (c @ np.linalg.inv(a))[:3, :3], b, fr, al))
    except Exception:
        pass
    return o


if __name__ == "__main__":
    F = sorted(glob.glob(glob.escape(str(config.UNPACKED_MODELS_DIR)) + "/*#FPV*.5DS"))
    with ProcessPoolExecutor(6) as ex:
        L = [q for r in ex.map(one, F, chunksize=8) for q in r]
    R0, R1 = np.array([q[0] for q in L]), np.array([q[1] for q in L])
    _, k = np.unique(np.concatenate([R0.reshape(-1, 9), R1.reshape(-1, 9)], 1).round(2), axis=0, return_index=True)
    np.savez(H / "natural_left.npz", R0=R0[k], R01=R1[k], name=np.array(["%s %d" % (L[i][2], L[i][3]) for i in k]))
    print(len(L), "poses,", len(k), "different")
    G = [q for q in L if q[4] is not None]
    A = np.array([q[4] for q in G])
    _, k = np.unique(A.reshape(len(A), -1).round(1), axis=0, return_index=True)
    np.savez(H / "natural_left_all.npz", R=A[k], name=np.array(["%s %d" % (G[i][2], G[i][3]) for i in k]))
    print(len(G), "whole hands,", len(k), "different")
