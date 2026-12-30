"""gammon82_check.py CLIPS_FOLDER : how deep the hands go into the bomb and into the cap, how fast they move and how far their wrists bend, in every frame of every clip (work/solid_*.npz: gammon82_hands.py)"""
import sys

import numpy as np

import gammon82_clips as C
import weapon_kit as wk
from breda30_clips import BONES
from gammon82_hands import BH

for ev in C.EVENTS:
    mx = wk.pose_clip(C.BASE + ev, 0, models_dir=sys.argv[1])[1]; deep, fast, wrist, last = {}, [], [], {}
    for f in range(mx + 1):
        W = {k.lower(): v for k, v in wk.pose_clip(C.BASE + ev, f, models_dir=sys.argv[1])[0].items()}; whole = np.linalg.norm(W["fpv_weapon"][0, :3]) > .5; cap = np.linalg.norm(W["safety"][0, :3]) > .5
        for s in "rl":
            B = np.array([W[b] for b in BONES[s][3:]]); P, a, b, w, V, _ = BH.rig(s); A = np.einsum("nij,njk->nik", V, B); p = np.einsum("ni,nij->nj", P, A[a]) * (1 - w)[:, None] + np.einsum("ni,nij->nj", P, A[b]) * w[:, None]
            for k, on, X in (("body", whole, W["fpv_weapon"]), ("cap", cap, W["safety"])):
                if on:
                    d = BH.dist(k, (p @ np.linalg.inv(X))[:, :3] * 1e3); i = d.argmin()
                    if d[i] < deep.get((s, k), (0,))[0]: deep[s, k] = (round(float(d[i]), 1), f, BONES[s][3 + a[i]][8:])
            h = W[BONES[s][3]][3, :3]; wrist.append((round(float(np.degrees(np.arccos(np.clip(W[BONES[s][2]][0, :3] @ W[BONES[s][3]][0, :3], -1, 1))))), s, f))
            if s in last: fast.append((round(float(np.linalg.norm(h - last[s]) * 25), 1), s, f))
            last[s] = h
    print("%-8s %2d frames  fastest %s m/s  wrist %s deg  deepest (mm, frame, joint) %s" % (ev, mx, max(fast), max(wrist), deep))
