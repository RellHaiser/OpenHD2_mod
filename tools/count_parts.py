"""count_parts.py GUN.glb [part=deg ...] : vertices as the game's file will hold them (split at hard edges, before texture seams), per part."""
import sys
from collections import Counter
from pathlib import Path

import numpy as np

sys.path[:0] = [str(Path(__file__).resolve().parent)]
import sculta as SC

deg = dict(a.split("=") for a in sys.argv[2:])
C, T = Counter(), Counter()
for n, v, f in SC.load(sys.argv[1]):
    N = SC.normals(v, f, float(deg.get(n, 50)))
    C[n] += len(np.unique(np.round(np.c_[v[f.ravel()], N.reshape(-1, 3)], 4), axis=0))
    T[n] += len(f)
print("total", sum(C.values()), "tris", sum(T.values()))
print("  ".join("%s %d" % q for q in C.most_common()))
