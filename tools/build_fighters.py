"""Builds the game's two attacking fighters: the Macchi C.200 (la_ma200_let) and the Messerschmitt Bf 109 F-4/trop (la_Bf109Let).

    SCULTA_EXE=.../sculta blender -b --factory-startup -P tools/build_fighters.py -- --plane macchi|bf109 --game MODELS --out DIR [--stage body,wing,mech,far,model] [--draft] [--repaint]

--game    the folder with the game's model
--out     gets Models/ the model and Maps/: ...b (fuselage and tail), ...w (wings), ...m (everything else), ...l (levels 1 to 3), ...g and ...ga (glass and its opacity), ...p and ...pa (the turning propeller)

The shapes are in macchi_source.py and bf109_source.py, the paint in fighter_paint.py; the steps are those of build_jeep.py. All stages but the last can run at once.
What the game asks for by name (air_attack.cpp) stays: "listy", the blades, which it hides in flight; "bluur", the disc that it turns; the muzzle flashes "bilboard...". The wheels are up: these two only fly.
"""
import argparse
import importlib
import json
import math
import os
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Matrix

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_opel as opel           # noqa: E402    (its settings of build_jeep are all replaced below)
import build_jeep as j              # noqa: E402
import build_mg34 as b              # noqa: E402
import fighter_paint as colours     # noqa: E402
import hd2_4ds as h                 # noqa: E402
import paint                        # noqa: E402
import sculta                       # noqa: E402
import surf                         # noqa: E402
import vehicle_check                # noqa: E402

PLANES = {
    'macchi': {'model': 'la_ma200_let', 'shape': 'macchi_source', 'maps': 'la_mcn', 'bright': {'body': 0.375, 'wing': 0.360, 'mech': 0, 'far': 0.360}, 'glass': 'LA_M902.BMP', 'spinner': 0.10},
    'bf109': {'model': 'la_Bf109Let', 'shape': 'bf109_source', 'maps': 'la_m9n', 'bright': {'body': 0.440, 'wing': 0.430, 'mech': 0, 'far': 0.430}, 'glass': 'LA_M902.BMP', 'spinner': 0.22},
}
SIZES = {'body': 2048, 'wing': 2048, 'mech': 2048, 'far': 2048}
LETTER = {'body': 'b', 'wing': 'w', 'mech': 'm', 'far': 'l', 'glass': 'g'}
METRES = (35.0, 70.0, 150.0, 0.0)                       # up to where each level is drawn
KEPT = ('BODY', 'SEAT00', 'cameraFPV', 'cameraD', 'bluur', 'weapon')

j.AWAY = 20.0
j.MOVING = ('listy', 'glass')                           # these stand apart: they throw no shade on the rest
j.WHEELS = {}
j.MARGIN = 'SCALED'
opel.BACKED = ()


def cut_open(rule=None, angle=66):
    """A layout with cuts where `rule` (of a face's middle and direction, Blender's axes) changes, and along sharp edges."""
    def go(o):
        me = o.data
        bm = bmesh.new()
        bm.from_mesh(me)
        for e in bm.edges:
            f = e.link_faces
            e.seam = len(f) != 2 or e.calc_face_angle(0) > math.radians(angle) or bool(rule) and rule(f[0].calc_center_median(), f[0].normal) != rule(f[1].calc_center_median(), f[1].normal)
        bm.to_mesh(me)
        bm.free()
        for x in bpy.context.selected_objects:
            x.select_set(False)
        o.select_set(True)
        bpy.context.view_layer.objects.active = o
        if not me.uv_layers:
            me.uv_layers.new(name='UVMap')
        bpy.ops.object.mode_set(mode='EDIT')
        bpy.ops.mesh.select_all(action='SELECT')
        bpy.ops.uv.select_all(action='SELECT')
        bpy.ops.uv.unwrap(method='ANGLE_BASED', margin=0.001)
        bpy.ops.object.mode_set(mode='OBJECT')
    return go


def drum(axis_z, radius):
    """The cowling: outside and inside unrolled about the engine's axis."""
    def go(o):
        me = o.data
        uv = me.uv_layers.active.data
        for p in me.polygons:
            c, n = p.center, p.normal
            mid = math.atan2(c.y, c.z - axis_z)
            out = n.y * c.y + n.z * (c.z - axis_z) > 0
            for l in p.loop_indices:
                v = me.vertices[me.loops[l].vertex_index].co
                t = mid + (math.atan2(v.y, v.z - axis_z) - mid + math.pi) % (2 * math.pi) - math.pi
                r = math.hypot(v.y, v.z - axis_z)
                uv[l].uv = (v.y + 10, v.z) if abs(n.x) > 0.9 else (t * radius, v.x - (0 if out else 5) + (0.6 * (r - radius) if n.x > 0.5 else 0))
    return go


