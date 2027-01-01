"""under_plate.py : takes the wood away that lies right behind a steel butt plate.

Where the stock's end lies in the plate's own face, the two flicker through each other in the game and the baked light on the plate gets black blotches
(found 2026-12-31 on twelve rifles). `cleared` is for a gun file's `build`: it drops the wooden triangles there that the plate covers wholly. As a program it does the
same to the finished models, first person and carried. Their pictures still fit, but the plate should be baked and painted again:

    python tools/under_plate.py sp_a1 ar_t38 ...        (names as in gun_maps.py; first `gun_maps.py ... --stage shape`)
"""
import os
import subprocess
import sys
from pathlib import Path

import numpy as np

NEAR = .0006                                             # metres: wood that lies deeper than this under the plate's hind face stays
RIM = .0005                                              # so far outside the plate's outline a point still counts as under it: nobody sees so thin a slit
PROUD = .004                                             # and it may stand out as far as this: flat triangles cut through a hollow plate
DEEP = .045                                              # as far before the plate's hindmost point


def _rear(v, f, z0):
    t = np.asarray(v, float)[:, :3][np.asarray(f)]
    n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
    return (np.abs(n[:, 2]) > .5 * np.linalg.norm(n, axis=1)) & (t[..., 2].max(1) < z0 + DEEP), t


def covered(wood, plate):
    """Which triangles of the wood (v, f) have the plate's hind face at every point, and somewhere no more than NEAR over them."""
    z0 = np.asarray(plate[0], float)[:, 2].min()
    k, t = _rear(*wood, z0)
    kp, p = _rear(*plate, z0)
    p = p[kp]
    a, e1, e2 = p[:, 0], p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]
    d = e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]
    b0, b1 = np.concatenate([p[:, 0], p[:, 1], p[:, 2]]), np.concatenate([p[:, 1], p[:, 2], p[:, 0]])
    way = (b1 - b0)[:, :2]
    long = np.maximum((way ** 2).sum(1), 1e-18)
    grid = np.array([(i, j, 6 - i - j) for i in range(7) for j in range(7 - i)]) / 6.0
    for i in np.nonzero(k)[0]:
        mid, least = t[i].mean(0), 1.0
        for q in grid @ (mid + (t[i] - mid) * .985):
            w = q - a
            s, r = (w[:, 0] * e2[:, 1] - w[:, 1] * e2[:, 0]) / d, (e1[:, 0] * w[:, 1] - e1[:, 1] * w[:, 0]) / d
            on = (s >= -1e-3) & (r >= -1e-3) & (s + r <= 1.001)
            if on.any():
                at = (a[on, 2] + s[on] * e1[on, 2] + r[on] * e2[on, 2]).min()
            else:
                u = np.clip(((q - b0)[:, :2] * way).sum(1) / long, 0, 1)
                off = np.hypot(*(b0[:, :2] + way * u[:, None] - q[:2]).T)
                j = off.argmin()
                at = b0[j, 2] + (b1 - b0)[j, 2] * u[j] if off[j] < RIM else 9.0
            deep = q[2] - at
            if deep < -PROUD:
                k[i] = False
                break
            least = min(least, deep)
        k[i] &= least < NEAR
    return k


def kept(parts, wood="wood_stock", plate="bplate"):
    """For every part which of its triangles stay."""
    p = [(q.v, q.f) for q in parts if q.name == plate]
    if not p:                                            # far levels have the plate painted on the wood
        return [np.ones(len(q.f), bool) for q in parts]
    n = np.cumsum([0] + [len(v) for v, _ in p])
    p = np.concatenate([v for v, _ in p]), np.concatenate([np.asarray(f) + k for (_, f), k in zip(p, n)])
    return [~covered((q.v, q.f), p) if q.name == wood else np.ones(len(q.f), bool) for q in parts]


def cleared(parts, **names):
    for q, k in zip(parts, kept(parts, **names)):
        q.f = [f for f, on in zip(q.f, k) if on]
    return parts


def finished(job, half="fpv"):
    """The first-person or the carried model of a job, in its package."""
    import gun_maps
    import hd2_4ds
    model, _, _ = gun_maps.paths(job, half)
    path, _, env = gun_maps.bake_all.JOBS[job]
    os.environ.update(env)

    class Part:
        def __init__(s, name, v, f):
            s.name, s.v, s.f = name, np.array(v, float), [list(x) for x in f]
    gun = gun_maps.ROOT / path
    g = {"__file__": str(gun), "__name__": "gun", "Part": Part}
    exec(compile(gun.read_text(encoding="utf-8").replace("under_plate.cleared(", "("), str(gun), "exec"), g)
    m = hd2_4ds.load(str(model))
    frames = g["FRAMES"][half][1]
    named = {n for q in frames.values() if q for n in q}
    frame = next(k for k, q in frames.items() if ("wood_stock" in q if q else "wood_stock" not in named))
    f = next(f for f in m["frames"] if f.get("lods") and f["name"].lower() == frame.lower())
    said = [_level(g, half, frames[frame], named, g["build"](-1 if half == "fpv" else n), level) for n, level in enumerate(f["lods"])]
    if any(said):
        hd2_4ds.save(m, str(model))
    return "%s: %s" % (model.name, ", ".join("%d triangles and %d vertices fewer" % q if q else "nothing to do" for q in said))


def _level(g, half, names, named, parts, level):
    here = [(q, k) for q, k in zip(parts, kept(parts)) if (q.name in names if names else q.name not in named)]
    stay = np.concatenate([k for _, k in here])
    place = np.concatenate([q.v[np.asarray(q.f)] for q, _ in here]).reshape(-1, 3)
    place = g["FRAMES"][half][0](place, np.tile([0.0, 0.0, 1.0], (len(place), 1)))[0].reshape(-1, 3, 3)
    v = np.frombuffer(level["vertices"], "<f4").reshape(-1, 8)
    had = [np.frombuffer(q["faces"], "<u2").reshape(-1, 3) for q in level["groups"]]
    tri = np.concatenate(had)
    if len(tri) == stay.sum():                            # done already, or no wood there
        return None
    assert len(tri) == len(stay), (len(tri), len(stay))
    a, b = place - place.mean((0, 1)), v[tri, :3] - v[tri, :3].mean((0, 1))      # the order can be another one: every triangle is found by its place
    a, b = (np.concatenate((q.mean(1), np.sort(q, 1).reshape(-1, 9)), 1) for q in (a, b))
    drop = np.array([np.abs(b - q).max(1).argmin() for q in a[~stay]])
    off = max(np.abs(b[i] - q).max() for i, q in zip(drop, a[~stay]))
    assert off < 5e-5 and len(set(drop)) == len(drop), off
    stay = np.ones(len(tri), bool)
    stay[drop] = False
    new = [q[k] for q, k in zip(had, np.split(stay, np.cumsum([len(q) for q in had])[:-1]))]
    use, back = np.unique(np.concatenate(new), return_inverse=True)
    back = back.reshape(-1, 3).astype("<u2")
    for q, t in zip(level["groups"], np.split(back, np.cumsum([len(q) for q in new])[:-1])):
        q["faces"] = t.tobytes()
    level["vertices"] = v[use].tobytes()
    return len(stay) - stay.sum(), len(v) - len(use)


if __name__ == "__main__":
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    if len(sys.argv) == 2:
        print(finished(sys.argv[1]), "|", finished(sys.argv[1], "world"))
    for j in sys.argv[1:] if len(sys.argv) > 2 else ():     # a process for each: the variants are read from the environment
        subprocess.run([sys.executable, "-B", __file__, j], check=True)
