"""Makes the shadow file (.6ds) of a vehicle of ours from its own meshes.

    python tools/own_shadow.py MODEL.4ds [MODEL.4ds ..] --out DIR         writes DIR/s<MODEL>.6ds

The game reads only s<model>.6ds, never the shadow model (.4ds) next to it, and a vehicle without one casts no shadow (tools/build_shadows.py explains the file).
Every mesh frame gives its simplest level that still has a shape. Such a part follows the frame of the same name: wheels turn, guns swing, a door that is gone casts nothing.
"""
import argparse
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_shadows            # noqa: E402
import hd2_4ds as h             # noqa: E402

LEFT_OUT = re.compile(r'BILLBOARD|sklo|(m2)?naboj|(m2)?pas|m2clanek', re.I)     # lights, glass, the cartridges in a belt
LEAST = 16                                                                      # vertices: what has fewer is the empty last level


def parts(model, left_out=LEFT_OUT):
    """The frames that cast a shadow, each with one level."""
    out = []
    for f in model['frames']:
        if f['type'] == h.FRAME_VISUAL and f.get('lods') and not left_out.match(f['name']):
            full = [l for l in f['lods'] if len(l['vertices']) >= LEAST * 32]
            if full:
                out.append(dict(f, lods=[full[-1]]))
    return out


def write(model, path):
    P = parts(model)
    data = build_shadows.convert(dict(model, frames=P))
    with open(path, 'wb') as f:
        f.write(data)
    print('  %s: %d parts, %d vertices, %d bytes' % (os.path.basename(path), len(P), sum(len(f['lods'][0]['vertices']) // 32 for f in P), len(data)))


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('models', nargs='+')
    p.add_argument('--out', required=True)
    a = p.parse_args()
    for m in a.models:
        write(h.load(m), os.path.join(a.out, 's%s.6ds' % os.path.splitext(os.path.basename(m))[0]))