def layouts(shape):
    split = shape.P.nose / 1e3 - 4.33
    half = cut_open(lambda c, n: (c.y > 0, c.x > split))
    flat = cut_open(lambda c, n: n.z > 0)
    panel = cut_open(lambda c, n: (n.z > 0, abs(c.y) > 2.75))
    q = {'fuselage__skin': half, 'fuselage__fairing': cut_open(), 'engine__cowl': getattr(shape, 'COWL_LAYOUT', None) and half or drum(shape.AXIS / 1e3, 0.55), 'engine__lumps': cut_open(lambda c, n: n.y * c.y + n.z * (c.z - shape.AXIS / 1e3) > 0), 'fuselage__troughs': cut_open(lambda c, n: n.z > 0),
         'left_wing__skin': panel, 'right_wing__skin': panel, 'elevator__skin': flat, 'rudder__skin': cut_open(lambda c, n: n.y > 0), 'listy__blades': cut_open(lambda c, n: n.x > 0),
         'left_wing__legdoor': cut_open(), 'right_wing__legdoor': cut_open(), 'left_wing__wheeldoor': cut_open(), 'right_wing__wheeldoor': cut_open(), 'engine__intake': cut_open(angle=40)}
    for name in getattr(shape, 'OPENED', ()):
        q[name] = cut_open()
    return q


TEXELS = {'cockpit__dials': 2.6, 'cockpit__panel': 1.2, 'cockpit__face': 1.8, 'cockpit__tub': 0.5, 'cockpit__seat': 0.5, 'engine__cylinders': 0.9, 'engine__back': 0.2, 'engine__gills': 0.3, 'fuselage__wire': 0.3, 'fuselage__disc': 0.8,
          'listy__blades': 0.7, 'cockpit__jacket': 0.8, 'engine__caps': 0.6, 'engine__casebolts': 0.6}


def grouped(o):
    if o['paint'] == 'Camo' and not o['part'].startswith('cockpit'):
        return 'wing' if 'wing' in o['part'].split('__')[0] else 'body'
    return 'mech'


def parts_of(a, lv, folder, tag, glass=False):
    """The parts of one level as Blender objects, x ahead, y left, z up, in metres, one object for all pieces of a name; the levels side by side."""
    glb = os.path.join(folder, '%s_%s_%d.glb' % (a.plane, tag, lv))
    if os.path.exists(glb):
        os.remove(glb)
    code, said = sculta.run(a.shape.text(lv), glb)
    if code or not os.path.exists(glb):
        raise SystemExit(said)
    bpy.ops.import_scene.gltf(filepath=glb)
    bpy.context.view_layer.update()
    by = {}
    for o in [o for o in bpy.data.objects if o.type == 'MESH' and 'part' not in o]:
        part = o.name.split('.')[0].rsplit('_', 1)[0]
        if part.startswith('glass__') != glass:
            bpy.data.objects.remove(o)
            continue
        place = o.matrix_world.copy()
        o.data = o.data.copy()
        o.data.transform(place)
        o.matrix_world = Matrix()
        o.parent = None
        by.setdefault((part, o.data.materials[0].name.split('.')[0]), []).append(o)
    out = []
    for (part, kind), mine in sorted(by.items()):
        for o in mine:
            (o.data.uv_layers[0] if o.data.uv_layers else o.data.uv_layers.new()).name = 'UVMap'
        o = b.join(mine, part) if len(mine) > 1 else mine[0]
        o['part'], o['paint'], o['level'] = part, kind, lv
        if part == 'fuselage__skin':
            bm = bmesh.new()
            bm.from_mesh(o.data)
            C = np.array([f.calc_center_median()[:] for f in bm.faces]) * 1e3
            gone = a.shape.opening(*a.shape.P.back(np.stack((-C[:, 1], C[:, 2], C[:, 0]), 1)))
            bmesh.ops.delete(bm, geom=[f for f, q in zip(list(bm.faces), gone) if q], context='FACES')
            bm.to_mesh(o.data)
            bm.free()
        frame = part.split('__')[0]
        if frame in j.MOVING:
            o.data.transform(Matrix.Translation((j.AWAY * (1 + j.MOVING.index(frame)), 0, 0)))
        o.data.transform(Matrix.Translation((0, j.AWAY * lv, 0)))
        out.append(o)
    return out


