"""skin.py [size] : paints the hand's skin into work/hand_skin.png for work/low_hand.npz. All ours: no picture of a hand is used, only the game's colour range.
Everything is worked out on the hand itself in millimetres (creases follow the joints, tendons the bones), then laid into the texture."""
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import hand as H
import view as V
import close as C
import paint as PT
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
W = V.A + '/work/'
SZ = int(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[0].endswith('skin.py') and sys.argv[1].isdigit() else 2048
ss, bell = H.ss, H.bell
rgb = lambda *a: np.array(a, float)


def par(f, p, n=10):
    with ThreadPoolExecutor(n) as ex:
        return np.concatenate(list(ex.map(f, np.array_split(p, n * 3))))


def noise(p, mm, seed=0):
    """-1..1, patches about mm wide."""
    return par(lambda q: PT.noise(q * 1e-3, 1000.0 / mm, seed), p) * 2 - 1


def fbm(p, mm, k=3, seed=0):
    return sum(noise(p, mm / 2 ** i, seed + i) * .5 ** i for i in range(k)) / sum(.5 ** i for i in range(k))


def cells(q, size, seed=0):
    """Distance to the border between irregular cells in the plane, 0 on the border (skin's small lozenges)."""
    g = q / size
    i = np.floor(g).astype(int)
    d1, d2 = np.full(len(q), 9.0), np.full(len(q), 9.0)
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            c = i + [a, b]
            h = np.sin(c @ [127.1, 311.7] + seed) * 43758.5453
            k = np.sin(c @ [269.5, 183.3] + seed) * 43758.5453
            o = c + np.stack([h - np.floor(h), k - np.floor(k)], 1) * .9
            d = np.hypot(*(g - o).T)
            n = d < d1
            d2 = np.where(n, d1, np.minimum(d2, d))
            d1 = np.where(n, d, d1)
    return (d2 - d1) * size


def polyline(p, L, closest=False):
    """Distance in the plane (x, z) to a smooth line through points L, and how far along (0..1)."""
    L = np.array(L, float)
    for _ in range(3):                                                           # rounded
        L = np.vstack([L[:1], np.stack([L[:-1] * .75 + L[1:] * .25, L[:-1] * .25 + L[1:] * .75], 1).reshape(-1, 2), L[-1:]])
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(L, axis=0).T))]
    b, t = np.full(len(p), 1e9), np.zeros(len(p))
    for i in range(len(L) - 1):
        d = L[i + 1] - L[i]
        u = np.clip((p - L[i]) @ d / (d @ d + 1e-12), 0, 1)
        r = np.hypot(*(p - L[i] - u[:, None] * d).T)
        k = r < b
        b[k] = r[k]
        t[k] = (s[i] + u[k] * (s[i + 1] - s[i])) / s[-1]
    return b, t


