"""clips.py : our copy of the game's eight #FPVEnfield clips. Hands, camera and timing stay; only the parts' places change to where they are on revolver.py's gun:
hinge (7 mm), latch and trigger pivot; the cylinder swings about our hinge, rounds and speed loader follow it while they are near. The trigger turns about its pin instead of sliding.
The right hand lies on our grip as grip_fit.py found it (fingers.json): moved a little, thumb along the frame, index on the trigger.
make(OUT) writes both files of every clip."""
import glob
import json
import os
import struct
from pathlib import Path

import numpy as np

import config
import hd2_4ds as h4
import hd2_5ds as h5
import weapon_kit as wk

BASE = "#FPVEnfield"
PULL = float(os.environ.get("NO2_PULL", .95))                           # share of the stock trigger's 27 degrees


def places():
    import revolver as R
    p = lambda q: np.array([0.0, R.Y(q[1]), R.Z(q[0])]) * 1e-3
    return dict(gunpoint=p(R.HINGE), safety=p(R.LATCH), hammer=p(R.HAMMER), cock=p(R.TRIGGER), barrel=np.array([0.0, R.CH, R.CZ]) * 1e-3)


def _ease(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return 1 - t * t * (3 - 2 * t)


def _keys(a, o):
    """Every track of an object as it stands in the file, double keys included: {'rot': [(frame, value)]}."""
    r = {}
    for k, (frs, off) in h5.tracks(a, o).items():
        w = 4 if k == "rot" else 3
        r[k] = [(f, struct.unpack_from("<%df" % w, a["raw"], off + 4 * w * i)) for i, f in enumerate(frs)]
    return r


def _at(keys, f):
    """Value at frame f. The game's clips have two keys for some frames: the later one counts, as in weapon_kit.pose_clip."""
    fr = [k for k, _ in keys]
    i = max([j for j, k in enumerate(fr) if k <= f], default=0)
    v = np.array(keys[i][1], float)
    if i + 1 < len(keys) and fr[i] < f and fr[i + 1] > fr[i]:
        u, b = (f - fr[i]) / (fr[i + 1] - fr[i]), np.array(keys[i + 1][1], float)
        v = v * (1 - u) + (b if len(v) == 3 or v @ b >= 0 else -b) * u
    return v / np.linalg.norm(v) if len(v) == 4 else v


def _build(mx, objs, stamp):
    """h5.build without its rule that frames must ascend."""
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


def turn(v):
    """Turn about v (its length = the angle), for row vectors."""
    a = np.linalg.norm(v)
    if a < 1e-9:
        return np.eye(3)
    k = np.array(v) / a
    X = np.array([[0, k[2], -k[1]], [-k[2], 0, k[0]], [k[1], -k[0], 0]])
    return np.eye(3) + np.sin(a) * X + (1 - np.cos(a)) * X @ X


GRIP = np.array([0.0, .008, -.036, 1.0])                                # a point in the middle of the grip, in the gun's axes


def slip(ev, mx):
    """How far the hand has slid off that point in every frame of the game's clip (gun axes): up to 36 mm while the gun is drawn, 19 mm in one frame of Shot1."""
    src = config.UNPACKED_MODELS_DIR
    rel = lambda Q: Q["Bip01 R Hand"] @ np.linalg.inv(Q["fpv_weapon"])
    here = GRIP @ np.linalg.inv(rel(wk.pose_clip(BASE + "Idle1", 0, models_dir=src)[0]))
    return [(here @ rel(wk.pose_clip(BASE + ev, k, models_dir=src)[0]) - GRIP)[:3] for k in range(mx + 1)]


def hand(ev, at, ang, mx):
    """The right hand's new keys, held fast to the grip: {(joint, track): [(frame, value)]}."""
    f = Path(__file__).with_name("fingers.json")
    if not f.exists():
        return {}
    J, new = json.loads(f.read_text()), {}
    mat = lambda q: wk.trs((0, 0, 0), q, (1, 1, 1))[:3, :3]
    off, root, sl = np.array(J.pop("off")) * 1e-3, "bip01 r clavicle", slip(ev, mx)
    new[root, "pos"] = [(k, at(root, "pos", k) + (off - sl[k]) @ mat(at("fpv_weapon", "rot", k)) @ np.linalg.inv(mat(at("a", "rot", k)))) for k in range(mx + 1)]
    for j in ("h", "0", "01", "1", "11", "12", "2", "21", "22", "3", "31", "32", "4", "41", "42"):      # h = the wrist
        if j not in J:
            continue
        b, a0 = "bip01 r finger" + j if j != "h" else "bip01 r hand", np.array(J[j])
        a1 = np.array(J.get("s" + j, a0))                               # with the trigger pulled
        last, r = None, []
        for k in range(mx + 1):
            u = min(1.0, abs(ang[k]) / np.radians(26.0))
            q = np.array(wk.quat(turn(a0 + (a1 - a0) * u) @ mat(at(b, "rot", k))), float)
            q = -q if last is not None and q @ last < 0 else q
            r.append((k, q))
            last = q
        new[b, "rot"] = r
    return new


def make(out):
    out, src, P, done = Path(out), Path(config.UNPACKED_MODELS_DIR), places(), []
    for f5 in sorted(glob.glob(str(src / (BASE + "*.5DS")))):
        f5 = Path(f5)
        m, a = h4.load(str(f5)[:-4] + ".4ds"), h5.load(str(f5))
        mx = a["frames"]
        rest = {f["name"].lower(): f for f in m["frames"]}
        ob = {o["name"].lower(): _keys(a, o) for o in a["objects"]}
        assert _build(mx, [(o["name"], ob[o["name"].lower()]) for o in a["objects"]], a["raw"][6:14])[18:22] == a["raw"][18:22]
        at = lambda n, k, f: _at(ob[n][k], f) if k in ob.get(n, {}) else np.array(rest[n][k], float)
        new = {}
        for n in ("gunpoint", "safety", "hammer", "cock"):
            new[n, "pos"] = [(0, P[n])]
        ang = []
        for f in range(mx + 1):
            q = at("cock", "rot", f)
            q = q / np.linalg.norm(q)
            v = 2 * np.arctan2(q[0], q[3])
            ang.append((v + np.pi) % (2 * np.pi) - np.pi)
        r0 = np.array(rest["cock"]["rot"], float)
        assert abs(r0[1:3]).max() < 1e-3
        new["cock", "rot"] = [(f, np.array([np.sin(v * PULL / 2), 0, 0, np.cos(v * PULL / 2)])) for f, v in enumerate(ang)]
        new.update(hand(f5.name[len(BASE):-4], at, ang, mx))
        cyl, amm, loa = [], [], []
        for f in range(mx + 1):
            T = np.array(h5.quat_matrix(at("gunpoint", "rot", f)))
            c = P["gunpoint"] + (P["barrel"] - P["gunpoint"]) @ T
            old = at("barrel", "pos", f)
            am, lo = at("ammo", "pos", f), at("speedloader", "pos", f)
            d = c - old
            cyl.append((f, c))
            amm.append((f, am + d * _ease(np.linalg.norm(am - old), .010, .120)))
            loa.append((f, lo + d * _ease(np.linalg.norm(lo - old), .045, .150)))
        new["barrel", "pos"], new["ammo", "pos"], new["speedloader", "pos"] = cyl, amm, loa
        objs = []
        have = {}
        for o in a["objects"]:
            n = o["name"].lower()
            keys = ob[n]
            objs.append((o["name"], keys))
            have[n] = keys
        for (n, k), v in new.items():
            if n not in have:
                have[n] = {}
                objs.append((rest[n]["name"], have[n]))
            have[n][k] = [(f, tuple(float(x) for x in w)) for f, w in v]
            rest[n]["pos" if k == "pos" else "rot"] = have[n][k][0][1]
        (out / f5.name).write_bytes(_build(mx, objs, a["raw"][6:14]))
        h4.save(m, str(out / (f5.name[:-4] + ".4ds")))
        done.append(f5.name[len(BASE):-4])
    return done