def seen(parts):
    """seen_only() with the whole aeroplane as one frame: what lies inside the skin goes, whatever it belongs to."""
    for o in parts:
        o['own'] = o['part']
        if o['part'].split('__')[0] not in j.MOVING:
            o['part'] = 'all__' + o['part'].replace('__', '~')
            if o['own'] in j.LAYOUTS:
                j.LAYOUTS[o['part']] = j.LAYOUTS[o['own']]
    parts = j.seen_only(parts, whole=('all__engine~cowl',))      # (slivers of the cowling between its lumps show from few sides)
    for o in parts:
        o['part'] = o['own']
    return parts


def textures(o, names, which, a):
    """build_jeep's texture() for aeroplanes that stand side by side."""
    more = 1 if which == 'mech' else 2                   # painted at twice their size: thin lines stay whole
    size = SIZES[which] // (2 if a.draft else 1) * more
    pos, nrm, ids = j.maps(o, size)
    used = ids >= 0
    ao = j.shade_map(o, size, 24)[used].astype(float)
    p = pos[used].astype(float)
    away = np.round((p[:, 2]) / j.AWAY).astype(int)
    lv = np.array([x[2] for x in names])[ids[used]]
    p[:, 2] -= away * j.AWAY
    p[:, 0] += lv * j.AWAY
    A, B = opel.edges_in_the_light(o)
    k, e_lv = np.round(A[:, 2] / j.AWAY).astype(int), np.round(-A[:, 0] / j.AWAY).astype(int)
    d = np.full(len(p), 0.008, np.float32)
    for u, v in {(int(u), int(v)) for u, v in zip(away, lv)}:
        q, e = (away == u) & (lv == v), (k == u) & (e_lv == v)
        if e.any():
            back = np.array((-v * j.AWAY, 0, u * j.AWAY))
            d[q] = surf.near(p[q], A[e] - back, B[e] - back, 0.008)[0]
    how, noise, nrm, ids = colours.painted(a.shape), surf.par(paint.noise), nrm[used], ids[used]
    colour = np.empty((len(p), 3), np.float32)
    for at in range(0, len(p), 1500000):                  # (each texel for itself: in slices it needs a tenth of the memory)
        q = slice(at, at + 1500000)
        colour[q] = how(p[q], nrm[q].astype(float), ids[q], names, ao[q], d[q].astype(float), noise, j.letters, None)
    px = np.zeros((size, size, 3), np.float32)
    px[used] = np.clip(colour / 255, 0, 1)
    have = used
    if more > 1:
        k = size // more
        weight = used.reshape(k, more, k, more).sum((1, 3))
        px, have = px.reshape(k, more, k, more, 3).sum((1, 3)) / np.maximum(weight, 1)[..., None], weight > 0
    name = a.of['maps'] + LETTER[which] + '.bmp'
    b.save_bmp(j.finish(px, have, have, name, a.of['bright'][which]), os.path.join(a.out, 'Maps', name))


def grey(x):
    return np.repeat(x[..., None], 3, -1)


def donor_of(a):
    """The game's model with the frames that ours needs and nothing else, moved to where they belong here."""
    donor = h.load(os.path.join(a.game, a.of['model'] + '.4ds'))
    old = donor['frames']
    find = vehicle_check.VehicleChecker.matrices
    want = set(KEPT) | set(a.frames) | set(a.shape.POINTS)
    keep = [i for i, f in enumerate(old, 1) if f['name'] in want]
    number = {0: 0, **{i: k for k, i in enumerate(keep, 1)}}
    frames = donor['frames'] = [dict(old[i - 1], parent=number[old[i - 1]['parent']]) for i in keep]
    index = {f['name']: i for i, f in enumerate(frames)}
    like = dict(frames[index['cockpit']])
    for name in sorted(want - set(index) - set(KEPT)):
        print('  a new frame:', name)
        frames.append(dict(like, name=name))
        index[name] = len(frames) - 1
    for name, place in a.shape.POINTS.items():
        axes, at = find(frames)[frames[index[name]]['parent'] - 1]
        frames[index[name]]['pos'] = tuple(float(q) for q in (np.array(place) - np.array(at)) @ np.linalg.inv(np.array(axes)))
    disc = frames[index['bluur']]
    r = np.abs(np.frombuffer(disc['lods'][0]['vertices'], '<f4').reshape(-1, 8)[:, 0]).max()
    k = a.shape.AIRSCREW[1] / 1e3 * 1.05 / r
    disc['scale'] = (float(k), disc['scale'][1], float(k))
    return donor, find(frames)


