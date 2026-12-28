"""look_glb.py GUN.glb OUT.png view... : a finished Sculta shape before baking, one colour per part. view = yaw:pitch:x:y:z:width (metres; yaw 0 = right, 180 = left, 90 = front, 270 = behind). NO=part,part leaves parts out."""
import os
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path[:0] = [str(Path(__file__).resolve().parent)]
import close as C
import sculta as SC

COL = dict(wood_handle=(120, 72, 42), wood_butt=(120, 72, 42), wood_grip=(120, 72, 42), wood_fore=(120, 72, 42), upper=(98, 100, 102), plate=(125, 125, 122), lever=(150, 150, 148), pin=(165, 163, 158), block=(104, 106, 108), lower=(112, 46, 38), grip=(60, 60, 62), wood=(120, 72, 42), bolt=(170, 168, 164), handle=(150, 150, 150), round=(175, 138, 76), guide=(150, 155, 160), inner=(15, 15, 16), mag=(70, 76, 88), screw=(160, 158, 150), button=(130, 132, 134), trigger=(140, 138, 130), housing=(104, 108, 114),
           stock=(110, 108, 104), butt=(96, 92, 88), frame=(122, 122, 120), rsight=(120, 124, 130), fsight=(108, 104, 98), nut=(112, 110, 106))


def mesh(glb):
    """Points with normals and a colour each (as a one-row texture)."""
    V, F, T, n = [], [], [], 0
    parts = [q for q in SC.load(glb) if q[0] not in os.environ.get("NO", "").split(",")]
    for k, (name, v, f) in enumerate(parts):
        N = SC.normals(v, f).reshape(-1, 3)
        V.append(np.c_[v[f.ravel()], N, np.full((len(N), 1), (k + .5) / len(parts)), np.full((len(N), 1), .5)])
        F.append(np.arange(len(N)).reshape(-1, 3) + n)
        T.append(COL.get(name, (92, 94, 98)))
        n += len(N)
    return np.vstack(V), np.vstack(F), np.repeat(np.array(T, float)[None], 2, 0)


if __name__ == "__main__":
    vs = [[float(q) for q in v.split(":")] for v in sys.argv[3:]]
    V, F, t = mesh(sys.argv[1])
    C.smooth = lambda tex, x, y: tex[0, np.clip(np.round(x).astype(int), 0, tex.shape[1] - 1)]                 # one colour a part, not mixed
    R = [C.draw(V, F, t, (v[0], v[1], v[2] * 1e3, v[3] * 1e3, v[4] * 1e3, v[5] * 1e3), 1140, 700) for v in vs]
    c = 2 if len(R) > 1 else 1
    im = Image.new("RGB", (1140 * c, 700 * -(-len(R) // c)))
    for i, r in enumerate(R):
        im.paste(Image.fromarray(r), (i % c * 1140, i // c * 700))
    im.save(sys.argv[2])
