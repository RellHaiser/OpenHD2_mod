"""The Panzer IV Ausf. G's tracks: tiger_tracks.py explains how the game treats a track and how such a mesh is built. Here is this tank's path, over eight road wheels and four return rollers.

The links are the Panzer III's of 40 cm, 99 to a side: both tanks had the same. Their look comes from panzer3j_tracks.py.
"""
import numpy as np

import panzer4g_source as s
import tiger_tracks as t
from panzer3_tracks import first, moved                  # noqa: F401
from panzer3j_tracks import BARS, EDGE, FACE, INSIDE, LOWER, NOTCH, NOTCHES, RIBS, SIDE, TEETH, heights, textures      # noqa: F401

X0, X1 = (v / 1e3 for v in s.TRACK)
HORNS = (s.MIDDLE / 1e3,)                                        # one row of them, between the two discs of every wheel
SPROCKET, IDLER = 0.386, 0.340                           # the inner face's radius there
LAST = s.LAST
SORTED = False                                           # the bars' vertices that the game moves come first, so that a wreck can leave the others out (`first`): the F2's
OUT, BAR, HORN, FOOT, LAYERS, NEAR, LINKS = t.OUT, t.BAR, t.HORN, t.FOOT, t.LAYERS, t.NEAR, t.LINKS

save_keyed = t.save_keyed


def path(wheels, side=1):
    """The inner face as rows (z, y), closed, ahead along the ground first; `wheels` {axle: (z, y, r)} of one side; both have the same path. Also the rows right below the road wheels, from behind."""
    hang = {i: (z, y - s.DROP[i], q) for i, (z, y, q) in wheels.items()}
    r = s.WHEEL / 1e3
    front, idler = (*hang[0][:2], SPROCKET), (*hang[LAST][:2], IDLER)
    road = [(*hang[i][:2], r) for i in range(LAST - 1, 0, -1)]

    def tangent(a, b):
        d = np.array((b[0] - a[0], b[1] - a[1]))
        return np.arctan2(d[1], d[0]) - np.pi / 2 + np.arcsin(np.clip((a[2] - b[2]) / np.hypot(*d), -1, 1))

    def arc(c, t0, t1, step=14.0, wide=False):            # wide: steps no smaller than that, so that only one row is right below a small wheel
        n = max(1, int((np.floor if wide else np.ceil)(abs(t1 - t0) / np.radians(step))))
        return [np.array(c[:2]) + c[2] * np.array((np.cos(q), np.sin(q))) for q in np.linspace(t0, t1, n + 1)]
    down = -np.pi / 2
    t1, t3 = tangent(idler, road[0]), tangent(road[-1], front)
    under = [np.array((c[0], c[1] - r)) for c in road]
    behind, ahead = arc(road[0], t1, down, 13.5, True)[:-1], arc(road[-1], down, t3, 13.5, True)[1:]
    # (the belt rises to the idler so gently that it leaves the last wheel almost below its axle; the game moves every row within 5 cm of that with the wheel, so this one goes further out along the belt)
    q = behind[-1]
    if len(behind) == 1 and road[0][0] - q[0] < 0.060:
        way = np.array((-np.sin(t1), np.cos(t1))) * -1
        behind = [q + way * (0.060 - (road[0][0] - q[0])) / -way[0]]
    low = behind + under + ahead
    # above: from the sprocket over the four return rollers to the idler, hanging a little between them
    over = [np.array((z / 1e3, (s.ROLLERS[1] + s.ROLLER - s.DOWN) / 1e3)) for z in s.ROLLERS[0]]
    round_ = arc(front, t3, np.radians(93))
    stops = [round_[-1], *over, np.array((idler[0], idler[1] + IDLER))]
    top = []
    for a, b, sag in zip(stops, stops[1:], (0.006, 0.018, 0.022, 0.018, 0.010)):
        top += [a + (b - a) * q - (0, 4 * sag * q * (1 - q)) for q in (1 / 3, 2 / 3)] + [b]
    P = low + round_ + top[:-1] + arc(idler, np.pi / 2, t1 + 2 * np.pi)
    P = [q for i, q in enumerate(P) if np.linalg.norm(q - P[i - 1]) > 0.004]
    first = max(range(len(P)), key=lambda i: P[i][0])
    P = P[first:] + P[:first]
    P = t.crossing(P, front[0], front[1], NEAR + 0.045, NEAR)
    P = np.array(t.crossing(P, idler[0], idler[1], NEAR, NEAR + 0.065))
    return P, [int(np.argmin(np.linalg.norm(P - q, axis=1))) for q in under]


