"""breda30_check.py CLIPS_FOLDER : how deep the hands go into the gun, how fast they move and how far their wrists bend, in every frame of every clip (work/solid_body.npz and solid_mag.npz: breda30_solid.py)"""
import sys
from pathlib import Path

import numpy as np

import breda30 as M
import breda30_clips as C
import breda30_hands as BH
import weapon_kit as wk

D = Path(sys.argv[1])
LO, HI = np.array([M.MX, M.MY - M.MH, M.M0 - 3.6]), np.array([M.MX + M.ML, M.MY + M.MH, M.M1 + 3.4])
for ev in [*C.CLIPS, "Reload"]:
    mx = wk.pose_clip(C.BASE + ev, 0, models_dir=D)[1]; deep, fast, wrist, last, block = [], [], 0, {}, {"l": [], "r": []}
    for f in range(mx + 1):
        W = {k.lower(): v for k, v in wk.pose_clip(C.BASE + ev, f, models_dir=D)[0].items()}; I = np.linalg.inv(W["fpv_weapon"]); X = np.linalg.inv(np.linalg.inv(C.REST["magbox"]) @ W["magbox"] @ I)
        for s in "rl":
            B = np.array([W[b] for b in C.BONES[s][3:]]); P, a, b, w, V, _ = BH.rig(s); A = np.einsum("nij,njk->nik", V, B @ I); p = (np.einsum("ni,nij->nj", P, A[a]) * (1 - w)[:, None] + np.einsum("ni,nij->nj", P, A[b]) * w[:, None])[:, :3]
            for k, q in (("body", p), ("mag", p @ X[:3, :3] + X[3, :3])):
                d = BH.dist(k, q * 1e3); i = d.argmin()
                if d[i] < -5: deep.append((f, s, k, round(float(-d[i]), 1), C.BONES[s][3 + a[i]][8:]))
            q = (p @ X[:3, :3] + X[3, :3]) * 1e3; d = np.minimum(q - LO, HI - q).min(1); i = d.argmax()          # the magazine as a full block: its sheets are too thin to be deep in
            if d[i] > 0: block[s].append((f, round(float(d[i]), 1), C.BONES[s][3 + a[i]][8:]))
            h = W[C.BONES[s][3]][3, :3]; wrist = max(wrist, np.degrees(np.arccos(np.clip(W[C.BONES[s][2]][0, :3] @ W[C.BONES[s][3]][0, :3], -1, 1))))
            if s in last: fast.append((round(float(np.linalg.norm(h - last[s]) * 25), 1), s, f))
            last[s] = h
    print("%-9s %3d frames  fastest hand %s m/s  wrist %.0f deg  deeper than 5 mm: %s" % (ev, mx, max(fast), wrist, deep or "nowhere"))
    for s, n in (("l", "left"), ("r", "right")): print("          %s hand inside the magazine's block: %s" % (n, block[s] or "nowhere"))
