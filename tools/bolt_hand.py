"""bolt_hand.py : puts the right hand of a bolt-action rifle's finished clips on the handle's ball as the hand of another rifle's clips has it there.

Clips made from another rifle's keep its hand, but the new handle stands elsewhere: the ball came out through the back of the hand that pushed the bolt home (the Carcanos, found in the QA round, 2027-01-02). `fit` looks where the
ball lies in the donor's hand, frame by frame, and writes down how far our hand has to move for the same; `apply` moves the whole arm by that much. The hand's turn and its fingers stay.

    python tools/bolt_hand.py fit MODELS GUN.4ds CLIP DONOR_MODELS DONOR.4ds DONOR_CLIP bolt.json FRAME:WEIGHT,... [turn=1] [aside=FRAME:MM,...]
    python tools/bolt_hand.py apply MODELS BASE bolt.json

Both clips must have their events in the same frames where the weight is not 0. turn=1: the hand also turns with the handle, where ours stands at another angle than the donor's.
aside: in these frames the hand stays so much further to the right: keeps the forearm out of a telescope beside the bolt.
bolt.json: {clip: {frame: [x, y, z (mm), turn (radians)]}} in the gun's axes; a gun's *_clips.py calls closed() at the end of make, on clips that have not got it yet."""
import json
import sys
from pathlib import Path

import numpy as np

sys.dont_write_bytecode = True
sys.path[:0] = [str(Path(__file__).resolve().parent)]
import hd2_4ds as h4
import hd2_5ds as h5
import own_clips as OC
import weapon_kit as wk

HAND, CLAV = "bip01 r hand", "bip01 r clavicle"


def ball(models, gun):
    """Centre of the handle's ball in the bolt's axes (metres): a sphere through the vertices farthest from the bolt's axis."""
    f = next(f for f in h4.load(str(Path(models) / gun))["frames"] if f["name"].lower() == "gunlock")
    v = np.frombuffer(f["lods"][0]["vertices"], "<f4").reshape(-1, 8)[:, :3].astype(float)
    c = v[np.hypot(v[:, 0], v[:, 1]).argmax()]
    v = v[np.linalg.norm(v - c, axis=1) < .019]
    return np.linalg.lstsq(np.c_[2 * v, np.ones(len(v))], (v ** 2).sum(1), rcond=None)[0][:3]


def track(models, gun, clip):
    """For every frame: the ball in the gun's axes, the hand in the gun's axes (4x4), the handle's angle about the bolt."""
    b, o = ball(models, gun), []
    for f in range(h5.load(str(Path(models) / (clip + ".5DS")))["frames"] + 1):
        w = {k.lower(): v for k, v in wk.pose_clip(clip, f, models_dir=models)[0].items()}
        i = np.linalg.inv(w["fpv_weapon"])
        k, a = np.r_[b, 1] @ w["gunlock"] @ i, w["gunlock"] @ i
        o.append((k[:3], w[HAND] @ i, np.arctan2(k[1] - a[3, 1], k[0] - a[3, 0])))
    return o


def about(t):
    return np.array([[np.cos(t), np.sin(t), 0], [-np.sin(t), np.cos(t), 0], [0, 0, 1.0]])


def fit(models, gun, clip, dmodels, dgun, dclip, out, when, turn=0.0, aside="0:0"):
    A, B, t = track(models, gun, clip), track(dmodels, dgun, dclip), list(zip(*[[float(v) for v in q.split(":")] for q in when.split(",")]))
    s = list(zip(*[[float(v) for v in q.split(":")] for q in aside.split(",")]))
    o = {}
    for f, ((k, h, a), (dk, dh, da)) in enumerate(zip(A, B)):
        w = float(np.interp(f, *t))
        w = w * w * (3 - 2 * w)
        if w:
            r = about((a - da) * turn * w)
            at = (np.r_[dk, 1] @ np.linalg.inv(dh))[:3]                  # the ball in the donor's hand
            go = k - at @ h[:3, :3] @ r - h[3, :3]
            go[0] += float(np.interp(f, *s)) * 1e-3
            o[f] = [*(go * 1e3 * w).round(2).tolist(), round(float((a - da) * turn * w), 4)]
    J = json.loads(Path(out).read_text()) if Path(out).exists() else {}
    J[clip] = o
    Path(out).write_text(json.dumps(J, indent=0).replace(",\n", ", ").replace("[\n", "[").replace("\n]", "]"))
    print(clip, "moved by at most %.0f mm and %.0f degrees" % (max(np.linalg.norm(v[:3]) for v in o.values()), np.degrees(max(abs(v[3]) for v in o.values()))))


def apply(models, base, file):
    for clip, by in json.loads(Path(file).read_text()).items():
        path = Path(models) / (clip + ".5DS")
        if not clip.startswith(base) or not path.exists():
            continue
        m, a = h4.load(str(path)[:-4] + ".4ds"), h5.load(str(path))
        up = {q["name"].lower(): (m["frames"][q["parent"] - 1]["name"].lower() if q["parent"] else None) for q in m["frames"]}
        names = {**{q["name"].lower(): q["name"] for q in m["frames"]}, **{o["name"].lower(): o["name"] for o in a["objects"]}}
        keys = {o["name"].lower(): OC.keys_of(a, o) for o in a["objects"]}
        pos, rot = [], []
        for f in range(a["frames"] + 1):
            w = {k.lower(): v for k, v in wk.pose_clip(clip, f, models_dir=models)[0].items()}
            g, (x, y, z, t) = w["fpv_weapon"], by.get(str(f), (0, 0, 0, 0))
            n = g[:3, :3] / np.linalg.norm(g[:3, :3], axis=1)[:, None]
            u = w[up[CLAV]]
            c = w[CLAV] @ np.linalg.inv(u)
            pos.append((f, tuple(map(float, c[3, :3] + np.array([x, y, z]) * 1e-3 @ g[:3, :3] @ np.linalg.inv(u[:3, :3])))))
            rot.append(np.array(wk.quat((w[HAND][:3, :3] @ n.T @ about(t) @ n @ np.linalg.inv(w[up[HAND]][:3, :3]))), float))
        keys.setdefault(CLAV, {})["pos"] = pos
        keys.setdefault(HAND, {})["rot"] = [(f, tuple(map(float, v))) for f, v in enumerate(OC.steady(rot))]
        path.write_bytes(OC.build(a["frames"], [(names[n], k) for n, k in keys.items()], a["raw"][6:14]))
        print("%-22s hand on the bolt in %d frames" % (clip, len(by)))


def closed(models, base, file):
    """For the end of a gun's make(): nothing if it has no bolt.json."""
    if Path(file).exists():
        apply(models, base, file)


if __name__ == "__main__":
    what, *r = sys.argv[1:]
    if what == "fit":
        o = dict(q.split("=") for q in r[8:])
        fit(*r[:8], turn=float(o.get("turn", 0)), aside=o.get("aside", "0:0"))
    else:
        apply(*r)
