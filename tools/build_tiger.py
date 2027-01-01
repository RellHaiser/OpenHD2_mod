"""The steps by which a tank is built on the game's frames: the parts of a level, their layout and texture, tracks, wheels, what the driver sees. build_panzer3.py runs them, and each tank's own file
(build_tiger_e.py, build_panther.py ...) sets here what is its own: `shape`, `tracks`, `KEPT`, `STRIPS`, `FLAT`. docs/Vehicle_Pipeline.md explains the steps.
"""
import json
import os
import re
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_jeep as j              # noqa: E402
import build_mg34 as b              # noqa: E402
import hd2_4ds as h                 # noqa: E402
import paint                        # noqa: E402
import sculta                       # noqa: E402
import surf                         # noqa: E402
import surface_maps                 # noqa: E402
import tiger_source as shape        # noqa: E402
import tiger_tracks as tracks       # noqa: E402
import vehicle_check                # noqa: E402

METRES = (15.0, 31.0, 62.0, 0.0)                        # up to where each level is drawn
# What one sees from the seats, the driver's wheel: the game's own
KEPT = ('VIEW00', 'Torus01', 'ChamferBox01', 'VIEW01', 'Zamerovac01', 'VIEW02', 'Zamerovac02', 'VIEW03', 'ChamferBox03', 'SWHEEL')
STRIPS = {'STRIPR00': 1, 'STRIPL00': -1}
TURRET = 'turret'
M = 1e-3

j.SIZES[TURRET] = 2048
j.MOVING = ('WHO', 'WHI', 'SPR', 'IDL')
j.ROUND = ()
j.LAYOUTS = {}
j.TEXELS = {}
FLAT = ()                                               # plates: every face is lit by itself


def parts_of(a, lv, folder, tag=''):
    """The parts of one level as Blender objects, x ahead, y left, z up, in metres; the moving ones beside the tank, the levels side by side."""
    glb = os.path.join(folder, '%s_%d.glb' % (tag or 'tank', lv))
    if os.path.exists(glb):
        os.remove(glb)
    code, said = sculta.run(shape.text(lv, a.early), glb)
    if code or not os.path.exists(glb):
        raise SystemExit(said)
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=glb)
    out = []
    for o in sorted((o for o in bpy.data.objects if o not in before and o.type == 'MESH'), key=lambda o: o.name):
        part = re.sub(r'_\d+$', '', o.name.split('.')[0])
        frame = part.split('__')[0]
        place = o.matrix_world.copy()
        o.data = o.data.copy()
        if frame in j.MOVING:
            place = Matrix.Translation((j.AWAY * (1 + j.MOVING.index(frame)), 0, 0)) @ place
        o.data.transform(place)
        o.matrix_world = Matrix()
        o.parent = None
        o['part'], o['paint'], o['level'] = part, o.data.materials[0].name.split('.')[0], lv
        o.data.transform(Matrix.Translation((0, j.AWAY * lv, 0)))
        out.append(o)
    return out


def flat_normals(o, names):
    me = o.data
    part = [v.value for v in me.attributes['part'].data]
    N = [Vector(c.vector) for c in me.corner_normals]
    for p in me.polygons:
        if names[part[p.index]][0].split('__')[1] in FLAT:
            for l in p.loop_indices:
                N[l] = p.normal.copy()
    me.normals_split_custom_set(N)


def specks(model, world, old):
    """A wheel's size in the game is the height of its mesh: where the new one is smaller, a speck above and below keeps the old height."""
    for f in model['frames']:
        if not re.match(r'WH[LR]\d\d$', f['name']):
            continue
        l = f['lods'][0]
        V = np.frombuffer(l['vertices'], '<f4').reshape(-1, 8)
        low, high = old[f['name']]
        axes, at = world[f['name']]
        inv = np.linalg.inv(np.array(axes))
        for y, short in ((low, V[:, 1].min() + at[1] - low), (high, high - V[:, 1].max() - at[1])):
            if short > 1e-4:
                n = len(l['vertices']) // 32
                p = (np.array((at[0], y, at[2])) - np.array(at)) @ inv
                l['vertices'] += np.array([(*p, 0, 1, 0, *V[0, 6:])] * 3, '<f4').tobytes()
                g = l['groups'][0]
                g['faces'] += np.array((n, n + 1, n + 2), '<u2').tobytes()


def put_tracks(model, world, wheels, solid, keyed):
    for f in model['frames']:
        if f['name'] in STRIPS:
            data, groups, n = b'', [], 0
            for (V, F), material in zip(tracks.mesh(wheels, STRIPS[f['name']]), (solid, keyed)):
                v, q = j.packed(V, F + n, place=world[f['name']])
                data += v
                n += len(V)
                groups.append({'faces': q, 'material': material})
            f['lods'] = [{'distance': 0.0, 'unk': 0, 'vertices': data, 'groups': groups}]


