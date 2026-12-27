"""hand.py : a right hand of our own as a solid (distance field, mm, the game's resting pose), made to the measures of the game's hand: finger widths and thickness are measured from it, the bones stay.
field(p) -> distance (negative inside); mesh(step) -> points, triangles, normals. Dorsal = the back of the hand; s = along a finger from its first joint."""
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import view as V
A = V.load(V.STOCK + 'FPV_hands_r.4ds')
BIND = {n[8:]: np.linalg.inv(A['inv'][i]) for i, n in enumerate(A['names']) if ' R ' in n}
LO, HI = np.array([664., -38., -62.]), np.array([856., 34., 62.])
ALO, AHI = np.array([352., -44., -62.]), np.array([856., 40., 62.])                # with the forearm
CUT = 672.0                                                                      # the hand ends here, inside the sleeve
_g = A['f'][A['m'] == 2]
_g = _g[A['v'][_g][:, :, 0].mean(1) > 0]
P0 = A['v'][:, :3] * 1e3
T0 = P0[_g]
unit = lambda a: a / (np.linalg.norm(a, axis=-1, keepdims=True) + 1e-12)
ss = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
bell = lambda x, w: np.exp(-(np.asarray(x) / w) ** 2)


def ray(o, d):
    e1, e2 = T0[:, 1] - T0[:, 0], T0[:, 2] - T0[:, 0]
    h = np.cross(d, e2)
    a = (e1 * h).sum(1)
    a = np.where(abs(a) < 1e-9, 1e-9, a)
    s = o - T0[:, 0]
    u = (s * h).sum(1) / a
    q = np.cross(s, e1)
    w = (q @ d) / a
    t = (e2 * q).sum(1) / a
    k = (u >= -1e-6) & (w >= -1e-6) & (u + w <= 1 + 1e-6) & (t > 0)
    return t[k].min() if k.any() else np.nan


def blur1(a, s, axis=0):
    k = np.arange(-int(3 * s) - 1, int(3 * s) + 2)
    w = np.exp(-(k / s) ** 2 / 2)
    w /= w.sum()
    a = np.moveaxis(a, axis, 0)
    b = np.concatenate([a[:1]] * len(k) + [a] + [a[-1:]] * len(k))
    o = sum(b[len(k) + j:len(k) + j + len(a)] * x for j, x in zip(k, w))
    return np.moveaxis(o, 0, axis)