def assembled(a):
    work = os.path.join(a.out, 'work')
    sets = {s: np.load(os.path.join(work, '%s_%s.npy' % (a.plane, s)), allow_pickle=True)[0] for s in LETTER}
    a.frames = sorted({k[0] for q in sets.values() for k in q})
    donor, world = donor_of(a)
    mats = donor['materials']
    plain = next(m for m in mats if m['flags'] == 0x00840001 and m['diffuse_map'])
    clear = next(m for m in mats if m['flags'] == 0x40048001 and m['diffuse_map'].upper() == a.of['glass'])
    turning = next(m for m in mats if m['flags'] == 0x50048001)
    neutral = next(m for m in mats if m['diffuse_map'].upper() in ('LA_MC13.BMP', 'LA_M906.BMP', 'LA_M903.BMP'))
    n = len(mats)
    up = a.of['maps'].upper()
    for s in LETTER:
        m = dict(clear if s == 'glass' else plain, diffuse_map=up + LETTER[s].upper() + '.BMP')
        if s == 'glass':
            m['alpha_map'] = up + 'GA.BMP'
            m['ambient'], m['diffuse'] = neutral['ambient'], neutral['diffuse']
        mats.append(m)
    turning['diffuse_map'], turning['alpha_map'] = up + 'P.BMP', up + 'PA.BMP'
    j.source_of = lambda frame: (frame, np.eye(3), 'vehicle')
    model = j.assembled(donor, [(sets[s], n + 1 + i) for i, s in enumerate(LETTER)], world, METRES, ('bluur',) + tuple(q for q in a.shape.POINTS if q.startswith('bilboard')), 1.0)
    model = h.without_unused_materials(model)
    print(a.of['model'])
    j.report(model)
    h.save(model, os.path.join(a.out, 'Models', a.of['model'] + '.4ds'))
    c, o = colours.blurred(256, getattr(a.shape, 'TIP', (150, 122, 50)), (40, 44, 48), a.of['spinner'])
    b.save_bmp(c, os.path.join(a.out, 'Maps', a.of['maps'] + 'p.bmp'))
    b.save_bmp(grey(o), os.path.join(a.out, 'Maps', a.of['maps'] + 'pa.bmp'))
    c, o = colours.glass(128)
    b.save_bmp(c, os.path.join(a.out, 'Maps', a.of['maps'] + 'g.bmp'))
    b.save_bmp(grey(o), os.path.join(a.out, 'Maps', a.of['maps'] + 'ga.bmp'))


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--plane', required=True, choices=sorted(PLANES))
    p.add_argument('--game', required=True)
    p.add_argument('--out', required=True)
    p.add_argument('--stage', default='body,wing,mech,far,glass,model')
    p.add_argument('--draft', action='store_true', help='textures of half the size, less tightly packed')
    p.add_argument('--repaint', action='store_true', help='only paint again what an earlier run has laid out')
    a = p.parse_args(sys.argv[sys.argv.index('--') + 1:])
    a.of = PLANES[a.plane]
    a.shape = importlib.import_module(a.of['shape'])
    work = os.path.join(os.path.abspath(a.out), 'work')
    for d in (work, os.path.join(a.out, 'Models'), os.path.join(a.out, 'Maps')):
        os.makedirs(d, exist_ok=True)
    if a.draft:
        j.PACK = 'AABB'
    j.LAYOUTS, j.TEXELS, j.ROUND = layouts(a.shape), dict(TEXELS, **getattr(a.shape, 'TEXELS', {})), ('cockpit__dials', 'engine__casebolts')

    for which in [s for s in a.stage.split(',') if s in LETTER]:
        kept = os.path.join(work, '%s_%s' % (a.plane, which))
        if a.repaint and which != 'glass':
            bpy.ops.wm.open_mainfile(filepath=kept + '.blend')
            o = bpy.data.objects[which]
            textures(o, json.loads(o['names']), which, a)
            continue
        bpy.ops.wm.read_factory_settings(use_empty=True)
        if which == 'glass':
            parts = [o for lv in range(4) for o in parts_of(a, lv, work, which, True)]
        elif which == 'far':
            parts = seen([o for lv in (1, 2, 3) for o in parts_of(a, lv, work, which)])
        else:                                               # the others' parts stay for the shade they throw
            parts = [o for o in seen(parts_of(a, 0, work, which)) if grouped(o) == which]
        o, names = j.together(parts, which)
        for _ in range(2):                                  # the first packing leaves small pieces far apart, the second one closes the gaps
            j.layout(o, 0.0016)
        np.save(kept + '.npy', [j.arrays(o, names)], allow_pickle=True)
        if which == 'glass':
            continue
        o['names'] = json.dumps(names)
        bpy.ops.wm.save_as_mainfile(filepath=kept + '.blend')
        textures(o, names, which, a)
    if 'model' in a.stage:
        assembled(a)


if __name__ == '__main__':
    main()
