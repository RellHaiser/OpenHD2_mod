"""sight_line.py : lays a gun's line of sight exactly on the view's axis in the finished aiming clips, where the game's shots go.

The game's own aimed guns point a little up or beside (the Thompson .4 and .1 degrees). With a peep of true size that shows: the post stood at the upper edge of the hole, its tip beside the aim (found by play, 2026-12-31).
Gun, hands and everything else turn and move together, so nothing changes between them; recoil and bolt stay. The correction is read off the first frame of AimShot, grows through Aim and goes back through Daim. Said twice it changes
nothing more. X, Y: the line of sight in the gun's own axes, mm.

    sight_line.py MODELS #FPVThom X Y"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path[:0] = [str(HERE)]
import hd2_4ds as h4
import hd2_5ds as h5
import numpy as np
import own_clips as OC
import weapon_kit as wk


def world(d, c, f):
    return {k.lower(): v for k, v in wk.pose_clip(c, f, models_dir=d)[0].items()}


def turned(a, b):
    """Rotation (row vectors) by a degrees up and b degrees to the right."""
    a, b = np.radians((-a, b))
    X = np.array([[1, 0, 0], [0, np.cos(a), np.sin(a)], [0, -np.sin(a), np.cos(a)]])
    Y = np.array([[np.cos(b), 0, -np.sin(b)], [0, 1, 0], [np.sin(b), 0, np.cos(b)]])
    return X @ Y


def off(w, x, y):
    """How far the line is from the axis: degrees up, degrees right, mm right and up at the gun's own zero."""
    d, p = w[2, :3] / np.linalg.norm(w[2, :3]), (np.array([x * 1e-3, y * 1e-3, 0, 1]) @ w)[:3]
    p = p - d * p[2] / d[2]                                              # where it goes through the eye's plane
    return np.degrees(np.arcsin(d[1])), np.degrees(np.arctan2(d[0], d[2])), p[0] * 1e3, p[1] * 1e3


def lay(models, base, x, y):
    models = Path(models)
    first = world(models, base + "AimShot", 0)["fpv_weapon"]
    up, right, px, py = off(first, x, y)
    print(base, "before: %.3f up, %.3f right, %.2f mm right, %.2f mm up" % (up, right, px, py))
    if max(abs(up), abs(right)) < .005 and max(abs(px), abs(py)) < .02:
        return
    for ev, weight in (("Aim", lambda t: t), ("AimShot", lambda t: 1.0), ("Daim", lambda t: 1 - t)):
        clip = base + ev
        f4, f5 = (next(p for p in models.iterdir() if p.name.lower() == (clip + e).lower()) for e in (".4ds", ".5ds"))
        m, a = h4.load(str(f4)), h5.load(str(f5))
        roots = {q["name"].lower(): q["name"] for q in m["frames"] if not q["parent"]}
        keys = {o["name"].lower(): (o["name"], OC.keys_of(a, o)) for o in a["objects"]}
        new = {r: ([], []) for r in roots}
        for f in range(a["frames"] + 1):
            t = weight(f / a["frames"])
            t = t * t * (3 - 2 * t)
            w, R = world(models, clip, f), np.eye(4)
            # first the line through the eye, then parallel to the view
            M0 = np.eye(4); M0[3, :3] = np.array([-px, -py, 0]) * 1e-3 * t
            R[:3, :3] = (turned(0, -right * t) @ turned(-up * t, 0))
            for r in roots:
                L = w[r] @ M0 @ R
                new[r][0].append((f, tuple(map(float, L[3, :3]))))
                new[r][1].append(np.array(wk.quat(L[:3, :3]), float))
        for r, (p, q) in new.items():
            n, k = keys.setdefault(r, (roots[r], {}))
            k["pos"], k["rot"] = p, [(f, tuple(map(float, v))) for f, v in enumerate(OC.steady(q))]
        f5.write_bytes(OC.build(a["frames"], list(keys.values()), a["raw"][6:14]))
    print(base, "after:  %.3f up, %.3f right, %.2f mm right, %.2f mm up" % off(world(models, base + "AimShot", 0)["fpv_weapon"], x, y))


if __name__ == "__main__":
    lay(sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]))