class Finger:
    """One finger: axis from the first joint to the tip, and by s (mm): centre, half width, height above and below the centre."""

    def __init__(f, n):
        k = '0', '01' if n == 0 else None
        nm = ['Finger0', 'Finger01'] if n == 0 else ['Finger%d%s' % (n, x) for x in ('', '1', '2')]
        f.n, f.bones = n, nm
        J = [BIND[x][3, :3] * 1e3 for x in nm]
        last = [i for i in np.unique(_g) if A['names'][A['vj'][i, 0] - 1] == 'Bip01 R ' + nm[-1]]
        ax = BIND[nm[-1]][0, :3]
        tip = J[-1] + ax * ((P0[last] @ ax).max() - J[-1] @ ax)
        f.J = np.array(J + [tip])
        f.d = unit(f.J[-1] - f.J[0])
        up = -BIND[nm[-1]][2, :3]
        f.up = unit(up - f.d * (up @ f.d))
        f.side = np.cross(f.d, f.up)
        f.js = (f.J - f.J[0]) @ f.d                                               # joints along the axis
        f.L = f.js[-1]
        f.s = np.arange(-14.0, f.L + .01, .5)
        o0 = np.stack([np.interp(f.s, f.js, f.J[:, i]) for i in range(3)], 1)
        o0[f.s < 0] = f.J[0] + f.d * f.s[f.s < 0, None]
        # measured where the finger is free: from a little before the web to a little before the tip
        free = {0: 14, 1: 14, 2: 13, 3: 13, 4: 9}[n]
        q = np.arange(free, f.L - 5.5, 1.0)
        R = []
        for s in q:
            o = np.array([np.interp(s, f.js, f.J[:, i]) for i in range(3)]) - f.up * 2.0                   # start in the middle of the flesh
            R.append([ray(o, f.up) - 2.0, ray(o, -f.up) + 2.0, ray(o, f.side), ray(o, -f.side)])
        R = np.array(R)
        for j in range(4):
            c = R[:, j]
            ok = np.isfinite(c) & (c < 16)
            R[:, j] = np.interp(q, q[ok], c[ok])
        R = blur1(R, 3.0)
        f.q, f.R = q, R
        u, d, a, b = (np.interp(f.s, q, R[:, j]) for j in range(4))
        root = np.clip((free + 6 - f.s) / 14, 0, 1.6)                                 # towards the palm it grows a little
        g = 1.0 if n else -.5                                                       # not the thumb: its root lies against the grip
        w, h = (a + b) / 2 + root * g + .45 * bell(f.s - free - 2, 5.0) * (n > 0), (u + d) / 2 + root * .5 * g
        f.off_side, f.off_up = (a - b) / 2, (u - d) / 2
        # joints a little wider, bones between a little slimmer
        for j in f.js[1:-1]:
            w = w + .10 * bell(f.s - j, 4.0)
            h = h + .15 * bell(f.s - j, 4.0)
        mid = [(f.js[i] + f.js[i + 1]) / 2 for i in range(len(f.js) - 1)]
        for j in mid[:-1]:
            w = w - .05 * bell(f.s - j, 5.0)
        # the last centimetre: a round tip, broad (pad) not pointed
        c = 9.5 if n else 11.5
        w_, h_ = np.interp(f.L - c, f.s, w), np.interp(f.L - c, f.s, h)
        t = np.clip((f.s - (f.L - c)) / c, 0, 1)
        w = np.where(f.s > f.L - c, w_ * (1 - t ** 2.7) ** .42, w)
        h = np.where(f.s > f.L - c, h_ * (1 - .10 * t) * (1 - t ** 3.2) ** .45, h)
        sink = ss(-f.s, -(2.0 if n else 6.0), 13.0)                                 # the root goes under the skin of the palm: no step
        w, h = w - 5.0 * sink, h - 6.5 * sink
        f.w, f.h = np.maximum(w, .3), np.maximum(h, .3)
        f.slope = 1 / np.sqrt(1 + np.gradient((f.w + f.h) / 2, .5) ** 2)            # distance to a slanting surface
        f.wn, f.hn = (np.interp(f.L - 6.5, f.s, x) for x in (f.w, f.h))              # sizes at the middle of the nail
        oc = np.interp(f.L - c, f.s, f.off_up)
        f.off_up = np.where(f.s > f.L - c, oc - .3 * t, f.off_up)
        f.c = o0 + f.side * f.off_side[:, None] + f.up * f.off_up[:, None]
        f.nail = (f.L - (13.8 if n == 0 else 10.6 if n == 4 else 11.8), f.L - (.9 if n else 1.1))
        f.nw = {0: .74, 4: .70}.get(n, .72)

    def local(f, p):
        """s along the finger, a sideways, b towards the back, from the middle line; sizes there."""
        s = (p - f.J[0]) @ f.d
        k = np.clip((s - f.s[0]) / .5, 0, len(f.s) - 1.001)
        i = k.astype(int)
        t = k - i
        c = f.c[i] * (1 - t)[:, None] + f.c[i + 1] * t[:, None]
        w, h = f.w[i] * (1 - t) + f.w[i + 1] * t, f.h[i] * (1 - t) + f.h[i + 1] * t
        r = p - c
        return s, r @ f.side, r @ f.up, w, h, np.maximum(0, np.maximum(f.s[0] - s, s - f.L)), f.slope[i] * (1 - t) + f.slope[i + 1] * t

    def nailmask(f, s, a, w, soft=.35):
        """1 on the nail plate: straight sides, round root and free edge."""
        s0, s1 = f.nail
        m, r = (s0 + s1) / 2, (s1 - s0) / 2
        x, y = (s - m) / r, a / (f.wn * f.nw)
        k = (np.abs(x) ** 3.4 + np.abs(y) ** 3.4) ** (1 / 3.4)
        return 1 - ss(k, 1 - soft / r, 1 + soft / r), k

    def dist(f, p):
        s, a, b, w, h, beyond, sl = f.local(p)
        r = np.hypot(a, b) + 1e-6
        e = np.where(b > 0, 2.25, 2.05)
        k = (np.abs(a / w) ** e + np.abs(b / h) ** e) ** (1 / e) + 1e-9
        d = np.where(beyond > 0, np.hypot(np.maximum(r - r / k, 0), beyond), (r - r / k) * sl)
        up = b / r
        # palm side: pads between the creases; the creases themselves are thin and mostly painted
        pal, dor = ss(-up, .1, .8), ss(up, .1, .8)
        for i, j in enumerate(f.js[:-1]):
            if i or f.n == 0:
                d = d + pal * .45 * bell(s - j - .5, 1.3) + dor * .12 * bell(s - j, 1.2)
        for i in range(len(f.js) - 1):
            m = (f.js[i] + f.js[i + 1]) / 2 + (1.0 if i == len(f.js) - 2 else 0)
            if i or f.n:
                d = d - pal * (.55 if i == len(f.js) - 2 else .35) * bell(s - m, 4.5)
        # the nail: a plate set into the flesh, a soft groove round it, the fold above its root (the sharp lines are painted)
        n, q = f.nailmask(s, a, w, .7)
        on = (b > 0) * ss(up, .15, .5) * (1 - ss(s, f.L - 2.6, f.L - .9))
        flat = (b - (h * (1 - .30 * (a / f.wn) ** 2) - .05)) * .9 * sl                # flatter across than the finger
        d = d * (1 - n * on) + np.maximum(d, flat) * n * on + on * .22 * bell((q - 1.08) / .13, 1.0) * ss(s, f.nail[0] - 3, f.nail[0])
        d = d - on * .30 * bell(s - (f.nail[0] - 1.8), 1.5) * bell(a / w, .7)
        return d


