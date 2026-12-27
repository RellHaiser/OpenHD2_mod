"""pistol4ds.py : our pistols from lowgun's meshes, on the stock Colt's frame lists and movements. Used by build.py; run from the project's top folder.

The Colt's clips fix where each moving part stands. Every pistol gets its own copy of them (13 events, same prefix length) in which
 - slide, hammer, trigger, safety turn / slide about their places on OUR gun,
 - the magazine leaves along our grip,
 - at the end of the raise (Aim), in aimed shots and while lowering, rear notch and front sight lie on the middle of the screen. The game cannot aim pistols yet
   (no scope part in the item row); this is for later."""
import glob, os, re, struct, sys
import numpy as np
sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))]
import config
from pose import model, clip, pose, trs, at
import gun4ds as G4
U = str(config.UNPACKED_MODELS_DIR) + '/'; OLD = '#FPVColt'
PARTS = ('gunlock', 'hammer', 'cock', 'pojistka')


def rel(path, f=0):
    F, _, _ = model(path + '.4ds'); mx, T = clip(path + '.5DS'); N = pose(F, T, min(f, mx)); I = np.linalg.inv(N['fpv_weapon']); return {k: N[k] @ I for k in N}, N, mx


R0 = rel(U + OLD + 'Shot')[0]                                                                              # the stock places of the parts, in the gun's own axes


def raw(path):
    d = open(path, 'rb').read(); b = d[18:]; n, mx = struct.unpack_from('<HH', b, 0); R = []
    for i in range(n):
        no, ro = struct.unpack_from('<II', b, 4 + 8 * i); nm = b[no:b.index(b'\0', no)].decode('latin1'); fl, = struct.unpack_from('<I', b, ro); p = ro + 4; t = {}; assert not fl & ~0xE, (path, nm, fl)
        for bit, k, c, al in ((4, 'rot', 4, 16), (2, 'pos', 3, 4), (8, 'scl', 3, 4)):
            if fl & bit: m, = struct.unpack_from('<H', b, p); fr = struct.unpack_from('<%dH' % m, b, p + 2); p = (p + 2 + 2 * m + al - 1) // al * al; t[k] = (fr, np.frombuffer(b, '<f4', m * c, p).reshape(m, c).astype(float)); p += 4 * c * m
        R.append((nm, t))
    return d[:14], mx, R


def write(head, mx, R):
    b = bytearray(struct.pack('<HH', len(R), mx) + bytes(8 * len(R))); off = []
    for nm, t in R:
        while len(b) % (4 if off else 16): b.append(0)
        ro = len(b); b += struct.pack('<I', sum({'rot': 4, 'pos': 2, 'scl': 8}[k] for k in t))
        for k, al in (('rot', 16), ('pos', 4), ('scl', 4)):
            if k in t:
                fr, va = t[k]; b += struct.pack('<H%dH' % len(fr), len(fr), *fr)
                while len(b) % al: b.append(0)
                b += np.asarray(va).astype('<f4').tobytes()
        off.append(ro)
    for i, (nm, t) in enumerate(R): struct.pack_into('<II', b, 4 + 8 * i, len(b), off[i]); b += nm.encode('latin1') + b'\0'
    return head + struct.pack('<I', len(b)) + bytes(b)


def qmul(a, b):
    """The turn a first, then b (row vectors, the files' order; checked against pose.trs in selftest)."""
    x1, y1, z1, w1 = a; x2, y2, z2, w2 = b; return np.array([w1 * x2 + x1 * w2 + y1 * z2 - z1 * y2, w1 * y2 - x1 * z2 + y1 * w2 + z1 * x2, w1 * z2 + x1 * y2 - y1 * x2 + z1 * w2, w1 * w2 - x1 * x2 - y1 * y2 - z1 * z2])


def mat(q): return trs((0, 0, 0), q, (1, 1, 1))[:3, :3]


def then(a, b):
    """Quaternion of mat(a) @ mat(b), whatever the files' order is."""
    M = mat(a) @ mat(b); c = [qmul(a, b), qmul(b, a)]; e = [np.abs(mat(q) - M).max() for q in c]; assert min(e) < 1e-4, e; return c[int(np.argmin(e))]


def quat(M):
    """Quaternion whose mat() is the rotation M."""
    w = np.sqrt(max(0, 1 + M[0, 0] + M[1, 1] + M[2, 2])) / 2; v = np.array([M[1, 2] - M[2, 1], M[2, 0] - M[0, 2], M[0, 1] - M[1, 0]]) / (4 * w); q = np.r_[v, w]
    if np.abs(mat(q) - M).max() > 1e-4: q = np.r_[-v, w]
    assert np.abs(mat(q) - M).max() < 1e-4; return q