def paint(p, n, seed=0):
    """p in mm (right hand, resting pose), n = skin's direction. Gives colour 0..255."""
    N = len(p)
    up = n[:, 1].copy()
    F, ff = H.F, []
    near, who = np.full(N, 1e9), np.full(N, -1)
    for f in F:
        q = f.local(p)
        r = np.hypot(q[1] / q[3], q[2] / q[4]) + q[5]
        k = (r < near) & (r < 1.5) & (q[0] > (4 if f.n else 8))
        near[k], who[k] = r[k], f.n
        ff.append(q)
    s, a, b, L = np.full(N, -99.0), np.zeros(N), np.zeros(N), np.full(N, 99.0)
    for f, q in zip(F, ff):
        k = who == f.n
        s[k], a[k], b[k], L[k] = q[0][k], (q[1] / q[3])[k], (q[2] / q[4])[k], f.L - q[0][k]
        t = ss(s[k], 4 if f.n else 8, 20)
        up[k] = (n[k] @ f.up) * t + n[k][:, 1] * (1 - t)
    back = ss(up, -.35, .35)                                                     # 1 = back of the hand
    inner = (1 - back) * (1 - ss(p[:, 0], 680, 712))                             # the inside of the forearm: lighter than the back, no palm
    palm = 1 - back - inner
    h = np.zeros(N)                                                              # height, mm: only for light and dirt in the hollows
    n1, n2, n3, n4 = fbm(p, 14, 3, 1), fbm(p, 5, 3, 7), fbm(p, 1.6, 2, 11), noise(p, .55, 21)
    # ---- small structure
    warp = np.stack([noise(p, 3.0, 31), noise(p, 3.0, 32)], 1) * .5
    xz = p[:, [0, 2]] * [1.0, .8] + warp
    c1 = cells(xz, 1.25, 3.0)
    c2 = cells(xz * [1, 1.1] + 40, .62, 8.0)
    h -= (back + inner * .7) * (.085 * bell(c1, .17) + .035 * bell(c2, .10)) * (.75 + .5 * n2)
    # the ridges of palm and fingertips: fine lines that bend round the pads
    ph = p[:, 0] * .55 + p[:, 2] * .85 + 3.0 * n1 + 1.0 * n2
    k = who >= 0
    fin = np.where(who >= 0, ss(s, 6, 16), 0.0)                                  # 0 on the palm, 1 on the free finger
    ph[k] = np.where(L[k] < 14, np.hypot(L[k] - 7.5, a[k] * 7.0) * 1.0, s[k]) * fin[k] + ph[k] * (1 - fin[k]) + .5 * n2[k]
    h -= palm * .035 * (.5 + .5 * np.cos(ph * 2 * np.pi / .62)) * (.6 + .4 * n3)
    # ---- creases
    red = np.zeros(N)
    line = np.zeros(N)
    for f in F:
        k = np.flatnonzero(who == f.n)
        if not len(k):
            continue
        S, A, Bk, Pm = s[k], a[k], back[k], palm[k]
        wob = .55 * n2[k] + .25 * n3[k]
        for i, j in enumerate(f.js[:-1]):
            if i == 0 and f.n:                                                   # where the finger leaves the palm
                e = f.js[0] + (15.5 if f.n != 4 else 12.5)
                for o, d in ((0, .17), (1.7, .09)):
                    line[k] += Pm * d * bell(S - e - o - wob * 1.3 - 1.2 * A ** 2, .36) * (.7 + .5 * n2[k])
                continue
            last = i == len(f.js) - 2
            # palm side: one or two clean lines
            for o, d in (((-.4, .20), (.9, .06)) if last else ((-.9, .19), (.9, .13), (2.2, .05))):
                line[k] += Pm * d * bell(S - j - o - wob * 1.2 + .8 * A ** 2, .34) * (.7 + .5 * n2[k])
            # back: a fan of short wrinkles, bowed away from the joint, fading to the sides
            m = 6 if not last else 4
            for t in range(m):
                o = (t - (m - 1) / 2)
                q = S - j - o * (1.45 if not last else 1.25) * (1 - .42 * (A * 1.1) ** 2) - wob * (1.3 + .5 * (t % 2)) - .35 * noise(p[k], 6.0, 40 + t)
                line[k] += Bk * (.20 if not last else .11) * (1 - .15 * abs(o)) * bell(q, .22 + .10 * (t % 3)) * bell(A - .12 * (t % 3 - 1), .60) * np.clip(.55 + .75 * noise(p[k], 3.0, 50 + t), 0, 1.2)
            red[k] += Bk * (.45 if not last else .20) * bell(S - j, 5.0) * bell(A, .8)
    # knuckles
    for f in F[1:]:
        j = f.J[0] + [1.5, 0, 0]
        r = np.hypot((p[:, 0] - j[0]) * .9, p[:, 2] - j[2])
        red += back * .35 * bell(r, 8.0)
        for t in range(4):
            line += back * .10 * bell(p[:, 0] - j[0] - (t - 1.5) * 2.0 - .8 * n2 - .02 * (p[:, 2] - j[2]) ** 2 * np.sign(t - 1.5), .32) * bell(p[:, 2] - j[2], 5.5) * (.6 + .5 * noise(p, 5.0, 60 + t))
    # lines of the palm (x along the hand, z towards the thumb)
    q = p[:, [0, 2]] + np.stack([n2, n3], 1) * .7
    onp = palm * (1 - fin)
    for Lp, w, d in (([(757, -50), (757, -34), (762, -18), (771, -4)], .55, .42),                          # heart
                     ([(752, 24), (747, 8), (740, -14), (733, -34)], .50, .38),                             # head
                     ([(753, 25), (744, 14), (730, 7), (714, 3), (700, 3)], .55, .45),                      # life
                     ([(708, -6), (728, -9), (748, -12)], .40, .16), ([(745, -50), (741, -40)], .3, .2), ([(764, -26), (769, -14), (768, -2)], .3, .14),
                     ([(720, 14), (729, 24)], .3, .12), ([(712, 16), (722, 27)], .3, .10), ([(735, -20), (742, -30)], .3, .10)):
        r, t = polyline(q, Lp)
        line += onp * d * .55 * (bell(r, w * .8) * .75 + bell(r, w * 2.6) * .35) * ss(t, 0, .22) * (1 - ss(t, .6, 1.0)) * np.clip(.8 + .5 * n2, .3, 1.2)
    for o in (0, 3.2):                                                           # bracelets at the wrist
        line += palm * .10 * bell(p[:, 0] - 694 - o - 1.4 * n2, .5)
    line = np.clip(line, 0, .6)
    # many faint lines all over the palm
    for t in range(3):
        v = p[:, 0] * (.35 + .4 * t) + p[:, 2] * (.9 - .55 * t) + 2.5 * n1 + .8 * n2
        w = np.abs(((v / (5.5 + 1.7 * t) + .5) % 1) - .5) * (5.5 + 1.7 * t)
        line += palm * .05 * bell(w, .22) * ss(noise(p, 7.0, 140 + t), 0, .5)
    h -= line
    # ---- veins and tendons on the back
    vein = np.zeros(N)
    for Lp, w in (([(690, -20), (706, -17), (722, -24), (742, -31), (757, -34)], 1.35), ([(722, -24), (736, -18), (752, -15)], 1.1), ([(690, 6), (704, 2), (720, 6), (738, 5), (755, 3)], 1.35),
                  ([(720, 6), (731, -4), (746, -7)], .9), ([(704, 2), (712, -8), (722, -24)], .9), ([(690, 15), (708, 20), (726, 25)], 1.1),
                  ([(360, -10), (430, -22), (500, -14), (560, -24), (620, -16), (690, -20)], 1.7), ([(400, 22), (470, 12), (540, 16), (610, 6), (690, 6)], 1.6), ([(500, -14), (555, 0), (600, 6)], 1.2)):
        r, t = polyline(p[:, [0, 2]] + np.stack([n1, n1], 1) * 1.2, Lp)
        vein = np.maximum(vein, bell(r, w) * (1 - .6 * ss(t, .7, 1)))
    vein *= back * (1 - fin) * (.55 + .45 * n1)
    h += .10 * np.clip(vein, 0, 1)
    # ---- colour
    c = rgb(163, 122, 95) * back[:, None] + rgb(184, 134, 112) * palm[:, None] + rgb(176, 132, 104) * inner[:, None]
    c += (n1 * 6)[:, None] * [1, .8, .6] + (n2 * 6)[:, None] * [1.0, .6, .5] + (n3 * 3.5)[:, None]
    mott = ss(fbm(p, 7, 2, 90), -.1, .7)
    c += (palm * mott * .8 + back * mott * .35)[:, None] * [9, -5, -4]            # uneven blood under the skin
    c += np.clip(red, 0, 1)[:, None] * [12, -11, -10]
    tip = (who >= 0) * ss(-L, -13, -4)
    c += (tip * (.9 * palm + .5 * back))[:, None] * [9, -13, -10]
    web = onp * ss(p[:, 0], 752, 772)
    c += web[:, None] * [6, -3, -4]
    c += (np.clip(vein, 0, 1) * .8)[:, None] * [-17, -5, 0]
    c += (back * ss(noise(p, 1.9, 77), .80, .95) * ss(noise(p, 25, 78), -.2, .4))[:, None] * [-26, -26, -22]      # a few freckles
    # ---- hollows dark, ridges light; light from the back of the hand
    c *= (1 + np.clip(h, -.5, .3) * .62 + .010 * n4)[:, None]
    c = c * (1 - .20 * np.clip(line * 2.2, 0, 1)[:, None] * [.35, .95, 1.0])
    occ = np.clip((np.minimum(par(H.field, p + n * 5.0), 5.0) / 5.0), 0, 1)       # between the fingers
    c *= (.74 + .26 * occ)[:, None] ** [.8, 1.05, 1.1]
    # ---- nails
    for f in F:
        k = np.flatnonzero((who == f.n) & (up > .05) & (L < 17))
        S, _, B, w = ff[f.n][0][k], None, ff[f.n][2][k], ff[f.n][3][k]
        Ax = ff[f.n][1][k]
        _, q = f.nailmask(S, Ax, w, .3)
        s0, s1 = f.nail
        m, e = 1 - ss(q, .975, 1.0), (s1 - S)
        x = Ax / (f.wn * f.nw)
        col = np.tile(rgb(176, 126, 106), (len(k), 1)) + (noise(p[k] * [1, 1, 1], 3.0, 81) * 4)[:, None]
        col += (.5 * np.cos(x * 34) + .5 * noise(p[k] * [.12, 1, 1], .7, 83))[:, None] * 2.4                 # fine ridges lengthwise
        moon = 1 - ss(np.hypot((S - s0 + .6) / (3.4 if f.n == 0 else 2.6), x / .72), .75, 1.05)
        col += (moon * (.9 if f.n < 3 else .5))[:, None] * [8, 13, 12]
        free = ss(-e - .54 * x ** 2, -.95, -.55)                             # the white edge
        col = col * (1 - free[:, None]) + rgb(172, 152, 122) * free[:, None]
        col *= (1 + .10 * bell(x + .28, .26) * (1 - free) - .20 * np.abs(x) ** 3 + .05 * n2[k])[:, None]                    # shine, darker towards the sides
        dirt = bell(e - .15, .30) * .85 + bell(e - .95 - .5 * x ** 2, .25) * .45 + bell(q - .97, .035) * .35
        col *= (1 - .55 * np.clip(dirt * (.7 + .5 * n2[k]), 0, 1))[:, None]
        rim = bell(q - 1.015, .032) * .36 + bell(q - 1.08, .06) * .14             # the fold round it
        cut = bell(q - 1.13, .07) * (S < s0 + 2) * .5                             # skin over the root, lighter
        c[k] = c[k] * (1 - rim[:, None] * [.75, 1.0, 1.0]) + (cut * 14)[:, None]
        c[k] = c[k] * (1 - m[:, None]) + col * m[:, None]
    c *= [.955, .99, .955]                                                       # nearer to the game's faces, less pink
    # ---- a soldier's hands: grime in the creases and in patches
    g = ss(fbm(p, 30, 4, 120), -.1, .7) * .34 + ss(fbm(p, 2.2, 2, 130), .1, .8) * ss(n1, -.2, .5) * .30 + np.clip(line * 1.6, 0, 1) * .55 * (.6 + .4 * n1)
    g = np.clip(g * (.55 + .45 * back), 0, .75)
    c = c * (1 - g[:, None] * .42) + rgb(72, 58, 44) * (g[:, None] * .20)
    return c


