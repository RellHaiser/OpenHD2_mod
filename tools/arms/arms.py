"""arms.py [out folder] : the two first-person arm models from work/low_hand.npz: FPV_hands_r (long sleeves) and FPV_hands (bare forearms). Bones, their resting places and names are the game's, only the skin mesh is ours.
Texture names: the hand and the bare forearm get their own; the sleeve keeps a name with ARM, which the game swaps for the uniform's (first_person_view.cpp, ApplySleeves), and the game's layout, so every uniform's sleeve fits."""
import os, struct, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import hand as H
import view as V
import cut
import fmt_4ds as Q
W = V.A + '/work/'
SKIN, FORE = 'FPV_SKIN1.BMP', 'FPV_SKIN2.BMP'                                    # no ARM / ARS in them: the game leaves them alone
ss = H.ss
RIM = 690.0


# ------------------------------------------------------------------ bones
def _closest(p, T):
    """Nearest triangle and place in it (three shares) for every point."""
    a, b, c = T[:, 0], T[:, 1], T[:, 2]
    ab, ac = b - a, c - a
    best, idx, bc = np.full(len(p), 1e18), np.zeros(len(p), int), np.zeros((len(p), 3))
    for i in range(len(T)):
        ap = p - a[i]
        d1, d2 = ap @ ab[i], ap @ ac[i]
        g11, g12, g22 = ab[i] @ ab[i], ab[i] @ ac[i], ac[i] @ ac[i]
        k = g11 * g22 - g12 * g12
        if k < 1e-9:
            continue
        v, w = (g22 * d1 - g12 * d2) / k, (g11 * d2 - g12 * d1) / k
        o = (v < 0) | (w < 0) | (v + w > 1)
        if o.any():                                                               # outside: the nearest of the three edges
            q = ap[o]
            t1 = np.clip(q @ ab[i] / g11, 0, 1)
            t2 = np.clip(q @ ac[i] / g22, 0, 1)
            e = ac[i] - ab[i]
            t3 = np.clip((q - ab[i]) @ e / (e @ e + 1e-12), 0, 1)
            V_, W_ = np.stack([t1, 0 * t1, 1 - t3], 1), np.stack([0 * t2, t2, t3], 1)
            D = np.stack([((q - V_[:, n:n + 1] * ab[i] - W_[:, n:n + 1] * ac[i]) ** 2).sum(1) for n in range(3)], 1)
            n = D.argmin(1)
            v[o], w[o] = V_[np.arange(len(n)), n], W_[np.arange(len(n)), n]
        d = ((ap - v[:, None] * ab[i] - w[:, None] * ac[i]) ** 2).sum(1)
        m = d < best
        best[m], idx[m] = d[m], i
        bc[m] = np.stack([1 - v - w, v, w], 1)[m]
    return idx, bc


def _game(sleeve):
    """The game's bare arm, or its sleeve: its triangles and every point's weights on all bones."""
    A = V.load(V.STOCK + ('FPV_hands_r.4ds' if sleeve else 'FPV_hands.4ds'))
    f = A['f'][A['m'] == 1] if sleeve else A['f']
    f = f[A['v'][f][:, :, 0].mean(1) > 0]
    n = [x[8:] for x in A['names']]
    R = sorted({x for x, y in zip(n, A['names']) if ' R ' in y})
    B = np.zeros((len(A['v']), len(R)))
    for i, (j, w) in enumerate(A['vj']):
        if ' R ' not in A['names'][j - 1]:
            continue
        B[i, R.index(n[j - 1])] += 1 - w / 256
        if w:
            B[i, R.index(n[A['par'][j - 1] - 1])] += w / 256
    return A['v'][:, :3] * 1e3, f, R, B


_GAME, _DONE = {}, {}
_BALL = np.array([(0, 0, 0)] * 2 + [(x, y, z) for x in (-1, 0, 1) for y in (-1, 0, 1) for z in (-1, 0, 1) if abs(x) + abs(y) + abs(z) in (1, 3)], float)
_BALL /= np.maximum(np.linalg.norm(_BALL, axis=1, keepdims=True), 1)