def aim_move(ev, sights, dist):
    """Turn + move (4x4, camera axes) that puts rear notch and front sight on the camera's axis (raise, lowering: from the Aim clip's end; aimed shots: from their own start), the rear one `dist` metres away."""
    _, N, mx = rel(U + OLD + ev, 0) if ev.startswith('AimS') else rel(U + OLD + 'Aim', 10 ** 6); W = N['fpv_weapon']; r, f = [(np.r_[p, 1] @ W)[:3] for p in sights]; d = (f - r) / np.linalg.norm(f - r); c = np.cross(d, (0, 0, 1)); s = np.linalg.norm(c); th = np.arcsin(s); k = c / s
    X = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]]); R = (np.eye(3) + np.sin(th) * X + (1 - np.cos(th)) * X @ X).T; M = np.eye(4); M[:3, :3] = R; M[3, :3] = np.array((0, 0, dist)) - r @ R; return M


def make_clips(out, new, places, well, sights, dist=.27, hammer=1., bottom=(0, 0, 0)):
    """places: part -> its place on our gun (gun axes). well: degrees our magazine's way out is steeper than the Colt's. bottom: how far our magazine's lower end lies from the
    Tokarev-size one the left hand grips. hammer: share of the stock hammer's turn."""
    assert len(new) == len(OLD); seat = R0['magazine'][3, :3]; done = []; c, s = np.cos(np.radians(well)), np.sin(np.radians(well)); W0 = np.array([[1, 0, 0], [0, c, s], [0, -s, c]]); way = np.array((0, -np.cos(np.radians(19.7 + well)), -np.sin(np.radians(19.7 + well)))); bottom = np.array(bottom, float)
    for p in sorted(glob.glob(U + OLD + '*.5DS')):
        ev = os.path.basename(p)[len(OLD):-4]; A = aim_move(ev, sights, dist); full = quat(A[:3, :3]); F, _, m = model(p[:-4] + '.4ds'); head, mx, R = raw(p); T = {n.lower(): t for n, t in R}; low = {f[0].lower(): f for f in F}; fr = tuple(range(mx + 1)); names = {n.lower(): n for n, _ in R}
        lin = lambda t, f: np.array([np.interp(f, t[0], t[1][:, i]) for i in range(t[1].shape[1])])
        def pos(n, f): t = T.get(n, {}); return lin(t['pos'], f) if 'pos' in t else np.array(low[n][2], float)
        def rot(n, f): t = T.get(n, {}); q = np.array(at(t['rot'], f) if 'rot' in t else low[n][3], float); return q / np.linalg.norm(q)
        new_t = {}
        for k in PARTS:                                                                                     # parts hang on the gun: only their places change
            d = np.array(places[k]) - R0[k][3, :3]
            if 'pos' in T.get(k, {}): new_t[k, 'pos'] = (T[k]['pos'][0], T[k]['pos'][1] + d)
            low[k][2] = tuple(np.array(low[k][2]) + d)
        if ev.startswith('Aim') or ev == 'Daim':                                                            # the Colt's hammer stands half up here, before the notch: cocked as in Idle1; aimed shots as in Shot
            H0 = {n.lower(): t for n, t in raw(U + OLD + ('Shot' if ev.startswith('AimS') else 'Idle1') + '.5DS')[2]}['hammer']['rot']; T['hammer']['rot'] = ([0], H0[1][:1]) if not ev.startswith('AimS') else tuple(np.array(x)[[i for i, f in enumerate(H0[0]) if f <= mx]] for x in H0); T['hammer']['rot'] = (tuple(int(i) for i in T['hammer']['rot'][0]), T['hammer']['rot'][1]); new_t['hammer', 'rot'] = T['hammer']['rot']
        if hammer != 1 and 'rot' in T.get('hammer', {}):
            q = T['hammer']['rot'][1]; a = 2 * np.arctan2(q[:, 0], q[:, 3]); a = np.where(a > np.pi, a - 2 * np.pi, np.where(a < -np.pi, a + 2 * np.pi, a)) * hammer; new_t['hammer', 'rot'] = (T['hammer']['rot'][0], np.c_[np.sin(a / 2), 0 * a, 0 * a, np.cos(a / 2)])
        w = {'Aim': lambda f: f / mx, 'Daim': lambda f: 1 - f / mx}.get(ev, (lambda f: 1.) if ev.startswith('AimS') else (lambda f: 0.)); O = {k: ([], []) for k in ('a', 'fpv_weapon', 'magazine')}; cl = []; CL = 'bip01 l clavicle'
        for f in fr:
            u = w(f); u = u * u * (3 - 2 * u); q = np.array([*full[:3] * u, 1 - u + full[3] * u]); q /= np.linalg.norm(q); B = np.eye(4); B[:3, :3] = mat(q); B[3, :3] = A[3, :3] * u
            gp, gr = pos('fpv_weapon', f), rot('fpv_weapon', f); g = mat(gr); r = (pos('magazine', f) - gp) @ g.T; far = max(0., (r - seat) @ way); t = np.clip((far - .060) / .045, 0, 1); t = t * t * (3 - 2 * t)
            r1 = (seat + way * far) * (1 - t) + (seat + (r - seat) @ W0) * t; sh = (r1 - r) @ g + bottom @ g; mr = rot('magazine', f); mr = mr if mr @ gr >= 0 else -mr; mr = gr * (1 - t) + mr * t; mr /= np.linalg.norm(mr)      # straight along the grip until it is out, then the stock movement
            ap, ar = pos('a', f), rot('a', f); cl.append(pos(CL, f) + sh @ np.linalg.inv(mat(ar)))
            for k, pp, qq in (('a', ap, ar), ('fpv_weapon', gp, gr), ('magazine', r1 @ g + gp, mr)): O[k][0].append((np.r_[pp, 1] @ B)[:3]); O[k][1].append(then(qq, q) if u else qq)
        for k, (a, b) in O.items():
            b = [b[0]] + b[1:]
            for i in range(1, len(b)): b[i] = b[i] if b[i] @ b[i - 1] >= 0 else -b[i]
            new_t[k, 'pos'], new_t[k, 'rot'] = (fr, np.array(a)), (fr, np.array(b)); low[k][2], low[k][3] = tuple(a[0]), tuple(b[0])
        new_t[CL, 'pos'] = (fr, np.array(cl)); low[CL][2] = tuple(cl[0])
        for (k, kk), v in new_t.items():
            if k not in T: T[k] = {}; R.append((low[k][0], T[k]))
            T[k][kk] = v
        open(out + '/' + new + ev + '.5DS', 'wb').write(write(head, mx, R)); d = bytearray(open(p[:-4] + '.4ds', 'rb').read())
        for n in m['nodes']:
            f = low[n['name'].lower()]; o = n['at'] + 1 + (3 if n['frame'] == 'visual' else 0) + 2; struct.pack_into('<7f', d, o, *f[2], *f[3])
        open(out + '/' + new + ev + '.4ds', 'wb').write(d); done.append(ev)
    return done