def maps(z, size, D=None):
    """For every texture pixel the place on the hand and the skin's direction."""
    P, F, uv = z['P'], z['F'], z['uv']
    Nn = H.grad(P)
    i, l = C._raster(uv[:, 0] * size, uv[:, 1] * size, np.zeros(len(P)), F, size, size)
    k = np.flatnonzero(i >= 0)
    T = F[i[k]]
    return k, (P[T] * l[k][:, :, None]).sum(1), H.unit((Nn[T] * l[k][:, :, None]).sum(1))


def bleed(im, on, n=12):
    """Colours carried over the borders of the pieces, so no seam shows."""
    im, on = im.copy(), on.copy()
    for _ in range(n):
        s, w = np.zeros_like(im), np.zeros(on.shape)
        for d in ((0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (1, -1), (-1, 1), (-1, -1)):
            o = np.roll(on, d, (0, 1))
            s += np.roll(im, d, (0, 1)) * o[..., None]
            w += o
        k = ~on & (w > 0)
        im[k] = s[k] / w[k][:, None]
        on |= k
    im[~on] = im[on].mean(0)
    return im


def hairs(z, im, size, count=430, seed=5):
    """Short fine hairs on the back of hand and fingers, drawn as thin strokes."""
    from PIL import ImageDraw
    rnd = np.random.default_rng(seed)
    P, F, uv = z['P'], z['F'], z['uv']
    N = H.grad(P)
    ar = np.linalg.norm(np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]), axis=1)
    mid, nn = P[F].mean(1), N[F].mean(1)
    wh = size if isinstance(size, tuple) else (size, size)
    dens = (.10 + (nn[:, 1] > .1)) * (.35 + ss(-mid[:, 2], -5, 40) * .9) * (1 - ss(mid[:, 0], 752, 764)) if isinstance(size, tuple) else (nn[:, 1] > .25) * (.35 + ss(-mid[:, 2], -5, 40) * .9) * (1 - ss(mid[:, 0], 752, 764))
    for f in H.F[1:]:                                                            # a few on the first bone of each finger
        s = (mid - f.J[0]) @ f.d
        r = np.linalg.norm(mid - f.J[0] - s[:, None] * f.d, axis=1)
        dens = np.where((s > 12) & (s < f.js[1] - 6) & (r < 14) & (nn[:, 1] > .5), .9, dens)
    w = ar * dens
    big = Image.new('L', (wh[0] * 2, wh[1] * 2), 0)
    d = ImageDraw.Draw(big)
    for t in rnd.choice(len(F), count, p=w / w.sum()):
        b = rnd.dirichlet([1, 1, 1])
        A = np.linalg.pinv((P[F[t]][1:] - P[F[t]][0]).T)                           # from the skin to the texture
        J = (uv[F[t]][1:] - uv[F[t]][0]).T @ A
        q = b @ uv[F[t]]
        a = np.radians(rnd.normal(-38, 16))                                       # towards the little finger and the fingertips
        g = np.array([np.cos(a), 0, np.sin(a)])
        g -= nn[t] * (g @ nn[t])
        ln, bend = rnd.uniform(2.2, 5.0), rnd.normal(0, .35)
        pts = [q]
        for k in range(5):
            g2 = g + np.cross(nn[t], g) * bend * k / 5
            pts.append(pts[-1] + J @ (g2 * ln / 5))
        d.line([(x * wh[0] * 2, y * wh[1] * 2) for x, y in pts], fill=int(rnd.uniform(70, 150)), width=1)
    m = np.asarray(big.resize(wh, Image.BOX), float)[..., None] / 255
    return im * (1 - m * 1.1) + rgb(62, 44, 32) * m * 1.1


