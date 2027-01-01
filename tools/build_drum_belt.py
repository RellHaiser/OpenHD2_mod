"""The belt in the Gurttrommel of the carried MG 34 and MG 42 and of the BMW's MG 34: one sees its rounds from close by, in the drum's opening when it is changed.
So its round has a nearest level of its own, with the real link about the case; from 2 m on it is the one of the mounted guns' belts.

    blender -b --factory-startup -P tools/build_drum_belt.py -- --glb DIR --mods mods --maps

--glb   holds Gurt34 (_textured.glb, _BaseColor / _ORM / _Normal .png)

It writes Models/belt_gurt34.4ds and Maps/w_gurt34.bmp, with its normal and specular maps, to mods/MG34 and mods/MG42, with the picture of the farther level
(w_mg34belt). The round is that of source_models/Gurt34. tools/build_belts.py then puts the belt's way into the guns' models."""
import argparse
import os
import shutil
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_mg34 as b           # noqa: E402
import build_mg34_lafette as laf  # noqa: E402
import hd2_4ds as h              # noqa: E402

NAME = 'gurt34'
SHARES = {'round': 0.60, 'link': 0.45}       # of the source's triangles
SIZE = 512
NEAR = 2.0                                   # metres
FARTHER = (8.0, 20.0)


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--glb', required=True)
    p.add_argument('--mods', required=True)
    p.add_argument('--maps', action='store_true')
    a = p.parse_args(sys.argv[sys.argv.index('--') + 1:])
    a.size = SIZE
    a.out = os.path.join(a.mods, 'MG34')
    b.reset()
    parts = laf.load_round(a)
    everything = {n: set(range(len(o.data.polygons))) for n, o in parts.items()}
    low = b.join([b.reduced(o, everything[n], SHARES[n]) for n, o in parts.items()], 'belt')
    b.shade(low, 50)
    b.unwrap(low, 0.006)
    sources = list(parts.values())
    b.texture(a, low, b.bake(low, sources, SIZE, 0.0006, 0.0025), sources, 0.27, 'w_' + NAME, shade=1.0)
    belt = h.load(os.path.join(a.mods, 'MG34_Ground', 'Models', 'belt_mg34.4ds'))
    belt['materials'].append(b.textured(belt['materials'][0], 'w_%s.bmp' % NAME))
    f = belt['frames'][0]
    far = [dict(l, distance=d * d) for l, d in zip(f['lods'], FARTHER)]
    f['lods'] = [b.level(low, b.placer(0, 0), len(belt['materials']), NEAR)] + far
    path = os.path.join(a.out, 'Models', 'belt_%s.4ds' % NAME)
    h.save(belt, path)
    print('belt_%s round: %s vertices' % (NAME, b.count(f)))
    other = os.path.join(a.mods, 'MG42')
    shutil.copy2(path, os.path.join(other, 'Models'))
    for stem, source in (('w_' + NAME, a.out), ('w_mg34belt', os.path.join(a.mods, 'MG34_Ground'))):
        for end in ('.bmp', '_normal.dds', '_specular.dds'):
            for mod in (a.out, other):
                if mod != source:
                    shutil.copy2(os.path.join(source, 'Maps', stem + end), os.path.join(mod, 'Maps'))


if __name__ == '__main__':
    main()
