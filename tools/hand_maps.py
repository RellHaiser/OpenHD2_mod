"""hand_maps.py : the normal and the specular map of a gun that bake.py laid out and `paint.py ... --maps` painted (docs/Weapon_Pipeline.md, "Normal and specular maps").

    blender -b --factory-startup -t 4 -P tools/hand_maps.py -- <gun>_fpv.npz <gun>_fpv_shown.npz <OUT without ending> [--rounded MM] [--apart] [--specular-only]

The mesh is the finished one: bake.py's first file, which the models are put together from. Its edges are rounded by --rounded millimetres (1), and what
the paint said about grooves, stamps and scratches comes on top. --apart: no moving part rounds the edges of another that it sits close to (a cap on its
thread). --specular-only is for the carried model. Give full paths: Blender does not look in the current folder.
"""
import os
import sys

import bpy
import numpy as np

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import surface_maps

SWAP = [0, 2, 1]                                         # the game has y up


def mesh(z, apart=False):
    """All parts of the first-person model as one object, with the normals and the layout that are in the file. `apart`: 2 m from each other."""
    v, f, n = [], [], 0
    for key in z.files:
        if key.startswith('v|'):
            v.append(z[key] + np.r_[2.0 * apart * len(v), np.zeros(7)])
            t = z['f' + key[1:]]
            f.append(t[(t != np.roll(t, 1, 1)).all(1)][:, ::-1] + n)                     # some guns have a few with the same corner twice: Blender may crash on them
            n += len(v[-1])
    v, f = np.concatenate(v), np.concatenate(f)
    me = bpy.data.meshes.new('gun')
    me.from_pydata(v[:, SWAP].tolist(), [], f.tolist())
    assert len(me.polygons) == len(f)
    corner = np.empty(len(me.loops), 'i4')
    me.loops.foreach_get('vertex_index', corner)
    uv = np.stack((v[:, 6], 1 - v[:, 7]), 1)[corner]
    me.uv_layers.new(name='UV').data.foreach_set('uv', uv.astype('f4').ravel())
    me.polygons.foreach_set('use_smooth', np.ones(len(f), bool))
    me.normals_split_custom_set(v[:, 3:6][:, SWAP][corner].tolist())
    o = bpy.data.objects.new('gun', me)
    bpy.context.scene.collection.objects.link(o)
    return o


def rounded(o, size, radius, samples=64):
    """The directions of the surface with its edges rounded, size x size x 3, and which texels have any."""
    scene = bpy.context.scene
    scene.render.engine, scene.cycles.device, scene.cycles.samples = 'CYCLES', 'CPU', samples
    scene.view_settings.view_transform = 'Raw'
    mat = bpy.data.materials.new('normals')
    mat.use_nodes = True
    t = mat.node_tree
    t.nodes.clear()
    out, glow, bevel, image = (t.nodes.new('ShaderNode' + q) for q in ('OutputMaterial', 'Emission', 'Bevel', 'TexImage'))
    bevel.samples, bevel.inputs['Radius'].default_value = 8, radius
    t.links.new(bevel.outputs[0], glow.inputs[0])
    t.links.new(glow.outputs[0], out.inputs[0])
    o.data.materials.clear()
    o.data.materials.append(mat)
    image.image = bpy.data.images.new('normals', size, size, float_buffer=True, alpha=True, is_data=True)
    image.image.generated_color = (0, 0, 0, 0)
    t.nodes.active = image
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.bake(type='EMIT', use_clear=True, margin=0)
    px = np.empty(size * size * 4, 'f4')
    image.image.pixels.foreach_get(px)
    n = px.reshape(size, size, 4)[..., :3]
    long = np.linalg.norm(n, axis=2, keepdims=True)
    return n / np.maximum(long, 1e-6), long[..., 0] > .3


def bled(a, used, steps):
    """Carried on past the edges of the layout's pieces."""
    a, used = a.copy(), used.copy()
    for _ in range(steps):
        total, count = np.zeros_like(a), np.zeros(used.shape, 'f4')
        for step, ax in ((1, 0), (-1, 0), (1, 1), (-1, 1)):
            total += np.roll(a * used[..., None], step, ax)
            count += np.roll(used, step, ax)
        new = ~used & (count > 0)
        a[new] = total[new] / count[new][:, None]
        used |= new
    return a


def main():
    a = sys.argv[sys.argv.index('--') + 1:]
    alone = '--specular-only' in a
    radius = float(a[a.index('--rounded') + 1]) / 1000 if '--rounded' in a else .001
    z, shown, path = np.load(a[0]), np.load(a[1]), a[2]
    used = shown['used'][::-1]                           # row 0 at the bottom, as Blender's pictures
    size, bent, how = len(used), None, 'no normal map'
    look = bled(np.concatenate((shown['light'], shown['gloss'][..., None]), 2)[::-1], used, 12)
    if not alone:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        o = mesh(z, '--apart' in a)
        normals, there = rounded(o, size, radius)
        there &= used
        height = bled(shown['height'][::-1][..., None], used, 4)[..., 0]                # (a step at a piece's end would be a slope)
        bent = surface_maps.bend(o, normals, height) * there[..., None]
        how = 'bent %.0f%% of the texels by more than 5 degrees' % (100 * (np.hypot(*bent[there].T) > .087).mean())
        bent = bled(bent, there, 12)
    surface_maps.save(path, bent, look[..., :3], look[..., 3])
    light = shown['light'][shown['used']]
    print('%s: highlight %.2f (p95 %.2f), gloss %.2f, %s' % (os.path.basename(path), light.mean(), np.percentile(light.mean(1), 95),
                                                             shown['gloss'][shown['used']].mean(), how), flush=True)


if __name__ == '__main__':
    main()
