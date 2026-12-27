"""natural.py : how far a hand's joints turn in the game's own first-person clips; hand_fit.py keeps to it (12-27: fits that let the thumb's end joint turn sideways looked broken).
Run it once: writes natural_hand.npz. All turns are measured from the resting hand (FPV_hands.4ds), in the parent bone, as a vector (axis times angle, degrees) in the joint's own axes: x twist, y bend, z sideways."""
import glob
import os
import sys
from pathlib import Path

H = Path(__file__).resolve().parent
sys.path[:0] = [str(H)]
import numpy as np

J = ("0", "01", "1", "11", "12", "2", "21", "22", "3", "31", "32", "4", "41", "42")
UP = {j: ("finger" + j[0]) if len(j) == 2 and j[1] == "1" else ("finger" + j[0] + "1") if len(j) == 2 else "hand" for j in J}


def vec(R):
    """Turn R (row vectors, own = R @ resting) as axis times angle, degrees; any number of them."""
    R = np.asarray(R)
    a = np.arccos(np.clip((np.trace(R, axis1=-2, axis2=-1) - 1) / 2, -1, 1))
    w = np.stack([R[..., 1, 2] - R[..., 2, 1], R[..., 2, 0] - R[..., 0, 2], R[..., 0, 1] - R[..., 1, 0]], -1)
    return np.degrees(a)[..., None] * w / (np.linalg.norm(w, axis=-1, keepdims=True) + 1e-9)


def rest(HD, path):
    _, _, _, _, inv, _, names, _ = HD.load(path)
    return {n.lower(): np.linalg.inv(inv[i]) for i, n in enumerate(names)}


def turns(N, B, j):
    """Joint j's turn in the pose N (4 x 4 by bone name in small letters)."""
    c, p = "bip01 r finger" + j, "bip01 r " + UP[j]
    r = lambda M: (M[c] @ np.linalg.inv(M[p]))[:3, :3]
    return r(N) @ r(B).T


if __name__ == "__main__":
    import config
    config.setup_sys_path()
    import hands as HD
    import weapon_kit as wk
    B = rest(HD, str(wk._find_ci(config.UNPACKED_MODELS_DIR, "FPV_hands.4ds")))
    A = {j: [] for j in J}
    for f in sorted(glob.glob(glob.escape(str(config.UNPACKED_MODELS_DIR)) + "/*#FPV*.5DS")):
        b = os.path.basename(f)[:-4]
        try:
            mx = wk.pose_clip(b, 0)[1]
        except Exception:
            continue
        for fr in sorted({0, mx // 3, 2 * mx // 3}):
            N = {k.lower(): v for k, v in wk.pose_clip(b, fr)[0].items()}
            for j in J:
                if "bip01 r finger" + j in N and "bip01 r " + UP[j] in N:
                    A[j].append(turns(N, B, j))
    out = {}
    for j in J:
        R = np.array(A[j])
        v = vec(R)
        k = np.unique(v.round(0), axis=0, return_index=True)[1]
        out[j] = R[np.sort(k)]
        print("%-3s %4d poses, %3d different  x %s  y %s  z %s" % (j, len(R), len(k), *[np.percentile(v[:, i], [1, 50, 99]).round().astype(int).tolist() for i in range(3)]))
    np.savez(H / "natural_hand.npz", **out)