def fore(size=(1024, 2048)):
    """The bare forearm's texture, 1024 round and 2048 along; the same paint, so nothing shows at the wrist."""
    import arms as AR
    z = np.load(W + 'low_hand.npz')
    P, N, uv, F = AR.bare(z)
    w, h = size
    i, l = C._raster(uv[:, 0] * w, uv[:, 1] * h, np.zeros(len(P)), F, w, h)
    k = np.flatnonzero(i >= 0)
    T = F[i[k]]
    c = np.zeros((w * h, 3))
    c[k] = paint((P[T] * l[k][:, :, None]).sum(1), H.unit((N[T] * l[k][:, :, None]).sum(1)))
    on = np.zeros(w * h, bool)
    on[k] = True
    im = bleed(c.reshape(h, w, 3), on.reshape(h, w), 8)
    q = dict(P=P, F=F, uv=uv * [1, 1])
    im = hairs(q, im, size, 1500, 9)
    Image.fromarray(np.clip(im, 0, 255).astype('u1')).save(W + 'fore_skin.png')
    print('forearm', size, 'mean', c[k].mean(0).round())


def main():
    import time
    t = time.time()
    z = np.load(W + 'low_hand.npz')
    k, p, n = maps(z, SZ)
    c = np.zeros((SZ * SZ, 3))
    c[k] = paint(p, n)
    on = np.zeros(SZ * SZ, bool)
    on[k] = True
    im = bleed(c.reshape(SZ, SZ, 3), on.reshape(SZ, SZ))
    im = hairs(z, im, SZ)
    Image.fromarray(np.clip(im, 0, 255).astype('u1')).save(W + 'hand_skin.png')
    print('skin', SZ, 'mean', c[k].mean(0).round(), round(time.time() - t, 1), 's')


if __name__ == '__main__':
    fore() if sys.argv[1:] == ['fore'] else main()
