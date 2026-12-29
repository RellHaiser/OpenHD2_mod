"""breda30_solid.py OUT.npz : distances to the gun's solids on grids round the places that the hands hold, for breda30_hands.py. Run by Blender (its search trees):
    blender -b --factory-startup -P tools/guns/breda30/breda30_solid.py -- work/solid.npz
Millimetres, the script's axes. `box` and `loop` are in the axes of the shut magazine: there the gun is where it lies seen from the open one."""
import math
import sys
from pathlib import Path

import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1])]
import breda30 as M
import sculta as SC

STEP = 3.0
MAG, FAR = ("mag", "magin", "latch", "mpin"), Vector((.3713, .5571, .7428)).normalized()


def swing(deg):
    """Turn of the magazine about its pin, for points (rows): 0 shut, 90 open."""
    a = math.radians(deg); h = np.array(M.HINGE); R = np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]])
    return lambda p: (p - h) @ R + h


def pieces():
    """Every closed piece of the full model: (name, points, triangles)."""
    return [(n, v * 1e3, f) for n, v, f in SC.load(str(HERE / "work" / (M.TAG + ".glb")))]


def field(P, lo, hi):
    """Signed distance to the union of the pieces, minus inside, at most 30."""
    ax = [np.arange(a, b + STEP, STEP) for a, b in zip(lo, hi)]; X = np.stack(np.meshgrid(*ax, indexing="ij"), -1).reshape(-1, 3); D = np.full(len(X), 30.0)
    for n, v, f in P:
        a, b = v.min(0), v.max(0)
        near = np.flatnonzero(((X > a - D[:, None]) & (X < b + D[:, None])).all(1))
        if not len(near): continue
        t = BVHTree.FromPolygons([Vector(q) for q in v], [tuple(int(i) for i in q) for q in f])
        for i in near:
            p = Vector(X[i]); d = t.find_nearest(p, D[i] if D[i] > 0 else 30.0)[3]
            if d is None: continue
            if (X[i] > a).all() and (X[i] < b).all():
                k, o = 0, p
                while k < 60:
                    h = t.ray_cast(o, FAR)
                    if h[0] is None: break
                    k += 1; o = h[0] + FAR * 1e-3
                if k % 2: d = -d
            D[i] = min(D[i], d)
    return np.array([*lo, STEP]), D.reshape([len(q) for q in ax]).astype("f4")


if __name__ == "__main__":
    A = pieces(); out = {}; T = lambda P, g: [(n, g(v), f) for n, v, f in P]
    gun = [q for q in A if q[0] not in MAG + ("round", "charger")]; mag = [q for q in A if q[0] in MAG]; ch = [q for q in A if q[0] in ("charger", "round")]
    open_, back = swing(90), swing(-90)
    jobs = {"grip": ([q for q in gun if q[0] != "trigger"], (-66, -112, -90), (66, 60, 110)), "box": (gun + mag, (10, 0, 200), (240, 140, 440)),
            "loop": (ch + mag + T(gun, back), (-150, -30, 170), (70, 150, 450)), "cock": (gun + mag, (6, -70, 100), (130, 90, 260)), "body": ([q for q in gun if q[0] not in ("handle", "slide", "trigger")], (-70, -112, -100), (130, 122, 520)), "mag": (mag, (0, 20, 230), (200, 100, 390)), "left": (gun + mag + T(mag, open_), (-90, -70, 330), (110, 70, 480))}
    # body and mag: for breda30_check.py
    want = sys.argv[sys.argv.index("--") + 2:] or list(jobs); f = Path(sys.argv[sys.argv.index("--") + 1])
    for k in want:
        o, d = field(*jobs[k]); np.savez(f.with_name(f.stem + "_" + k + ".npz"), at=o, d=d); print("FIELD", k, d.shape, d.min())