F = [Finger(i) for i in range(5)]


def smin(a, b, k):
    h = np.clip(.5 + .5 * (b - a) / k, 0, 1)
    return b * (1 - h) + a * h - k * h * (1 - h)


def _palm(step=.8):
    """The game's hand as a distance grid, made smooth."""
    import hand_fit as HF
    n = np.ceil((HI - LO) / 1.0).astype(int) + 1
    X = np.stack(np.meshgrid(*[LO[i] + np.arange(n[i]) for i in range(3)], indexing='ij'), -1)
    import close as C
    # what lies between its upper and lower skin
    h_, w_ = 4 * n[2], 4 * n[0]
    side = []
    sub = A['v'].copy()
    for s in (1, -1):
        i, l = C._raster((P0[:, 0] - LO[0]) * 4, (P0[:, 2] - LO[2]) * 4, -s * P0[:, 1], _g, w_, h_)
        y = np.full(w_ * h_, np.nan)
        k = np.flatnonzero(i >= 0)
        y[k] = (P0[_g[i[k]], 1] * l[k]).sum(1)
        side.append(y.reshape(h_, w_).T)
    top, bot = side
    for a in (top, bot):                                                          # the wrist goes on as it ends
        j = int((693 - LO[0]) * 4)
        a[:j] = a[j]
    ok = np.isfinite(top) & np.isfinite(bot)
    Y = LO[1] + np.arange(n[1])
    occ = np.zeros(tuple(n), 'f4')
    for a in range(4):
        for b in range(4):
            t, o = top[a::4, b::4][:n[0], :n[2]], bot[a::4, b::4][:n[0], :n[2]]
            c = np.clip(np.minimum(np.nan_to_num(t, nan=-99)[:, None] - Y[None, :, None] + .5, Y[None, :, None] - np.nan_to_num(o, nan=99)[:, None] + .5), 0, 1)
            occ += (c / 16).astype('f4')
    # distance from the filled volume (as in hand_fit.from_mesh)
    full = occ > .5

    def far(a, reach=16):
        d = np.where(a, 0.0, 1e6).astype('f4')
        for ax in range(3):
            e = d.copy()
            for k in range(1, reach + 1):
                for q in (k, -k):
                    r = np.roll(d, q, ax)
                    r[tuple(slice(None) if j != ax else (slice(0, q) if q > 0 else slice(q, None)) for j in range(3))] = 1e6
                    np.minimum(e, r + k * k, out=e)
            d = e
        return np.sqrt(np.minimum(d, reach * reach))
    g = far(full) - far(~full)
    g = np.where(g > 0, g - .5, g + .5)
    for ax in range(3):
        g = blur1(g, 3.2, ax)
    return g


_G = None


def palm(p):
    global _G
    if _G is None:
        c = V.A + '/work/palm.npy'
        if not os.path.exists(c):
            np.save(c, _palm())
        _G = np.load(c)
    f = np.clip(p - LO, 0, np.array(_G.shape) - 1.001)
    i = f.astype(int)
    t = f - i
    d = 0.0
    for c in range(8):
        o = np.array([c & 1, c >> 1 & 1, c >> 2])
        d = d + _G[tuple((i + o).T)] * np.prod(np.where(o, t, 1 - t), 1)
    return d


