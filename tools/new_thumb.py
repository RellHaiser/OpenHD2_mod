"""new_thumb.py : lays the right thumb of finished clips another way, without making them again.

    python tools/new_thumb.py MODELS BASE fingers.json X,Y,Z BEND [EVENT:frame=away,...]

X,Y,Z and BEND: the turns of the joints "0" and "01" (radians, as hand_fit.py writes them) instead of those in fingers.json, which gets them too. EVENT: how far the hand is off the grip there (0 to 1, by frame, as the gun's
COCK in its *_clips.py); the thumb keeps the clip's own pose then. The result is what own_clips.make would give with these fingers, but the left hand and everything else stay as they are."""
import glob
import json
import sys
from pathlib import Path

import numpy as np

sys.dont_write_bytecode = True
sys.path[:0] = [str(Path(__file__).resolve().parent)]
import hd2_5ds as h5
import own_clips as OC
import weapon_kit as wk


def change(models, base, old, new, away):
    for path in sorted(glob.glob(glob.escape(str(models)) + "/" + glob.escape(base) + "*.5DS")):
        a, ev = h5.load(path), Path(path).name[len(base):-4]
        objs = [(o["name"], OC.keys_of(a, o)) for o in a["objects"]]
        done = 0
        for name, keys in objs:
            j = name.lower().removeprefix("bip01 r finger")
            if j not in ("0", "01"):
                continue
            o = []
            for f in range(a["frames"] + 1):
                t = float(np.interp(f, *zip(*away[ev]))) if ev in away else 0.0
                on = 1 - t * t * (3 - 2 * t)
                o.append(wk.quat(OC.turn(np.array(new[j]) * on) @ OC.turn(np.array(old[j]) * on).T @ OC.mat(OC.key_at(keys["rot"], f))))
            keys["rot"] = [(f, tuple(map(float, q))) for f, q in enumerate(OC.steady(o))]
            done += 1
        if done != 2:
            sys.exit("%s: %d thumb joints" % (path, done))
        Path(path).write_bytes(OC.build(a["frames"], objs, a["raw"][6:14]))
        print(Path(path).name)


if __name__ == "__main__":
    models, base, fingers, turns, bend, *rest = sys.argv[1:]
    old = json.loads(Path(fingers).read_text())
    new = {**old, "0": [float(v) for v in turns.split(",")], "01": [0.0, float(bend), 0.0]}
    away = {ev: [(float(f), float(v)) for f, v in (q.split("=") for q in k.split(","))] for ev, k in (r.split(":") for r in rest)}
    change(models, base, old, new, away)
    Path(fingers).write_text(json.dumps(new, indent=1))
