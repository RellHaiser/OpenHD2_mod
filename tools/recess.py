"""Cuts a recess into the upper edge of a sheet of a finished model, so that what moves above it has room.

    python tools/recess.py MODEL.4ds FRAME LEFT RIGHT BOTTOM TOP BACK FRONT [CORNER] [--out FILE]

The sheet stands across the gun. Metres in the model's space: the recess goes from LEFT to RIGHT (x) and down to BOTTOM (y), its lower corners cut
by CORNER. Only parts of FRAME lower than TOP and between BACK and FRONT (z) are cut, in every level, and the cut gets an edge as thick as the sheet.
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hd2_4ds as h  # noqa: E402


def parts(points, faces):
    """The number of the connected part that each point belongs to (points at one place are one)."""
    _, same = np.unique(np.round(points, 5), axis=0, return_inverse=True)
    root = np.arange(same.max() + 1)

    def find(i):
        while root[i] != i:
            root[i] = root[root[i]]
            i = root[i]
        return i
    for a, b, c in same.ravel()[faces]:
        root[find(b)] = find(a)
        root[find(c)] = find(a)
    return np.array([find(i) for i in same.ravel()])


def split(polygon, n, d):
    """(what is left of the polygon where n·x > d, the rest, the two points of the cut)"""
    outside, inside, cut = [], [], []
    for p, q in zip(polygon, polygon[1:] + polygon[:1]):
        s, t = p[:2] @ n - d, q[:2] @ n - d
        (outside if s > 0 else inside).append(p)
        if s * t < 0:
            x = p + (q - p) * s / (s - t)
            outside.append(x)
            inside.append(x)
            cut.append(x)
    return outside, inside, cut


def recess(level, at, left, right, bottom, top, back, front, corner=0.0):
    """`level` with the recess; `at`: where its frame is (the frame isn't turned)."""
    points = np.frombuffer(level['vertices'], '<f4').reshape(-1, 8).astype(float)
    points[:, :3] += at
    faces = [np.frombuffer(g['faces'], '<u2').reshape(-1, 3).astype(int) for g in level['groups']]
    part = parts(points[:, :3], np.concatenate(faces))
    ok = np.zeros(len(points), bool)
    for k in np.unique(part):
        p = points[part == k, :3]
        ok[part == k] = p[:, 1].max() < top and p[:, 2].max() < front and p[:, 2].min() > back
    r = np.sqrt(.5)
    lines = [((-1, 0), -left), ((1, 0), right), ((0, -1), -bottom)]             # outside is where n·x > d
    if corner:
        lines += [((-r, -r), -r * (left + bottom + corner)), ((r, -r), r * (right - bottom - corner))]
    lines = [(np.array(n, float), d) for n, d in lines]
    new, groups, edges = [], [], {}

    def add(p):
        new.append(p)
        return len(new) - 1
    for g, F in zip(level['groups'], faces):
        kept = []
        for f in F:
            rest = [points[i] for i in f]
            if not ok[f].all() or any(all(p[:2] @ n >= d for p in rest) for n, d in lines):
                kept.append([add(p) for p in rest])
                continue
            pieces, cuts = [], []
            for k, (n, d) in enumerate(lines):
                outside, rest, cut = split(rest, n, d)
                if len(outside) > 2:
                    pieces.append(outside)
                if len(rest) < 3:
                    break
            for p in pieces:
                i = [add(x) for x in p]
                kept += [(i[0], i[j], i[j + 1]) for j in range(1, len(i) - 1)]
            if len(rest) > 2:                                                   # what falls out: its sides on the lines are the cut
                for p, q in zip(rest, rest[1:] + rest[:1]):
                    for k, (n, d) in enumerate(lines):
                        if abs(p[:2] @ n - d) < 1e-7 and abs(q[:2] @ n - d) < 1e-7 and np.linalg.norm(p[:3] - q[:3]) > 1e-6:
                            edges.setdefault((k, id(g)), []).append((p, q))
        groups.append(kept)
    for (k, which), found in edges.items():                                     # the edge between the sheet's two faces
        n, _ = lines[k]
        along = np.array((-n[1], n[0]))
        ends = np.array([(p[:2] @ along, p[2], q[:2] @ along, q[2]) for p, q in found])
        values = np.unique(np.round(ends[:, (0, 2)], 6))
        g = next(i for i, x in enumerate(level['groups']) if id(x) == which)
        for lo, hi in zip(values, values[1:]):
            mid, across = (lo + hi) / 2, []
            for p, q in found:
                s, t = p[:2] @ along, q[:2] @ along
                if min(s, t) < mid < max(s, t):
                    across.append([p + (q - p) * (x - s) / (t - s) for x in (lo, hi)])
            if len(across) < 2:
                continue
            a, b = min(across, key=lambda e: e[0][2] + e[1][2]), max(across, key=lambda e: e[0][2] + e[1][2])
            quad = [np.array((*x[:3], -n[0], -n[1], 0, *b[i][6:])) for i, x in ((0, a[0]), (1, a[1]), (1, b[1]), (0, b[0]))]
            i = [add(x) for x in quad]
            turn = np.cross(quad[1][:3] - quad[0][:3], quad[2][:3] - quad[0][:3])[:2] @ -n
            groups[g] += [(i[0], i[1], i[2]), (i[0], i[2], i[3])] if turn > 0 else [(i[0], i[2], i[1]), (i[0], i[3], i[2])]
    new = np.array(new)
    new[:, :3] -= at
    points, index = np.unique(new.astype('<f4'), axis=0, return_inverse=True)
    index = index.ravel()
    return dict(level, vertices=points.tobytes(),
                groups=[dict(g, faces=index[np.array(k)].astype('<u2').tobytes()) for g, k in zip(level['groups'], groups)])


def main():
    args = sys.argv[1:]
    out = args[0]
    if '--out' in args:
        i = args.index('--out')
        out = args[i + 1]
        del args[i:i + 2]
    model = h.load(args[0])
    frames = model['frames']
    f = next(x for x in frames if x['name'] == args[1])
    at, up = np.zeros(3), f
    while True:
        at = at + np.array(up['pos'])
        if not up['parent']:
            break
        up = frames[up['parent'] - 1]
    for i, l in enumerate(f['lods']):
        f['lods'][i] = recess(l, at, *map(float, args[2:]))
        print('level %d: %d vertices, was %d' % (i, len(f['lods'][i]['vertices']) // 32, len(l['vertices']) // 32))
    h.save(model, out)


if __name__ == '__main__':
    main()