def _rings():
    """The bare forearm's rings in the game's model: by x the radius round the middle line, in 48 directions."""
    B = V.load(V.STOCK + 'FPV_hands.4ds')
    P = B['v'][np.unique(B['f'][B['m'] == 1]), :3] * 1e3
    P = P[P[:, 0] > 0]
    out = []
    th = np.linspace(-np.pi, np.pi, 49)[:-1]
    for x in (357.5, 538.0, 690.5):
        q = np.unique(P[np.abs(P[:, 0] - x) < 1.6][:, 1:].round(2), axis=0)
        c = (q.max(0) + q.min(0)) / 2
        a = np.arctan2(q[:, 0] - c[0], q[:, 1] - c[1])
        o = np.argsort(a)
        a, k = a[o], np.hypot(*(q - c).T)[o]
        R = np.interp(th, np.r_[a - 2 * np.pi, a, a + 2 * np.pi], np.tile(k, 3))
        R = sum(np.roll(R, j) * w for j, w in zip(range(-6, 7), np.exp(-(np.arange(-6, 7) / 3.0) ** 2) / np.exp(-(np.arange(-6, 7) / 3.0) ** 2).sum())) + .5     # round, not twelve-cornered
        out.append((x, c, R))
    return out


_R = _rings()


def forearm(p):
    """Distance to the forearm: the game's rings, joined smoothly, a little muscle below the elbow, the two wrist bones."""
    x = p[:, 0]
    X = [q[0] for q in _R]
    t = np.clip((x - X[0]) / (X[-1] - X[0]), 0, 1)
    tm = (X[1] - X[0]) / (X[-1] - X[0])
    L = [(t - tm) * (t - 1) / tm, t * (t - 1) / (tm * (tm - 1)), t * (t - tm) / (1 - tm)]              # a parabola through the three rings
    c = sum(np.outer(w, q[1]) for w, q in zip(L, _R))
    q = p[:, 1:] - c
    r = np.hypot(*q.T) + 1e-6
    a = np.arctan2(q[:, 0], q[:, 1])
    k = (a + np.pi) / (2 * np.pi) * 48
    i = np.floor(k).astype(int) % 48
    u = k - np.floor(k)
    R = sum(w * (z[2][i] * (1 - u) + z[2][(i + 1) % 48] * u) for w, z in zip(L, _R))
    d = r - R - 1.2 * bell(x - 455, 60)
    for m, h in (((676., 15.0, -24.0), 1.3), ((684., 12.0, 20.0), .6)):           # head of the ulna at the little finger's side, the radius at the thumb's
        d = d - h * bell(np.linalg.norm(p - m, axis=1), 8.0)
    return d - .45 * bell(p[:, 2] - 2, 2.2) * (p[:, 1] < -6) * ss(x, 600, 650) * (1 - ss(x, 690, 702)) - .35 * bell(p[:, 2] + 6, 2.0) * (p[:, 1] < -6) * ss(x, 600, 650) * (1 - ss(x, 690, 702))


def field(p):
    x = p[:, 0]
    d = np.empty(len(p))
    a = x < 688
    d[a] = forearm(p[a])
    b = ~a
    if b.any():
        t = ss(x[b], 688, 708)
        h = _hand(p[b])
        d[b] = np.where(t < 1, forearm(p[b]) * (1 - t) + h * t, h)
    return d


def _hand(p):
    d = palm(p) - .35
    # the palm ends at the webs: beyond them only the fingers
    web = np.interp(p[:, 2], [-60, -38, -33, -10, 8, 22, 30, 60], [770, 771, 779, 781, 781, 772, 748, 742])
    d = d + 6.0 * ss(p[:, 0], web, web + 10.0 + 8.0 * ss(p[:, 2], 18, 30))
    y = p[:, 1]
    # knuckles, the valleys between them, tendons on the back
    for f in F[1:]:
        j = f.J[0] + f.up * 6.0 + f.d * 1.5
        d = d - .9 * bell(np.linalg.norm((p - j) * [1, .6, 1.1], axis=1), 6.5) * (y > j[1] - 6)
        w = np.array([684.0, 0, -4.0 + (f.J[0][2] + 14) * .28])
        a = f.J[0] - [4, 0, 0]
        t = np.clip((p[:, 0] - w[0]) / (a[0] - w[0]), 0, 1)
        z = w[2] + (a[2] - w[2]) * t
        d = d - .40 * bell(p[:, 2] - z, 2.4) * ss(p[:, 0], 694, 715) * (1 - ss(p[:, 0], a[0] - 2, a[0] + 8)) * (y > 0)
    for a, b in zip(F[1:-1], F[2:]):
        m = (a.J[0] + b.J[0]) / 2 + [3, 6, 0]
        d = d + .5 * bell(np.linalg.norm((p - m) * [.7, .5, 1.2], axis=1), 5.0)
    e = None
    for f in F:
        x = f.dist(p)
        e = x if e is None else np.minimum(e, x)
    return smin(d, e, 4.5)