def mesh(wheels, side):
    """[(vertices, triangles)] for the solid texture and for the one with holes; `wheels` {side: {axle: (z, y, r)}}, side 1 right, -1 left."""
    wheels = wheels[side]
    ribbon = t.ribbon
    P, under = path(wheels)
    way, out = t.rows(P)
    solid = [ribbon(P, way, out, X0, OUT, X1, OUT, *FACE, (0, 1)), ribbon(P, way, out, X0, 0.0, X1, 0.0, *INSIDE, (0, -1))]
    solid += [ribbon(P, way, out, x, OUT, x, 0.0, *SIDE, (f, 0)) for x, f in ((X0, -1), (X1, 1))]
    holes = [ribbon(P, way, out, X0, h, X1, h, *(BARS if h == BAR else LOWER), (0, 1)) for h in LAYERS]
    at = lambda h: EDGE[0] + (EDGE[1] - EDGE[0]) * (BAR - h) / 0.106       # noqa: E731
    for x in np.linspace(X0, X1, RIBS):
        inner, foot = X0 + 0.001 < x < X1 - 0.001, OUT - 0.002
        top = BAR if min(abs(x - X0 - n) for n in NOTCHES) > 0.026 else NOTCH
        v = (LOWER[0] + 0.1, LOWER[0] + 0.12) if inner else (at(top), at(foot))
        holes.append(ribbon(P, way, out, x, top - 0.0005 * inner, x, foot, *v, (-1 if x < (X0 + X1) / 2 else 1, 0)))
    for i in range(LAST + 1):
        z, y, _ = wheels[i]
        near = np.flatnonzero((np.abs(P[:, 0] - z) < 0.054) & (P[:, 1] < y)).tolist()
        assert near == ([] if i in (0, LAST) else [under[LAST - 1 - i]]), (i, near)
    Q = [np.array((*p, w)) for p, w in zip(P, way)]
    for i in range(1, LAST):
        Q = t.crossing(Q, wheels[i][0], wheels[i][1], NEAR + 0.012, NEAR + 0.012)
    Q = t.crossing(Q, wheels[0][0], wheels[0][1] - s.DROP[0], NEAR + 0.02, NEAR + 0.045)
    Q = np.array(t.crossing(Q, wheels[LAST][0], wheels[LAST][1] - s.DROP[LAST], NEAR + 0.065, NEAR + 0.03))
    Q, w = Q[:, :2], np.append(Q[:, 2], way[-1])
    o = t.rows(Q)[1]
    for x in HORNS:
        holes += [ribbon(Q, w, o, x + d, FOOT, x + d, HORN, *TEETH, (-1 if d < 0 else 1, 0)) for d in (-0.022, -0.007, 0.007, 0.022)]
    for i in (0, LAST):
        z, y, r = wheels[i]
        e = 1e-4
        solid.append((np.array([(HORNS[0], y - r - e * k, z + e * (k == 1), 0, -1, 0, 0.0, 0.3) for k in range(3)]), np.array([(0, 1, 2)])))
    res = []
    for V, T in (t.joined(solid), first(t.joined(holes), wheels) if SORTED else t.joined(holes)):
        if side < 0:
            V = V * (-1, 1, 1, -1, 1, 1, 1, 1)
            T = T[:, ::-1]
        for i, (z, y, _) in wheels.items():
            n = ((np.abs(V[:, 2] - z) < 0.0502) & (V[:, 1] < y)).sum()
            assert n == ((0, 2 * (len(LAYERS) + RIBS)) if res else (3, 8))[i not in (0, LAST)], (i, n)
        res.append((V, T))
    return res