def weights(p, sleeve=False):
    """For every point (mm, right arm): bone and the share of its parent (0..1). The game's own weights at the nearest place of its arm, averaged over a few millimetres so that the finer skin bends softly."""
    key = (sleeve, p.tobytes())
    if key in _DONE:
        return _DONE[key]
    if sleeve not in _GAME:
        _GAME[sleeve] = _game(sleeve)
    P, F, R, B = _GAME[sleeve]
    r = 9.0 if sleeve else 5.0
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(8) as ex:
        W_ = sum((B[F[i]] * bc[:, :, None]).sum(1) for i, bc in ex.map(_closest, [p + o * r for o in _BALL], [P[F]] * len(_BALL))) / len(_BALL)
    pi = np.array([R.index(PAR[b]) if PAR.get(b) in R else -1 for b in R])
    both = W_ + np.where(pi[None] >= 0, W_[:, pi], 0)                             # a point can follow one bone and its parent: the pair that says most
    both = np.where(W_ > .02, both, -1)
    j = both.argmax(1)
    k = np.arange(len(p))
    own, up = W_[k, j], np.where(pi[j] >= 0, W_[k, pi[j]], 0)
    q = up / (own + up + 1e-12)
    bone = np.array(R, object)[j]
    m = q > .996
    bone[m] = np.array([PAR[b] for b in bone[m]], object) if m.any() else bone[m]
    q[m] = 0
    _DONE[key] = bone, q
    return bone, q


BR, BL = ({n[8:]: np.linalg.inv(H.A['inv'][i])[3, :3] * 1e3 for i, n in enumerate(H.A['names']) if t in n} for t in (' R ', ' L '))
PAR = {n[8:]: H.A['names'][H.A['par'][i] - 1][8:] for i, n in enumerate(H.A['names']) if H.A['par'][i]}


def left(p, bone, par):
    """The same points on the left arm, whose bones lie up to 5 mm from the mirror picture of the right's."""
    d = {b: BL[b] - BR[b] * [-1, 1, 1] for b in BR}
    o = p * [-1, 1, 1]
    return o + np.array([d[b] * (1 - q) + d[PAR.get(b, b)] * q for b, q in zip(bone, par)])


# ------------------------------------------------------------------ parts of the right arm: points, normals, texture place, triangles, material
def border(P, F, weld):
    """The open edge at the wrist, in order round the arm."""
    e = {}
    for t in weld[F]:
        for i in range(3):
            a, b = t[i], t[(i + 1) % 3]
            e[(a, b)] = 1
    nx = {b: a for (a, b) in e if (b, a) not in e}                               # against the triangles' turn
    s = next(iter(nx))
    o = [s]
    while nx[o[-1]] != s:
        o.append(nx[o[-1]])
    assert len(o) == len(nx), (len(o), len(nx))
    return o


def tube(rings, closed=True):
    """Triangles between rings of equal length, facing outwards when the rings run from the hand to the elbow in the border's order."""
    n = len(rings[0])
    T = []
    for a, b in zip(rings[:-1], rings[1:]):
        for i in range(n if closed else n - 1):
            j = (i + 1) % n
            T += [(a[i], b[i], a[j]), (a[j], b[i], b[j])]
    return np.array(T)


def outward(P, F, N):
    c = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]])
    return ((c * N[F].mean(1)).sum(1) > 0).mean()