def grid(step, LO=ALO, HI=AHI):
    n = np.ceil((HI - LO) / step).astype(int) + 1
    ax = [LO[i] + np.arange(n[i]) * step for i in range(3)]
    D = np.empty(tuple(n), 'f4')
    for i, x in enumerate(ax[0]):
        q = np.stack(np.meshgrid([x], ax[1], ax[2], indexing='ij'), -1).reshape(-1, 3)
        D[i] = field(q).reshape(n[1], n[2])
    return D, ax


def nets(D, ax, step):
    """Surface nets: one point per cell the surface runs through, two triangles per crossed edge."""
    s = D < 0
    c = [D[i:D.shape[0] - 1 + i, j:D.shape[1] - 1 + j, k:D.shape[2] - 1 + k] for i in (0, 1) for j in (0, 1) for k in (0, 1)]
    cs = sum((x < 0).astype(int) for x in c)
    on = (cs > 0) & (cs < 8)
    I = np.argwhere(on)
    num = np.full(on.shape, -1)
    num[on] = np.arange(len(I))
    val = np.stack([x[on] for x in c], 1)
    O = np.array([(i, j, k) for i in (0, 1) for j in (0, 1) for k in (0, 1)], float)
    acc, cnt = np.zeros((len(I), 3)), np.zeros(len(I))
    for a in range(8):
        for b in range(a + 1, 8):
            if np.abs(O[a] - O[b]).sum() == 1:
                k = (val[:, a] < 0) != (val[:, b] < 0)
                t = val[k, a] / (val[k, a] - val[k, b])
                acc[k] += O[a] + (O[b] - O[a]) * t[:, None]
                cnt[k] += 1
    P = np.array([ax[i][0] for i in range(3)]) + (I + acc / cnt[:, None]) * step
    T = []
    for d in range(3):
        u, v = (d + 1) % 3, (d + 2) % 3
        a = np.moveaxis(s, (d, u, v), (0, 1, 2))
        n = np.moveaxis(num, (d, u, v), (0, 1, 2))
        x = a[:-1, 1:-1, 1:-1] != a[1:, 1:-1, 1:-1]
        q = np.argwhere(x)
        i, j, k = q[:, 0], q[:, 1] + 1, q[:, 2] + 1
        A_, B, C_, E = n[i, j - 1, k - 1], n[i, j, k - 1], n[i, j, k], n[i, j - 1, k]
        fl = a[i, j, k]
        Q = np.where(fl[:, None], np.stack([A_, B, C_, E], 1), np.stack([A_, E, C_, B], 1))
        T += [Q[:, (0, 1, 2)], Q[:, (0, 2, 3)]]
    T = np.vstack(T)
    return P, T[(T >= 0).all(1)]


def grad(p, e=.5):
    return unit(np.stack([field(p + np.eye(3)[i] * e) - field(p - np.eye(3)[i] * e) for i in range(3)], 1))


def mesh(step=.8):
    D, ax = grid(step)
    P, T = nets(D, ax, step)
    keep = (P[T][:, :, 0] > 357.6).all(1)
    T = T[keep]
    u = np.unique(T)
    n = np.full(len(P), -1)
    n[u] = np.arange(len(u))
    return P[u], n[T]


if __name__ == '__main__':
    import time
    t = time.time()
    P, T = mesh(float(sys.argv[1]) if len(sys.argv) > 1 else .8)
    N = grad(P)
    # the skin's direction from the mesh itself where the field is too fine for it (the very tips)
    c = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]])
    M = np.zeros_like(P)
    for i in range(3):
        np.add.at(M, T[:, i], c)
    M = unit(M)
    if (M * N).sum() < 0:
        T, M = T[:, ::-1], -M
    back, keep = N[:, 1].copy(), np.where(P[:, 0] < 672, 0.0, .10)
    near = np.full(len(P), 1e9)
    for f in F:                                                                   # back or palm: seen from the finger it belongs to; K = how much to keep when reducing
        q, a, b, w, h, bey, _ = f.local(P)
        r = np.hypot(a / w, b / h) + bey
        k = (r < near) & (r < 1.35) & (q > (6 if f.n else 10))
        near[k] = r[k]
        back[k] = (b / h)[k] + .15
        m, e = f.nailmask(q, a, w, .7)
        keep[k] = np.where((q[k] > f.nail[0] - 3), np.where(b[k] > -.1 * h[k], .60, .38), .20)
        N[k & (q > f.L - 1.6)] = M[k & (q > f.L - 1.6)]
    np.savez(V.A + '/work/hand_high.npz', P=P, T=T, N=N, D=back, K=keep)
    print('points', len(P), 'triangles', len(T), round(time.time() - t, 1), 's')
