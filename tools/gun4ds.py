"""gun4ds.py : take a .4ds apart into frames, meshes and materials, edit the meshes, write it again; plus simple shapes (loft) for new parts.
A mesh level is [distance, vertices (x y z nx ny nz u v), faces, material number of each face (1-based)]."""
import os, struct, sys
import numpy as np
import fmt_4ds as Q


class Gun:
    def __init__(s, path):
        d = open(path, 'rb').read(); s.path = path; r = Q.R(d); r.skip(14); s.head = d[:14]; s.mats = []
        for _ in range(r.take('H')): p = r.p; m = Q.material(r); s.mats.append([d[p:r.p], m['diffuse']])
        m = Q.parse(d); assert m['trailing'] == 0; at = [n['at'] for n in m['nodes']] + [len(d) - 1]; s.tail = d[-1:]; s.nodes = []
        for n, a, b in zip(m['nodes'], at, at[1:]):
            r = Q.R(d); r.p = a + 1 + (3 if n['frame'] == 'visual' else 0); par = r.take('H'); trs = r.p; r.skip(45); r.s8(); r.s8(); e = r.p; mesh = None
            if n.get('visual') == 'object':
                assert r.take('H') == 0, 'shared mesh'; mesh = []
                for _ in range(r.take('B')):
                    ds = r.take('f'); assert r.take('I') == 0; nv = r.take('H'); assert nv != 0xFFFF
                    v = np.frombuffer(d, '<f4', nv * 8, r.p).reshape(-1, 8).astype(float); r.skip(nv * 32); F = [np.zeros((0, 3), int)]; M = [np.zeros(0, int)]
                    for _ in range(r.take('B')): nf = r.take('H'); F.append(np.frombuffer(d, '<u2', nf * 3, r.p).reshape(-1, 3).astype(int)); r.skip(nf * 6); M.append(np.full(nf, r.take('H')))
                    mesh.append([ds, v, np.vstack(F), np.concatenate(M)])
                assert r.p == b
            s.nodes.append(dict(name=n['name'], parent=par, vis=n['frame'] == 'visual', trs=list(struct.unpack_from('<10f', d, trs)), pre=d[a:a + 1 + (3 if n['frame'] == 'visual' else 0)], mid=d[trs + 40:trs + 45], props=n['props'], mesh=mesh, raw=d[e:b]))

    def node(s, name): return next(n for n in s.nodes if n['name'].lower() == name.lower())

    def material(s, tex):
        """Number of the first material with this texture; a copy of material 1 with it when there is none."""
        for i, (_, t) in enumerate(s.mats):
            if t.lower() == tex.lower(): return i + 1
        raw, t = s.mats[0]; k = raw.index(bytes([len(t)]) + t.encode()); s.mats.append([raw[:k] + bytes([len(tex)]) + tex.encode() + raw[k + 1 + len(t):], tex]); return len(s.mats)

    def drop(s, name):
        i = next(k for k, n in enumerate(s.nodes) if n['name'].lower() == name.lower()) + 1; assert all(n['parent'] != i for n in s.nodes), name; del s.nodes[i - 1]
        for n in s.nodes: n['parent'] -= n['parent'] > i

    def write(s, path):
        o = s.head + struct.pack('<H', len(s.mats)) + b''.join(m[0] for m in s.mats) + struct.pack('<H', len(s.nodes))
        for n in s.nodes:
            o += n['pre'] + struct.pack('<H10f', n['parent'], *n['trs']) + n['mid'] + bytes([len(n['name'])]) + n['name'].encode() + bytes([len(n['props'])]) + n['props'].encode('latin-1')
            if n['mesh'] is None: o += n['raw']; continue
            o += struct.pack('<HB', 0, len(n['mesh']))
            for ds, v, f, m in n['mesh']:
                assert len(v) < 65535; u = [k for k in np.unique(m)]; o += struct.pack('<fIH', ds, 0, len(v)) + v.astype('<f4').tobytes() + struct.pack('<B', len(u))
                for k in u: g = f[m == k].astype('<u2'); o += struct.pack('<H', len(g)) + g.tobytes() + struct.pack('<H', int(k))
        open(path, 'wb').write(o + s.tail); assert Q.parse(o + s.tail)['trailing'] == 0


