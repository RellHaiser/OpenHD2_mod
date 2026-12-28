"""own_clips.py : a gun's own copy of the game's first-person clips, for a gun whose parts do not lie where the game's do, with the right hand laid on it (hand_fit.py). First made for the Enfield No.2.
Everything that is not changed stays as it is in the file, double keys included (hd2_5ds.key and build stop at the first pair).

    make(out, base, pivots, pull=..., cone=..., mag=..., fingers=..., flip=...)
pivots  {part: place in the gun's axes, metres}: the part turns there in every clip
pull    (degrees the trigger turns, degrees the game's turns, sign): the trigger only turns, about its pivot; or (degrees, metres, "slides") where the game's slides
follow  (barrel, round, rest of the round on our gun): a round that lies in a broken-open barrel, moved with it while it is near
mag     (way out of our magazine, how far its foot lies from the game's): straight along the grip until it is out, then the game's movement; the left hand goes with it
src     folder the clips are read from: the game's, or a pack whose clips were already changed (then written back there; once only)
squeeze {event: [(frame, 0 to 1)]}: when the trigger is pulled, for a gun whose clips never move it. firm: the right hand does not turn on the grip either
still   the right fingers keep the resting hold while the hand is on the grip (free), whatever the game's do; a number above 1: they open that much sooner than the hand leaves
left    function(event, frame, turn of the magazine) -> metres the left hand moves; left_bend: small turns of its fingers
fingers json of hand_fit.py; flip: 4x4 from the clip's gun axes to the ones hand_fit used"""
import glob
import json
import struct
from pathlib import Path

import numpy as np

import config
import hd2_4ds as h4
import hd2_5ds as h5
import weapon_kit as wk

FINGERS = ("0", "01", "1", "11", "12", "2", "21", "22", "3", "31", "32", "4", "41", "42")
ONE = (1, 1, 1)


def turn(v):
    """Turn about v (its length = the angle, radians), for row vectors."""
    a = np.linalg.norm(v)
    if a < 1e-9:
        return np.eye(3)
    k = np.array(v) / a
    X = np.array([[0, k[2], -k[1]], [-k[2], 0, k[0]], [k[1], -k[0], 0]])
    return np.eye(3) + np.sin(a) * X + (1 - np.cos(a)) * X @ X


def mat(q):
    return wk.trs((0, 0, 0), q, ONE)[:3, :3]


def keys_of(a, o):
    r = {}
    for k, (frs, off) in h5.tracks(a, o).items():
        w = 4 if k == "rot" else 3
        r[k] = [(f, struct.unpack_from("<%df" % w, a["raw"], off + 4 * w * i)) for i, f in enumerate(frs)]
    return r


def key_at(keys, f):
    """Value at frame f; of two keys for one frame the later one counts, as in weapon_kit.pose_clip."""
    fr = [k for k, _ in keys]
    i = max([j for j, k in enumerate(fr) if k <= f], default=0)
    v = np.array(keys[i][1], float)
    if i + 1 < len(keys) and fr[i] < f and fr[i + 1] > fr[i]:
        u, b = (f - fr[i]) / (fr[i + 1] - fr[i]), np.array(keys[i + 1][1], float)
        v = v * (1 - u) + (b if len(v) == 3 or v @ b >= 0 else -b) * u
    return v / np.linalg.norm(v) if len(v) == 4 else v


