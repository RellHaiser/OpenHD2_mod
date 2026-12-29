"""coplanar.py GUN.glb [mm] : faces of different parts that look the same way and lie in one plane (closer than mm, .08) where both can be seen: they flicker in the game, and no picture of ours shows it (found 12-29, the FM 24/29's magazine). Prints pairs, area, place."""
import sys
from pathlib import Path
import numpy as np
sys.path[:0] = [str(Path(__file__).resolve().parent)]
import sculta as SC


def inside(p, T):
    """For points p: which lie inside the closed mesh T (triangles), by a ray in a slanting direction."""
    d = np.array([.5773, .2113, .7887]); d /= np.linalg.norm(d); a, e1, e2 = T[:, 0], T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]; h = np.cross(d, e2); k = np.einsum('ij,ij->i', e1, h); ok = np.abs(k) > 1e-12; f = np.where(ok, 1 / np.where(ok, k, 1), 0); o = np.zeros(len(p), bool)
    for i, q in enumerate(p):
        s = q - a; u = f * np.einsum('ij,ij->i', s, h); c = np.cross(s, e1); v = f * (c @ d); t = f * np.einsum('ij,ij->i', e2, c); o[i] = (ok & (u >= 0) & (v >= 0) & (u + v <= 1) & (t > 1e-7)).sum() % 2
    return o


def main(glb, eps):
    P = [(n, np.asarray(v, float)[:, :3][np.asarray(f)] * 1e3) for n, v, f in SC.load(glb)]; B = [(t.min((0, 1)) - eps, t.max((0, 1)) + eps) for _, t in P]; N = [np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]) for _, t in P]; A = [np.linalg.norm(n, axis=1) / 2 for n in N]; N = [n / np.maximum(2 * a[:, None], 1e-12) for n, a in zip(N, A)]
    G = np.array([(i + 1 / 3, j + 1 / 3) for i in range(8) for j in range(8 - i)]) / 8; found = {}
    for i in range(len(P)):
        for j in range(i + 1, len(P)):
            if (B[i][0] > B[j][1]).any() or (B[j][0] > B[i][1]).any(): continue
            for a, b in ((i, j), (j, i)):
                T, U = P[a][1], P[b][1]
                for k in np.nonzero(A[a] > .5)[0]:
                    c = np.nonzero((N[b] @ N[a][k] > .9998) & (np.abs((U[:, 0] - T[k, 0]) @ N[a][k]) < eps) & (A[b] > .05))[0]
                    if not len(c): continue
                    q = T[k, 0] + G[:, :1] * (T[k, 1] - T[k, 0]) + G[:, 1:] * (T[k, 2] - T[k, 0]); hit = np.zeros(len(q), bool)
                    for m in c:
                        u, v, w = U[m, 1] - U[m, 0], U[m, 2] - U[m, 0], q - U[m, 0]; uu, uv, vv, wu, wv = u @ u, u @ v, v @ v, w @ u, w @ v; D = uv * uv - uu * vv
                        if abs(D) > 1e-9: s, t = (uv * wv - vv * wu) / D, (uv * wu - uu * wv) / D; hit |= (s >= 0) & (t >= 0) & (s + t <= 1)
                    if hit.any(): found.setdefault((min(i, j), max(i, j)), []).append((A[a][k] * hit.mean(), q[hit].mean(0), N[a][k]))
    for (i, j), L in sorted(found.items(), key=lambda e: -max(x[0] for x in e[1])):
        ar = sum(x[0] for x in L) / 2; x = max(L, key=lambda e: e[0]); p = x[1] + x[2] * .25
        if ar < 1.5: continue
        near = [k for k in range(len(P)) if (B[k][0] <= p).all() and (B[k][1] >= p).all()]; hid = any(inside(p[None], P[k][1])[0] for k in near)
        print('%-22s %7.1f mm2 at x %.1f y %.1f z %.1f, looking %s%s' % (P[i][0] + ' / ' + P[j][0], ar, *x[1], np.round(x[2], 1).tolist(), '   (hidden)' if hid else '   VISIBLE'))


if __name__ == '__main__': main(sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else .08)