def parts(v, f):
    """Number of the connected part each vertex belongs to (points in the same place count as one)."""
    _, k = np.unique(np.round(v[:, :3], 5), axis=0, return_inverse=True); k = k.ravel(); p = list(range(k.max() + 1))
    def r(a):
        while p[a] != a: p[a] = p[p[a]]; a = p[a]
        return a
    for a, b, c in k[f]: a = r(a); p[r(b)] = a; p[r(c)] = a
    return np.array([r(i) for i in k])


def boxes(v, c): return {q: np.r_[v[c == q, :3].min(0), v[c == q, :3].max(0)] for q in np.unique(c)}


def clean(v, f, m, keep):
    """Only the faces in keep, and the points they use."""
    f, m = f[keep], m[keep]; u, i = np.unique(f, return_inverse=True); return v[u], i.reshape(f.shape), m


def join(*ms):
    V, F, M, n = [], [], [], 0
    for v, f, m in ms: V.append(v); F.append(np.asarray(f) + n); M.append(m); n += len(v)
    return np.vstack(V), np.vstack(F), np.concatenate(M)


def fit(a, b):
    """The rotation + scale (4x3) that takes points a to b, from parts both models share."""
    A = np.c_[a, np.ones(len(a))]; X, *_ = np.linalg.lstsq(A, b, rcond=None); return X, np.abs(A @ X - b).max()


def shared(va, fa, vb, fb):
    ca, cb = parts(va, fa), parts(vb, fb); A = {}; B = {}
    for c, D in ((ca, A), (cb, B)):
        for q in np.unique(c): D.setdefault(int((c == q).sum()), []).append(q)
    k = [n for n in A if n > 40 and len(A[n]) == 1 and len(B.get(n, [])) == 1]; P = {n: (va[ca == A[n][0], :3], vb[cb == B[n][0], :3]) for n in k}
    for _ in range(8):                                                          # parts that were moved on their own in one of the models do not count
        X, _e = fit(np.vstack([P[n][0] for n in k]), np.vstack([P[n][1] for n in k])); E = {n: np.abs(np.c_[P[n][0], np.ones(len(P[n][0]))] @ X - P[n][1]).max() for n in k}
        if max(E.values()) < .0012 or len(k) < 7: break
        k.remove(max(E, key=E.get))
    return X, max(E.values()), len(k)


def move(v, X):
    o = v.copy(); o[:, :3] = v[:, :3] @ X[:3] + X[3]; n = v[:, 3:6] @ np.linalg.inv(X[:3]).T; o[:, 3:6] = n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-12); return o


def inverse(X): R = np.linalg.inv(X[:3]); return np.vstack([R, -X[3] @ R])


def ring(a, b, n, N, th=None):
    """N + 1 points round a cross-section, evenly spaced, from the front (+b) round and back to it; and how far each is from front (0) to back (1)."""
    t = np.linspace(0, 2 * np.pi, 1441) + np.pi / 2; e = 2. / n; q = np.c_[np.sign(np.cos(t)) * np.abs(np.cos(t)) ** e, np.sign(np.sin(t)) * np.abs(np.sin(t)) ** e]
    la, lb = np.linalg.norm(a), np.linalg.norm(b); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q * (la, lb), axis=0), axis=1))]; u = np.linspace(0, d[-1], N + 1); return np.c_[np.interp(u, d, q[:, 0]), np.interp(u, d, q[:, 1])], 1 - np.abs(1 - 2 * u / d[-1])