def build(mx, objs, stamp):
    """hd2_5ds.build without its rule that frames must ascend."""
    head = 4 + 8 * len(objs)
    body, offs = bytearray(), []
    for _, keys in objs:
        body += bytes(-(head + len(body)) % 16)
        offs.append(head + len(body))
        body += struct.pack("<I", sum(bit for bit, name, _, _ in h5.TRACKS if name in keys))
        for _, name, size, al in h5.TRACKS:
            if name in keys:
                body += struct.pack("<%dH" % (len(keys[name]) + 1), len(keys[name]), *[f for f, _ in keys[name]])
                body += bytes(-(head + len(body)) % al)
                for _, v in keys[name]:
                    body += struct.pack("<%df" % (size // 4), *v)
    names, table = b"", b""
    for (name, _), o in zip(objs, offs):
        table += struct.pack("<II", head + len(body) + len(names), o)
        names += name.encode("latin1") + b"\0"
    data = struct.pack("<HH", len(objs), mx) + table + bytes(body) + names
    return b"5DS\0" + struct.pack("<H", 0x7A) + stamp + struct.pack("<I", len(data)) + data


def ease(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return 1 - t * t * (3 - 2 * t)


def open_bolt(base, rest, back, cocked, src=None, part="gunlock", axis=(0, 0, 1)):
    """tracks for `make` that let a gun rest with its bolt open, as the real one does, in the way the game's PPSh and Sten do it: with a shot the bolt runs forward and is caught again; drawing the gun and reloading
    it is closed until it is cocked. rest: its place when closed (metres, the clip's gun axes); back: how far it goes (mm, along axis); cocked: {event: frame at which the hand has it all the way back}."""
    src, tr = Path(src or config.UNPACKED_MODELS_DIR), {}
    at = lambda t: np.array(rest, float) + np.array(axis, float) * back * 1e-3 * t                         # 0 closed, 1 open
    for f5 in sorted(glob.glob(glob.escape(str(src)) + "/" + glob.escape(base) + "*.5DS")):
        ev = Path(f5).name[len(base):-4]
        r, _, mx = wk.rel_pose(base + ev, 0, models_dir=src)
        if ev in cocked:
            c = cocked[ev]
            way = [np.clip((wk.rel_pose(base + ev, f, models_dir=src)[0][part][3, :3] - np.array(rest)) @ np.array(axis, float) * 1e3 / back, 0, 1) for f in range(mx + 1)]
            k = [1.0 if f >= c else max(way[f], {0: 1.0, 1: .5}.get(f, 0.0) if ev.lower().startswith("rel") else 0.0) for f in range(mx + 1)]
        elif "shot" in ev.lower() or ev.lower().endswith("sh"):
            k = [{0: 1.0, 1: .45, 2: 0.0, 3: .55}.get(f, 1.0) for f in range(mx + 1)]
        else:
            k = [1.0] * (mx + 1)
        tr[ev, part, "pos"] = [(f, at(t)) for f, t in enumerate(k)]
    return tr


def steady(qs):
    r = []
    for q in qs:
        q = np.array(q, float)
        r.append(-q if r and q @ r[-1] < 0 else q)
    return r


def make(out, base, pivots, pull=None, follow=None, mag=None, fingers=None, flip=None, idle="Idle1", grip=(0.0, .01, -.03), src=None, squeeze=None, left=None, left_bend=None, firm=False, free=None, tracks=None, shift=None, still=False, tilt=None):
    out, src, done = Path(out), Path(src or config.UNPACKED_MODELS_DIR), []
    flip = np.eye(4) if flip is None else np.array(flip, float)
    rest_rel = wk.rel_pose(base + idle, 0, models_dir=src)[0]
    grip_ = (np.r_[grip, 1.0] @ np.linalg.inv(flip))                                              # a point in the grip, in the clip's gun axes
    hold = grip_ @ np.linalg.inv(rest_rel["bip01 r hand"])
    J = json.loads(Path(fingers).read_text()) if fingers else None
    for f5 in sorted(glob.glob(glob.escape(str(src)) + "/" + glob.escape(base) + "*.5DS")):
        f5 = Path(f5)
        ev = f5.name[len(base):-4]
        m, a = h4.load(str(f5)[:-4] + ".4ds"), h5.load(str(f5))
        mx = a["frames"]
        rest = {f["name"].lower(): f for f in m["frames"]}
        ob = {o["name"].lower(): keys_of(a, o) for o in a["objects"]}
        at = lambda n, k, f: key_at(ob[n][k], f) if k in ob.get(n, {}) else np.array(rest[n][k], float)
        rel, W = [], []
        for f in range(mx + 1):
            r, w, _ = wk.rel_pose(base + ev, f, models_dir=src)
            rel.append(r)
            W.append({k.lower(): v for k, v in w.items()})
        new = {}
        for n, p in pivots.items():
            new[n, "pos"] = [(0, np.array(p, float))]
        share = np.zeros(mx + 1)
        if pull:
            ours, theirs, sign = pull
            if sign == "slides":                                                                  # the Colt's trigger moves straight back by `theirs` metres: ours turns as far along
                p0 = rest_rel["cock"][3, :3]
                share = np.clip([np.linalg.norm(r["cock"][3, :3] - p0) / theirs for r in rel], 0, 1)
                sign, ang = 1, share * theirs
            else:
                ang = None
            if ang is None:
                ang = np.array([np.degrees(np.arctan2(r["cock"][1, 2], r["cock"][1, 1])) for r in rel])  # from the matrix: a quaternion in the file has the other sign
            share = np.clip(sign * ang / theirs, 0, 1)
            if squeeze is not None:                                                               # the game's trigger never moves (MP 40): {event: [(frame, 0 to 1), ...]}
                share = np.interp(np.arange(mx + 1), *np.array(squeeze.get(ev, [(0, 0.0)]), float).T)
            if ours is not None:                                                                  # None: the trigger moves as in the game, only the finger follows
                new["cock", "rot"] = [(f, np.array(wk.quat(turn((v, 0, 0))), float)) for f, v in enumerate(np.radians(sign * ours * share))]
        move = [np.zeros(3) for _ in range(mx + 1)]                                               # what the left hand goes along with, gun axes
        if follow:
            bar, rnd, place = follow
            seat = np.r_[place, 1.0] @ np.linalg.inv(rest_rel[bar])
            old = np.r_[rest_rel[rnd][3, :3], 1.0] @ np.linalg.inv(rest_rel[bar])
            pos = []
            for f in range(mx + 1):
                here, was, now = rel[f][rnd][3, :3], (old @ rel[f][bar])[:3], (seat @ rel[f][bar])[:3]
                d = (now - was) * ease(np.linalg.norm(here - was), .035, .160)
                g = W[f]["fpv_weapon"]
                pos.append((f, (np.r_[here + d, 1.0] @ g)[:3] if not rest[rnd]["parent"] else here + d))
            new[rnd, "pos"] = pos
        if mag:
            way, foot = np.array(mag[0], float) / np.linalg.norm(mag[0]), np.array(mag[1], float)
            seat, pos, rot = rest_rel["magazine"][3, :3], [], []
            for f in range(mx + 1):
                g, r = W[f]["fpv_weapon"], rel[f]["magazine"]
                far = max(0.0, (r[3, :3] - seat) @ way)
                t = 1 - ease(far, .065, .115)
                p = (seat + way * far) * (1 - t) + r[3, :3] * t
                q0, q1 = np.array(wk.quat(np.eye(3)), float), np.array(wk.quat(r[:3, :3]), float)
                q = q0 * (1 - t) + (q1 if q0 @ q1 >= 0 else -q1) * t
                M = mat(q / np.linalg.norm(q)) @ g[:3, :3]
                pos.append((f, (np.r_[p, 1.0] @ g)[:3]))
                rot.append(np.array(wk.quat(M), float))
                move[f] = p - r[3, :3] + foot * (1.0 if far > 1e-4 else ease(np.linalg.norm(rel[f]["bip01 l hand"][3, :3] - seat), .10, .40))
            new["magazine", "pos"], new["magazine", "rot"] = pos, list(enumerate(steady(rot)))
            root = "bip01 l clavicle"
            new[root, "pos"] = [(f, at(root, "pos", f) + move[f] @ W[f]["fpv_weapon"][:3, :3] @ np.linalg.inv(W[f]["a"][:3, :3])) for f in range(mx + 1)]
        if left:                                                                                  # left(event, frame, turn of the magazine in the gun): metres the left hand moves, gun axes
            root = "bip01 l clavicle"
            mag_ = lambda r: r["magazine"][:3, :3] if "magazine" in r else np.eye(3)                 # the MAS-36 has none
            seat_ = np.linalg.inv(mag_(rest_rel))
            mv = [np.array(left(ev, f, seat_ @ mag_(rel[f])), float) for f in range(mx + 1)]
            new[root, "pos"] = [(f, at(root, "pos", f) + mv[f] @ W[f]["fpv_weapon"][:3, :3] @ np.linalg.inv(W[f]["a"][:3, :3])) for f in range(mx + 1)]
            for j in ("h", "0", "01", "1", "11", "12", "2", "21", "22", "3", "31", "32", "4", "41", "42") if left_bend else ():      # left_bend(event, frame) -> {"11": (x, y, z)}, small turns of its fingers; h = the wrist
                b = "bip01 l finger" + j if j != "h" else "bip01 l hand"
                if j == "h" and not any(np.any(left_bend(ev, f).get("h", 0)) for f in range(mx + 1)):
                    continue
                up_ = m["frames"][rest[b]["parent"] - 1]["name"].lower()                          # from the pose, not from the keys: some have several for frame 0
                new[b, "rot"] = list(enumerate(steady(wk.quat(turn(np.array(left_bend(ev, f).get(j, (0, 0, 0)), float)) @ (W[f][b] @ np.linalg.inv(W[f][up_]))[:3, :3]) for f in range(mx + 1))))
        if J:
            off, root = np.array(J["off"]) * 1e-3 @ np.linalg.inv(flip)[:3, :3], "bip01 r clavicle"
            here = [rel[f]["bip01 r hand"].copy() for f in range(mx + 1)]
            if firm:                                                                              # nor does it turn on the grip (the game's sways up to 16 degrees while the other hand cocks the gun)
                for f, q in enumerate(here):
                    t = free(ev, f)[0] if free else 0.0
                    a_, b_ = np.array(wk.quat(rest_rel["bip01 r hand"][:3, :3]), float), np.array(wk.quat(q[:3, :3]), float)
                    m_ = a_ * (1 - t) + (b_ if a_ @ b_ >= 0 else -b_) * t
                    q[:3, :3] = mat(m_ / np.linalg.norm(m_))
                up = m["frames"][rest["bip01 r hand"]["parent"] - 1]["name"].lower()
                ob.setdefault("bip01 r hand", {})["rot"] = [(f, tuple(steady([at("bip01 r hand", "rot", 0), wk.quat(here[f][:3, :3] @ W[f]["fpv_weapon"][:3, :3] @ np.linalg.inv(W[f][up][:3, :3]))])[1])) for f in range(mx + 1)]
            away = [free(ev, f) if free else (0.0, np.zeros(3)) for f in range(mx + 1)]            # (how far the right hand is off the grip, 0 to 1, and where it goes instead of where the game's goes)
            slip = [(hold @ here[f] - grip_)[:3] for f in range(mx + 1)]            # the game's hand slides on the grip in some clips: held fast here
            new[root, "pos"] = [(f, at(root, "pos", f) + ((off - slip[f]) * (1 - away[f][0]) + np.array(away[f][1], float) * away[f][0]) @ W[f]["fpv_weapon"][:3, :3] @ np.linalg.inv(W[f]["a"][:3, :3])) for f in range(mx + 1)]
            for j in ("h",) + FINGERS:                                                            # h = the wrist
                if j in J and (np.any(J[j]) or np.any(J.get("s" + j, 0)) or still):
                    b, a0 = "bip01 r finger" + j if j != "h" else "bip01 r hand", np.array(J[j])
                    a1 = np.array(J.get("s" + j, a0))
                    if still and j != "h":                                                         # on the grip the fingers keep the resting hold, off it they do what the game's do
                        up_ = m["frames"][rest[b]["parent"] - 1]["name"].lower()
                        q0, k_ = np.array(wk.quat((rest_rel[b] @ np.linalg.inv(rest_rel[up_]))[:3, :3]), float), []
                        for f in range(mx + 1):
                            q1 = np.array(at(b, "rot", f), float); w_ = min(1.0, away[f][0] * still); q = q0 * (1 - w_) + (q1 if q0 @ q1 >= 0 else -q1) * w_
                            k_.append(mat(q / np.linalg.norm(q)))
                        new[b, "rot"] = list(enumerate(steady(wk.quat(turn((a0 + (a1 - a0) * share[f]) * (1 - min(1.0, away[f][0] * still))) @ k_[f]) for f in range(mx + 1))))
                        continue
                    new[b, "rot"] = list(enumerate(steady(wk.quat(turn((a0 + (a1 - a0) * share[f]) * (1 - away[f][0])) @ mat(at(b, "rot", f))) for f in range(mx + 1))))
        for (e, n, k), v in (tracks or {}).items():                                                # a part's own movement in one event: {(event, part, "pos"): [(frame, value)]}
            if e == ev:
                new[n, k] = v
        if shift:                                                                                 # gun, magazine and arms together: shift(event, frame) -> metres, the eye's axes
            for n in [q["name"].lower() for q in m["frames"] if not q["parent"]]:
                old = dict(new.get((n, "pos"), []))
                new[n, "pos"] = [(f, np.array(old.get(f, at(n, "pos", f)), float) + np.array(shift(ev, f), float)) for f in range(mx + 1)]
        if tilt:                                                                                  # and turned together, after the shift: tilt(event, frame) -> (turn in radians about x right, y up, z forward; the place that stays, metres) or None
            T = [tilt(ev, f) for f in range(mx + 1)]
            if any(t is not None for t in T):
                T = [(np.eye(3), np.zeros(3)) if t is None else (turn(t[0]), np.array(t[1], float)) for t in T]
                for n in [q["name"].lower() for q in m["frames"] if not q["parent"]]:
                    p_, r_ = dict(new.get((n, "pos"), [])), dict(new.get((n, "rot"), []))
                    new[n, "pos"] = [(f, (np.array(p_.get(f, at(n, "pos", f)), float) - c) @ t + c) for f, (t, c) in enumerate(T)]
                    new[n, "rot"] = list(enumerate(steady(wk.quat(mat(r_.get(f, at(n, "rot", f))) @ t) for f, (t, c) in enumerate(T))))
        objs, have = [], {}
        for o in a["objects"]:
            n = o["name"].lower()
            objs.append((o["name"], ob[n]))
            have[n] = ob[n]
        for (n, k), v in new.items():
            if n not in have:
                have[n] = {}
                objs.append((rest[n]["name"], have[n]))
            have[n][k] = [(f, tuple(float(x) for x in w)) for f, w in v]
            rest[n][k] = have[n][k][0][1]
        (out / f5.name).write_bytes(build(mx, objs, a["raw"][6:14]))
        h4.save(m, str(out / (f5.name[:-4] + ".4ds")))
        done.append(ev)
    return done