def gun_space(npz, frame, level=0):
    z = np.load(npz); k = '%s|%d' % (frame, level); return z['v|' + k].astype(float), z['f|' + k].astype(int)


def into(v, M):
    """Points and normals into the axes of a part standing at M."""
    I = np.linalg.inv(M); o = v.copy(); o[:, :3] = v[:, :3] @ I[:3, :3] + I[3, :3]; o[:, 3:6] = v[:, 3:6] @ I[:3, :3]; return o


def make_fpv(out, name, npz, tex, places, dummies, down=None):
    g = G4.Gun(U + 'w_coltfpv.4ds'); raw_, t = g.mats[0]; i = raw_.index(bytes([len(t)]) + t.encode()); g.mats[0] = [raw_[:i] + bytes([len(tex)]) + tex.encode() + raw_[i + 1 + len(t):], tex]; n = 0
    for x in g.nodes:
        k = x['name'].lower()
        if k == 'fpv_weapon': x['trs'][:7] = [0, 0, 0, *g_id(x)]; v, f = gun_space(npz, 'fpv_weapon'); x['mesh'] = [[0., v, f, np.ones(len(f), int)]]
        elif k in PARTS or k == 'magazine':
            M = R0[k].copy()
            if k in places: M[3, :3] = places[k]
            if k == 'hammer' and down is not None: M[:3, :3] = down
            v, f = gun_space(npz, k); x['mesh'] = [[0., into(v, M), f, np.ones(len(f), int)]]; x['trs'][:3] = list(M[3, :3]); x['trs'][3:7] = list(file_quat(M[:3, :3]))
        elif k in dummies: x['trs'][:3] = list(dummies[k])
        n += len(x['mesh'][0][2]) if x['mesh'] and k != 'flash' else 0
    g.write('%s/%sFPV.4ds' % (out, name)); return n


def g_id(x): return file_quat(np.eye(3))


def file_quat(M): return quat(M)                                                                            # Gun.trs keeps the file's own order, as pose.model reads it


def make_world(out, name, npz, tex, move, dummies, dist=(12., 45., 0.)):
    g = G4.Gun(U + 'w_colt.4ds'); raw_, t = g.mats[0]; i = raw_.index(bytes([len(t)]) + t.encode()); g.mats[0] = [raw_[:i] + bytes([len(tex)]) + tex.encode() + raw_[i + 1 + len(t):], tex]; n = g.nodes[0]; assert n['name'] == 'w_colt'; L = []
    for l, ds in enumerate(dist): v, f = gun_space(npz, name, l); L.append([ds, G4.move(v, move), f, np.ones(len(f), int)])
    n['mesh'] = L; n['name'] = name
    for x in g.nodes:
        if x['name'].lower() in dummies: x['trs'][:3] = list((np.r_[dummies[x['name'].lower()], 1] @ move)[:3])
    g.write('%s/%s.4ds' % (out, name)); return [len(l[2]) for l in L]


def world_move():
    """Gun axes -> the carried model's axes, as on the game's Colt."""
    return np.array([[0.9999999964302688, -9.54969797195653e-09, 9.40109941127053e-09],
                     [3.2796604206927915e-10, 0.9993908313384123, -0.03489949818800045],
                     [-4.530206135949971e-10, 0.03489949405539717, 0.999390838487669],
                     [2.8069411907474027e-09, 0.016687482686533018, 0.07209984948164258]])