def skin(P, C, uv, mat, V, ends=(1, 1)):
    """A smooth body from rings of points P[section, point] (first point = last) round the centres C, closed at the ends."""
    N = P.shape[1] - 1; S = len(P); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; L /= L[-1]
    dt = np.zeros_like(P); w = P[:, :-1]; dt[:, :-1] = np.roll(w, -1, 1) - np.roll(w, 1, 1); dt[:, -1] = dt[:, 0]; dl = np.gradient(P, L, axis=0)
    n = np.cross(dt, dl); n /= np.linalg.norm(n, axis=2, keepdims=True) + 1e-12; n *= np.sign(((P - C[:, None]) * n).sum(2).mean()); u0, u1, v0, v1 = uv
    U = u0 + (u1 - u0) * np.repeat(L[:, None], N + 1, 1); W = v0 + (v1 - v0) * np.repeat(np.asarray(V)[None], S, 0); v = np.concatenate([P, n, U[..., None], W[..., None]], 2).reshape(-1, 8)
    f = [t for i in range(S - 1) for j in range(N) for a in [i * (N + 1) + j] for t in ([a, a + 1, a + N + 2], [a, a + N + 2, a + N + 1])]; vs, fs, k = [v], [np.array(f)], len(v)
    for e, i in ((0, 0), (1, -1)):
        if not ends[e]: continue
        d = C[0] - C[1] if e == 0 else C[-1] - C[-2]; d = d / np.linalg.norm(d); r = P[i, :N]; g = r - C[i]; ax = P[i, N // 4] - C[i]; bx = P[i, 0] - C[i]
        q = np.c_[r, np.repeat(d[None], N, 0), u0 + (u1 - u0) * (.5 + .4 * (g @ ax) / (ax @ ax + 1e-12)).clip(0, 1), v0 + (v1 - v0) * (.5 + .4 * (g @ bx) / (bx @ bx + 1e-12)).clip(0, 1)]; vs.append(np.vstack([q, np.r_[C[i], d, (u0 + u1) / 2, (v0 + v1) / 2]])); fs.append(np.array([[k + N, k + a, k + (a + 1) % N] for a in range(N)])); k += N + 1
    v, f = np.vstack(vs), np.vstack(fs); g = np.cross(v[f[:, 1], :3] - v[f[:, 0], :3], v[f[:, 2], :3] - v[f[:, 0], :3]); t = (g * v[f].mean(1)[:, 3:6]).sum(1); f[t < 0] = f[t < 0][:, ::-1]; ok = np.linalg.norm(g, axis=1) > 1e-12
    return v, f[ok], np.full(ok.sum(), mat)


def loft(secs, uv, mat, N=20, ends=(1, 1), groove=None):
    """A smooth body through cross-sections (centre, half axis a, half axis b, roundness 2 = ellipse .. 8 = box). uv = (u0, u1, v0, v1): u along the
    body, v from its front (+b) round to its back on both sides, so there is no seam. groove(length 0-1, sine) -> factor on b."""
    C = np.array([s[0] for s in secs], float); T = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; T /= T[-1]; P = []
    for s, t in zip(secs, T):
        a, b = np.array(s[1], float), np.array(s[2], float); q, V = ring(a, b, s[3], N); k = np.array([groove(t, x) for x in q[:, 1]]) if groove else 1.; P.append(np.array(s[0]) + q[:, :1] * a + (q[:, 1] * k)[:, None] * b)
    return skin(np.array(P), C, uv, mat, V, ends)


def cut(v, f, m, axis, at):
    """What lies above `at` on an axis; faces across it are cut."""
    V = [list(x) for x in v]; F, M = [], []; seen = {}
    def mid(a, b):
        k = (min(a, b), max(a, b))
        if k not in seen: t = (at - V[a][axis]) / (V[b][axis] - V[a][axis]); seen[k] = len(V); V.append([x + (y - x) * t for x, y in zip(V[a], V[b])])
        return seen[k]
    for t, q in zip(f, m):
        up = [V[i][axis] >= at for i in t]
        if not any(up): continue
        if all(up): F.append(list(t)); M.append(q); continue
        P = []
        for i in range(3):
            a, b = t[i], t[(i + 1) % 3]
            if up[i]: P.append(a)
            if up[i] != up[(i + 1) % 3]: P.append(mid(a, b))
        for i in range(1, len(P) - 1): F.append([P[0], P[i], P[i + 1]]); M.append(q)
    return clean(np.array(V), np.array(F), np.array(M), np.ones(len(F), bool))


def tube(path, r, uv, mat, N=10, bend=.012, steps=4, ends=(1, 1)):
    """A bent wire through the corner points of path, each corner rounded over `bend` metres."""
    P = [np.array(q, float) for q in path]; C = [P[0]]
    for a, b, c in zip(P, P[1:], P[2:]):
        u, w = a - b, c - b; k = min(bend, np.linalg.norm(u) * .45, np.linalg.norm(w) * .45); u, w = b + u / np.linalg.norm(u) * k, b + w / np.linalg.norm(w) * k; C += [(1 - t) ** 2 * u + 2 * t * (1 - t) * b + t * t * w for t in np.linspace(0, 1, steps)]
    C = np.array(C + [P[-1]]); d = np.gradient(C, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True); up = np.array((1., 0, 0)); S = []
    for c, t in zip(C, d): a = up - t * (up @ t); a /= np.linalg.norm(a); up = a; S.append((c, a * r, np.cross(t, a) * r, 2))
    return loft(S, uv, mat, N, ends)


def prism(poly, x0, x1, mat, edge=0.):
    """A flat plate: outline of (y, z) points, from x0 to x1, with its own flat normals; edge = how far the outline is drawn in on both faces (a small chamfer)."""
    P = np.array(poly, float); n = len(P); area = .5 * np.sum(P[:, 0] * np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1) * P[:, 1]); P = P if area > 0 else P[::-1]; m = P.mean(0); d = P - m; I = m + d * (1 - edge / (np.linalg.norm(d, axis=1, keepdims=True) + 1e-9)); V, F = [], []
    def add(q, nn): k = len(V); V.extend([[*a, *nn, 0, 0] for a in q]); return k
    for x, sx in ((x0, -1), (x1, 1)):
        k = add([(x, *q) for q in I], (sx, 0, 0)); F += ear(I, k)
    y = (min(x0, x1) + edge, max(x0, x1) - edge); lo, hi = min(x0, x1), max(x0, x1)
    for i in range(n):
        a, b = P[i], P[(i + 1) % n]; ia, ib = I[i], I[(i + 1) % n]; t = b - a; o = np.array((t[1], -t[0])); o = o / (np.linalg.norm(o) + 1e-12); k = add([(y[0], *a), (y[0], *b), (y[1], *b), (y[1], *a)], (0, *o)); F += [[k, k + 1, k + 2], [k, k + 2, k + 3]]
        if edge:
            for x, e, sx in ((lo, y[0], -1), (hi, y[1], 1)): nn = np.array((sx, *o)) / 2 ** .5; k = add([(x, *ia), (x, *ib), (e, *b), (e, *a)], nn); F += [[k, k + 1, k + 2], [k, k + 2, k + 3]]
    v, f = np.array(V), np.array(F); g = np.cross(v[f[:, 1], :3] - v[f[:, 0], :3], v[f[:, 2], :3] - v[f[:, 0], :3]); w = (g * v[f[:, 0], 3:6]).sum(1); f[w < 0] = f[w < 0][:, ::-1]; return v, f, np.full(len(f), mat)


def ear(P, k):
    """Triangles of a simple outline, corners numbered from k."""
    idx = list(range(len(P))); out = []; cr = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    while len(idx) > 3:
        for j in range(len(idx)):
            a, b, c = idx[j - 1], idx[j], idx[(j + 1) % len(idx)]
            if cr(P[a], P[b], P[c]) <= 0: continue
            if any(cr(P[a], P[b], P[q]) >= 0 and cr(P[b], P[c], P[q]) >= 0 and cr(P[c], P[a], P[q]) >= 0 for q in idx if q not in (a, b, c)): continue
            out.append([k + a, k + b, k + c]); idx.pop(j); break
        else: break
    out.append([k + q for q in idx[:3]]); return out


def zsec(z, x, y, hx, hy, n=2.): return ((x, y, z), (hx, 0, 0), (0, hy, 0), n)


def outward(v, f):
    """Share of faces wound so that their side matches their normals (the game's files: all the same way)."""
    g = np.cross(v[f[:, 1], :3] - v[f[:, 0], :3], v[f[:, 2], :3] - v[f[:, 0], :3]); return ((g * v[f].mean(1)[:, 3:6]).sum(1) > 0).mean()