def bare(z):
    """The bare forearm: from the hand's edge to the elbow, on the same solid."""
    o = border(z['P'], z['F'], z['weld'])
    first = {w: i for i, w in reversed(list(enumerate(z['weld'])))}
    p0 = np.array([z['P'][first[w]] for w in o])
    X = [676, 662, 646, 626, 602, 574, 542, 508, 472, 436, 398, 357.6]
    cen = lambda x: np.array([x, *sum(np.array(c) * w for w, c in zip(_w(x), [q[1] for q in H._R]))])
    c0 = cen(RIM)
    a0 = np.unwrap(np.arctan2(p0[:, 1] - c0[1], p0[:, 2] - c0[2]))
    n = len(p0)
    au = a0.mean() + np.sign(a0[-1] - a0[0]) * (np.arange(n) - (n - 1) / 2) * 2 * np.pi / n
    R = [p0]
    for i, x in enumerate(X):
        a = a0 + (au - a0) * ss(i + 1, 0, 4)
        c, d = cen(x), np.stack([np.zeros(n), np.sin(a), np.cos(a)], 1)
        lo, hi = np.zeros(n), np.full(n, 70.0)
        for _ in range(24):
            m = (lo + hi) / 2
            v = H.field(c + d * m[:, None])
            lo, hi = np.where(v < 0, m, lo), np.where(v < 0, hi, m)
        R.append(c + d * ((lo + hi) / 2)[:, None])
    R = [np.vstack([r, r[:1]]) for r in R]                                        # the seam's points twice
    P = np.vstack(R)
    m = n + 1
    F = tube([np.arange(m) + m * i for i in range(len(R))], False)
    N = H.grad(P)
    if outward(P, F, N) < .5:
        F = F[:, ::-1]
    v = (RIM - P[:, 0]) / (RIM - 357.6) * .985 + .008
    u = np.tile(np.linspace(.006, .994, m), len(R))
    return P, N, np.stack([u, v], 1), F


def _w(x):
    X = [q[0] for q in H._R]
    t, tm = (x - X[0]) / (X[-1] - X[0]), (X[1] - X[0]) / (X[-1] - X[0])
    return (t - tm) * (t - 1) / tm, t * (t - 1) / (tm * (tm - 1)), t * (t - tm) / (1 - tm)


def stub(z):
    """Inside the sleeve the wrist goes on a little, dark: no hole to look into."""
    o = border(z['P'], z['F'], z['weld'])
    first = {w: i for i, w in reversed(list(enumerate(z['weld'])))}
    p0 = np.array([z['P'][first[w]] for w in o])
    c = p0.mean(0)
    P = np.vstack([p0, (p0 - c) * [1, .66, .66] + c - [13, 0, 0]])                   # narrow at its end: as wide as the wrist it came through the sleeve when the hand bent
    n = len(p0)
    F = tube([np.arange(n), np.arange(n) + n])
    N = H.unit((P - c) * [0, 1, 1])
    if outward(P, F, N) < .5:
        F = F[:, ::-1]
    return P, N, np.full((2 * n, 2), .004), F