def see_through(model, places, eye='CAMERAFPVDriver', wide=32, high=20, reach=1.5, lean=-0.5):
    """The driver looks through our armour: faces turned to his eye, straight ahead of it and no further than `reach`, go. (From outside they are not seen: they are the backs of the plate and of the
    visor. The game draws a face from its front only, so the outer plate is no hindrance.)"""
    at = {f['name']: q for f, q in zip(model['frames'], places)}
    eye = np.array(at[eye][1])
    rays = np.array([(np.tan(np.radians(x)), np.tan(np.radians(y)), 1.0) for x in np.linspace(-wide, wide, 65) for y in np.linspace(-high, high, 41)])
    gone = {}
    for i, f in enumerate(model['frames']):
        if not f.get('lods') or f['name'] in KEPT or f['name'] in STRIPS:
            continue
        q = np.array(list(vehicle_check.VehicleChecker.points(f, places[i])))
        for g in f['lods'][0]['groups']:
            t = np.frombuffer(g['faces'], '<u2').reshape(-1, 3)
            a, u, w = q[t[:, 0]], q[t[:, 1]] - q[t[:, 0]], q[t[:, 2]] - q[t[:, 0]]
            n = np.cross(u, w)
            back = n[:, 2] < lean * np.linalg.norm(n, axis=1)
            hit = np.zeros(len(t), bool)
            for k in np.flatnonzero(back & (q[t][:, :, 2].max(1) > eye[2])):
                d = rays @ n[k]
                far = ((a[k] - eye) @ n[k]) / np.where(d < 0, d, -1.0)
                p = eye + rays * far[:, None] - a[k]
                uu, uw, ww = u[k] @ u[k], u[k] @ w[k], w[k] @ w[k]
                pu, pw, m = p @ u[k], p @ w[k], uu * ww - uw * uw
                b, c = (ww * pu - uw * pw) / m, (uu * pw - uw * pu) / m
                hit[k] = ((d < 0) & (far > 0) & (far < reach) & (b >= 0) & (c >= 0) & (b + c <= 1)).any()
            if hit.any():
                gone[f['name']] = gone.get(f['name'], 0) + int(hit.sum())
                g['faces'] = t[~hit].astype('<u2').tobytes()
    print("  the driver's view: without %s" % ', '.join('%d faces of %s' % (n, x) for x, n in gone.items()))


def laid_out(a, work, tex, parts, margin, how):
    """The parts as one object with its layout and its texture; returns its arrays. The layout takes longest: --repaint takes that of the last run."""
    kept = os.path.join(work, tex + '.blend')
    if a.repaint:
        bpy.ops.wm.open_mainfile(filepath=kept)
        o = bpy.data.objects[tex]
        names = [tuple(x) for x in json.loads(o['names'])]
    else:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        o, names = j.together(j.seen_only(parts()), tex)
        flat_normals(o, names)
        o.name = tex
        j.layout(o, margin)
        o['names'] = json.dumps(names)
        np.save(os.path.join(work, tex + '.npy'), [j.arrays(o, names)], allow_pickle=True)
        bpy.ops.wm.save_as_mainfile(filepath=kept, compress=True)
    if not a.shape:
        j.texture(o, names, tex, a, how)
    return np.load(os.path.join(work, tex + '.npy'), allow_pickle=True)[0]


def track_maps(a, name, dust, dusty, burnt=False):
    keep = {} if a.jeep.surface and not burnt else None
    solid, keyed, full = tracks.textures(surf.par(paint.noise), dust, dusty, burnt, *(() if keep is None else (keep,)))
    b.save_bmp(solid[::-1] / 255, os.path.join(a.out, 'Maps', name + 'k.bmp'))
    tracks.save_keyed(keyed, full, os.path.join(a.out, 'Maps', name + 'h.bmp'))
    if keep:
        track_surface(keep, os.path.join(a.out, 'Maps', name + 'k'))


def track_surface(keep, path):
    """The normal and the specular map of a track's solid texture, from the slopes and the gloss its `textures` kept."""
    n = np.concatenate((-keep['slope'], np.ones((*keep['gloss'].shape, 1))), 2)
    n = (n / np.linalg.norm(n, axis=2, keepdims=True))[::-1]
    gloss = keep['gloss'][::-1]
    surface_maps.save(path, n[..., :2], np.repeat(0.05 + 0.6 * gloss[..., None], 3, 2), (0.18 + 0.9 * gloss).clip(0, 1), j.SMALLER)
