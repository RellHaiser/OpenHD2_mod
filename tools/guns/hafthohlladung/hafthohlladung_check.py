"""hafthohlladung_check.py CLIPS_FOLDER : how deep the hand goes into the charge, how fast it moves and how far its wrist bends, in every frame of every clip (work/solid_charge.npz: hafthohlladung_hands.py)"""
import sys

import numpy as np

import hafthohlladung_clips as C
import weapon_kit as wk
from breda30_clips import BONES

BH = C.BH
for ev in C.EVENTS:
    mx = wk.pose_clip(C.BASE + ev, 0, models_dir=sys.argv[1])[1]; deep, fast, wrist, last, slip = (0,), [], [], None, []
    for f in range(mx + 1):
        W = {k.lower(): v for k, v in wk.pose_clip(C.BASE + ev, f, models_dir=sys.argv[1])[0].items()}; X = W["fpv_weapon"]
        B = np.array([W[b] for b in BONES["r"][3:]]); P, a, b, w, V, _ = BH.rig("r"); A = np.einsum("nij,njk->nik", V, B); p = np.einsum("ni,nij->nj", P, A[a]) * (1 - w)[:, None] + np.einsum("ni,nij->nj", P, A[b]) * w[:, None]
        d = BH.dist("charge", (p @ np.linalg.inv(X))[:, :3] * 1e3); i = d.argmin()
        if d[i] < deep[0]: deep = (round(float(d[i]), 1), f, BONES["r"][3 + a[i]][8:])
        h = W[BONES["r"][3]]; wrist.append((round(float(np.degrees(np.arccos(np.clip(W[BONES["r"][2]][0, :3] @ h[0, :3], -1, 1))))), f)); slip.append((h @ np.linalg.inv(X))[3, :3] * 1e3)
        if last is not None: fast.append((round(float(np.linalg.norm(h[3, :3] - last) * 25), 1), f))
        last = h[3, :3]
    print("%-8s %2d frames  fastest %s m/s  wrist %s deg  deepest (mm, frame, joint) %s  hand slips on the handle %.2f mm" % (ev, mx, max(fast, default=0), max(wrist), deep, np.ptp(slip, axis=0).max()))