def sleeve(side, M=36):
    """The sleeve: the game's rings made round and finer, a hem with thickness at the cuff, soft folds. Laid out exactly as the game's: u once round, v along."""
    A = H.A
    f = A['f'][A['m'] == 1]
    X = A['v'][np.unique(f[(A['v'][f][:, :, 0].mean(1) * side) > 0])]
    X = np.c_[X[:, :3] * 1e3 * [side, 1, 1], X[:, 3:]]
    K = []
    for lo, hi in ((340, 400), (500, 570), (625, 649), (649, 672), (680, 702)):
        k = X[(X[:, 0] > lo) & (X[:, 0] < hi)]
        if lo == 680:
            k = k[k[:, 7] > .9]
        c = (k[:, 1:3].max(0) + k[:, 1:3].min(0)) / 2
        o = np.argsort(k[:, 6])
        k = k[o]
        th = np.unwrap(np.arctan2(k[:, 1] - c[0], k[:, 2] - c[1]))
        r = np.hypot(*(k[:, 1:3] - c).T)
        u = k[:, 6]
        g = np.linspace(0, 1, 97)[:-1]
        dr = np.sign(th[-1] - th[0]) * 2 * np.pi
        T = np.interp(g, np.r_[u - 1, u, u + 1], np.r_[th - dr, th, th + dr])
        Rr = np.interp(g, np.r_[u - 1, u, u + 1], np.r_[r, r, r])
        for _ in range(10):                                                       # round, keeping the size
            Rr = Rr * .5 + (np.roll(Rr, 1) + np.roll(Rr, -1)) * .25
        Rr *= 1 + .5 * (1 / np.cos(np.pi / 12) - 1)
        K.append((k[:, 0].mean(), c, T, Rr, k[:, 7].mean(), dr))
    kx = np.array([q[0] for q in K])
    T = np.array([q[2] for q in K])
    T -= np.round((T - T[:1]).mean(1) / (2 * np.pi))[:, None] * 2 * np.pi         # the same turn in every ring
    e = kx[-1] + .8
    xs = np.r_[kx[0], 392, 428, 464, 500, kx[1], 566, 588, 606, 620, 632, 641, 648, 654, 659, 665, 673, 682, e - 1.2, e]
    P, U, S = [], [], []
    g96 = np.linspace(0, 1, 97)[:-1]
    ug = np.linspace(0, 1, M + 1)
    per = lambda a: np.interp(ug, np.r_[g96, 1], np.r_[a, a[:1]])

    def soft(x, a):                                                             # between the rings: straight, the corners rounded
        return sum(np.array([np.interp(x + d, kx, a[:, i]) for i in range(a.shape[1])]) for d in (-9, -4.5, 0, 4.5, 9)) / 5 if x < 640 else np.array([np.interp(x, kx, a[:, i]) for i in range(a.shape[1])])
    cc, rr = np.array([q[1] for q in K]), np.array([q[3] for q in K])
    vv = np.array([q[4] for q in K])
    for i, x in enumerate(xs):
        x_ = min(x, kx[-1])
        c, r = soft(x_, cc), per(soft(x_, rr))
        t = T[:, 0:1] + 0
        a = np.array([np.interp(x_, kx, T[:, j]) for j in range(96)])
        dr = K[0][5]
        a = np.interp(ug, np.r_[g96, 1], np.r_[a, a[0] + dr])
        w = ss(x, 380, 440) * (1 - ss(x, 632, 650))
        r = r + w * (1.3 * np.sin(x / 17.0 + 1.4 * np.sin(a * 2 + .7)) * (.6 + .4 * np.sin(a + 1.0)) + .9 * np.sin(x / 9.5 + 2 * a) * ss(x, 560, 610))
        if x > 655:
            r = r + .9 * np.exp(-((x - (e - 3.0)) / 4.0) ** 2)                      # the hem is a little thicker
        if i == len(xs) - 1:
            r = r - .7
        P.append(np.stack([np.full(M + 1, x), c[0] + r * np.sin(a), c[1] + r * np.cos(a)], 1))
        U.append(np.stack([ug, np.full(M + 1, min(.985, np.interp(x_, kx, vv)))], 1))
    last = P[-1]
    c = np.r_[0, cc[-1]]
    for dx, k in ((-1.0, 2.0), (-9.0, 2.6), (-20.0, 3.0)):                          # turned in: the cloth's thickness and its inside
        q = last + [dx, 0, 0]
        d = H.unit((last - c) * [0, 1, 1])
        P.append(q - d * k)
        U.append(np.stack([ug, np.full(M + 1, min(.985, np.interp(kx[-1] + dx, kx, vv)))], 1))
    n = M + 1
    P, U = np.vstack(P), np.vstack(U)
    F = tube([np.arange(n) + n * i for i in range(len(P) // n)], False)
    N = np.zeros_like(P)
    cr = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]])
    for i in range(3):
        np.add.at(N, F[:, i], cr)
    R = N.reshape(-1, n, 3)
    R[:, 0] = R[:, -1] = R[:, 0] + R[:, -1]
    N = H.unit(R.reshape(-1, 3))
    out = (N[:n * 10] * (P[:n * 10] - np.r_[0, cc[0]]) * [0, 1, 1]).sum(1).mean()
    if out < 0:
        N, F = -N, F[:, ::-1]
    return P, N, U, F


