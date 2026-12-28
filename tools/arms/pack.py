"""pack.py work/low_hand.npz : the two pieces (back, palm) turned and fitted into one square; true size kept. Prints texture pixels per centimetre at 1024."""
import sys
import numpy as np


def islands(F, n):
    r = np.arange(n)

    def find(a):
        while r[a] != a:
            r[a] = r[r[a]]
            a = r[a]
        return a
    for a, b, c in F:
        r[find(a)] = find(b)
        r[find(b)] = find(c)
    return np.array([find(i) for i in range(n)])


def raster(uv, F, G):
    m = np.zeros((G, G), bool)
    for t in F:
        p = uv[t]
        lo, hi = np.floor(p.min(0)).astype(int), np.ceil(p.max(0)).astype(int) + 1
        x, y = np.meshgrid(np.arange(lo[0], hi[0]) + .5, np.arange(lo[1], hi[1]) + .5)
        d = (p[1, 0] - p[0, 0]) * (p[2, 1] - p[0, 1]) - (p[2, 0] - p[0, 0]) * (p[1, 1] - p[0, 1])
        if abs(d) < 1e-9:
            continue
        a = ((p[1, 0] - x) * (p[2, 1] - y) - (p[2, 0] - x) * (p[1, 1] - y)) / d
        b = ((p[2, 0] - x) * (p[0, 1] - y) - (p[0, 0] - x) * (p[2, 1] - y)) / d
        k = (a > -.6) & (b > -.6) & (1 - a - b > -.6)
        m[lo[1]:hi[1], lo[0]:hi[0]] |= k[:m.shape[0] - lo[1], :m.shape[1] - lo[0]]
    return m


def main(path):
    z = dict(np.load(path))
    P, uv, F = z['P'], z['uv'].astype(float), z['F']
    r = islands(F, len(P))
    ids = [i for i in np.unique(r[F])]
    ids.sort(key=lambda i: -(r[F[:, 0]] == i).sum())
    A3 = lambda t: np.linalg.norm(np.cross(P[F[t, 1]] - P[F[t, 0]], P[F[t, 2]] - P[F[t, 0]]), axis=1).sum() / 2
    for i in ids:                                                                  # millimetres
        t = r[F[:, 0]] == i
        a = uv[F[t]]
        s = np.abs((a[:, 1, 0] - a[:, 0, 0]) * (a[:, 2, 1] - a[:, 0, 1]) - (a[:, 2, 0] - a[:, 0, 0]) * (a[:, 1, 1] - a[:, 0, 1])).sum() / 2
        uv[r == i] = (uv[r == i] - uv[r == i].mean(0)) * np.sqrt(A3(np.flatnonzero(t)) / s)
    assert len(ids) == 2, len(ids)
    G, g, pad = 256, 1.6, 2                                                        # cells of 1.6 mm
    M = {}
    for i in ids:
        t = F[r[F[:, 0]] == i]
        for a in range(0, 360, 10):
            c, s = np.cos(np.radians(a)), np.sin(np.radians(a))
            q = uv @ np.array([[c, s], [-s, c]])
            q = (q - q[r == i].min(0)) / g + pad
            M[i, a] = (raster(q, t, G), q[r == i].max(0) + pad, q)
    best = None
    A, B = ids
    fB = {b: np.fft.rfft2(M[B, b][0][::-1, ::-1].astype(float), (2 * G, 2 * G)) for b in range(0, 360, 10)}
    for a in range(0, 90, 10):
        m, e, _ = M[A, a]
        w = m.copy()
        for _ in range(pad):                                                      # room between the pieces
            w |= np.roll(w, 1, 0) | np.roll(w, -1, 0) | np.roll(w, 1, 1) | np.roll(w, -1, 1)
        fA = np.fft.rfft2(w.astype(float), (2 * G, 2 * G))
        for b in range(0, 360, 10):
            hit = np.fft.irfft2(fA * fB[b], (2 * G, 2 * G))                       # overlap when B stands at (dy, dx) = index - (G - 1)
            eb = M[B, b][1]
            d = np.arange(2 * G) - (G - 1)
            W = np.maximum(e[0], d + eb[0]) - np.minimum(0, d)
            Hh = np.maximum(e[1], d + eb[1]) - np.minimum(0, d)
            S = np.maximum(W[None, :], Hh[:, None])
            S = np.where(hit < .5, S, 1e9)
            j = np.unravel_index(S.argmin(), S.shape)
            if best is None or S[j] < best[0]:
                best = (S[j], a, b, d[j[1]], d[j[0]])
    S, a, b, dx, dy = best
    qa, qb = M[A, a][2], M[B, b][2] + [dx, dy]
    o = np.where((r == A)[:, None], qa, qb)
    o = (o - o.min(0) + .8) / (np.ptp(o, axis=0).max() + 1.6)
    z['uv'] = o
    np.savez(path, **z)
    a = o[F]
    ar = np.abs((a[:, 1, 0] - a[:, 0, 0]) * (a[:, 2, 1] - a[:, 0, 1]) - (a[:, 2, 0] - a[:, 0, 0]) * (a[:, 1, 1] - a[:, 0, 1])) / 2
    a3 = np.linalg.norm(np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]), axis=1) / 2
    k = a3 > 1e-3
    d = np.sqrt(ar[k] / a3[k]) * 1024 * 10
    print('filled %.0f%%, pixels per cm at 1024: middle %.0f, 5%% %.0f, 95%% %.0f' % (ar.sum() * 100, np.median(d), *np.percentile(d, [5, 95])))


main(sys.argv[1])