# ------------------------------------------------------------------ the file
def arm(kind):
    """Both arms: points in metres, material (1 sleeve or forearm, 2 hand), bone numbers and the parents' shares."""
    z = np.load(W + 'low_hand.npz')
    N = H.grad(z['P'])
    num = {n: i + 1 for i, n in enumerate(H.A['names'])}
    out = []
    for side in (1, -1):
        parts = [(z['P'], N, z['uv'], z['F'], 2, weights(z['P']))]
        if kind == 'sleeve':
            q = stub(z)
            parts.append((*q, 2, weights(q[0])))
            q = sleeve(side)
            parts.append((*q, 1, weights(q[0] if side > 0 else q[0], True)))
        else:
            q = bare(z)
            parts.append((*q, 1, weights(q[0])))
        for P, n, uv, F, m, (b, w) in parts:
            if side < 0:
                P, n, F = left(P, b, w), n * [-1, 1, 1], F[:, ::-1]
            j = np.array([num['Bip01 %s %s' % ('R' if side > 0 else 'L', x)] for x in b])
            out.append((np.c_[P * 1e-3, n, uv], F, m, np.stack([j, np.minimum(255, np.round(w * 256)).astype(int)], 1)))
    k = np.cumsum([0] + [len(o[0]) for o in out])
    V8, F = np.vstack([o[0] for o in out]), np.vstack([o[1] + a for o, a in zip(out, k)])
    M = np.concatenate([np.full(len(o[1]), o[2]) for o in out])
    J = np.vstack([o[3] for o in out])
    # points on one place with one direction and one texture place are one point
    key = np.round(np.c_[V8[:, :3] * 1e5, V8[:, 3:6] * 50, V8[:, 6:] * 4e4]).astype(int)
    _, a, b = np.unique(np.c_[key, J[:, 0]], axis=0, return_index=True, return_inverse=True)
    b = b.ravel()
    o = np.argsort(a)
    r = np.empty(len(a), int)
    r[o] = np.arange(len(a))
    a, F = a[o], r[b][F]
    k = (F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 2] != F[:, 0])
    return V8[a], F[k], M[k], J[a]


def write(name, kind, out):
    d = open(V.STOCK + name + '.4ds', 'rb').read()
    cut.C.clear()
    m = Q.parse(d)
    a, b, L = cut.C[0]
    v, f, mt, J = arm(kind)
    assert len(v) < 65535
    body = d[a:a + 3] + d[a + 3:a + 11] + struct.pack('<H', len(v)) + v.astype('<f4').tobytes() + b'\x02'
    for k in (1, 2):
        g = f[mt == k].astype('<u2')
        body += struct.pack('<H', len(g)) + g.tobytes() + struct.pack('<H', k)
    nb = d[b]
    q = b + 33 + nb
    skin = bytearray(d[b:q + 96 * nb])
    for i in range(nb):                                                           # the box of each bone's own points, in the bone's axes
        k = J[:, 0] == i + 1
        w = np.c_[v[k, :3], np.ones(k.sum())] @ H.A['inv'][i]
        lo, hi = (w[:, :3].min(0), w[:, :3].max(0)) if k.any() else (np.full(3, 1e16), np.full(3, -1e16))
        struct.pack_into('<8f', skin, 33 + nb + 96 * i + 64, *lo, 0, *hi, 0)
    n0, = struct.unpack_from('<I', d, q + 96 * nb)
    end = q + 96 * nb + 4 + 2 * n0
    new = d[:a] + body + bytes(skin) + struct.pack('<I', len(J)) + J.astype('u1').tobytes() + d[end:]
    names = {'sleeve': {'LA_RUKA01.BMP': SKIN}, 'bare': {'LA_RUKA01.BMP': SKIN, 'LA_RUKA02.BMP': FORE}}[kind]
    for old, nw in names.items():                                                 # material names: length and text
        k = new.index(bytes([len(old)]) + old.encode())
        new = new[:k] + bytes([len(nw)]) + nw.encode() + new[k + 1 + len(old):]
    t = Q.parse(new)
    assert t['trailing'] == 0
    os.makedirs(out, exist_ok=True)
    open(out + '/' + name + '.4ds', 'wb').write(new)
    print(name, len(v), 'points', len(f), 'triangles (game: %d / %d)' % (len(L[0][0]), len(L[0][1])), [x.get('diffuse') for x in t['materials']], 'shares of parents used', round((J[:, 1] > 0).mean(), 2))


if __name__ == '__main__':
    o = sys.argv[1] if len(sys.argv) > 1 else V.A + '/pack/Models'
    write('FPV_hands_r', 'sleeve', o)
    write('FPV_hands', 'bare', o)
