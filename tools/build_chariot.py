"""Builds the game's mini-submarine, la_minipon: a new Chariot Mk I on the game's frames, and its shadow.

    SCULTA_EXE=.../sculta blender -b --factory-startup -P tools/build_chariot.py -- --game MODELS --out DIR [--stage hull,top,mech,far,model] [--draft] [--repaint] [--no-maps]

--game    the game's la_minipon.4ds (models.dta)
--out     gets Models/la_minipon.4ds, sla_minipon.6ds and Maps/: la_charioth.bmp (hull, warhead, tail), la_chariott.bmp (breakwater, tank, locker, plates),
          la_chariotm.bmp (instruments, valves, propeller), la_chariotl.bmp (levels 1 to 3); the first three also with the normal and specular maps that OpenHD2 reads

The shape is in chariot_source.py and chariot_parts.py, the paint in chariot_paint.py; the steps are those of build_bedford.py. All stages but the last can run at once.
What the game's code needs is little (OpenHD2's src/game/submarine.cpp): BODY, the two seats and their cameras, the propeller `sroub`, which it turns about its own axis, and
the balls round the boxes below BODYCOLB00, which it hits things with. All of that stays; the warhead, a metre longer than the game's, gets three balls more.
There is no wreck and no hit zones: nothing in the game damages it.
"""
import argparse
import copy
import json
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Matrix

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_opel as opel           # noqa: E402    (its settings of build_jeep are all replaced below)
import build_jeep as j              # noqa: E402
import build_mg34 as b              # noqa: E402
import chariot_source as shape      # noqa: E402
import hd2_4ds as h                 # noqa: E402
import own_shadow                   # noqa: E402
import paint                        # noqa: E402
import sculta                       # noqa: E402
import surf                         # noqa: E402
import surface_maps                 # noqa: E402
import vehicle_check                # noqa: E402
from chariot_paint import painted   # noqa: E402

MODEL = 'la_minipon'
SHIFT = 0.085                                           # the hull's middle in the game's model
METRES = (15.0, 32.0, 70.0, 0.0)                        # up to where each level is drawn
SETS = {'hull': 'h', 'top': 't', 'mech': 'm', 'far': 'l'}
SIZES = {'hull': 2048, 'top': 2048, 'mech': 1024, 'far': 1024}
BRIGHT = {'hull': 0.200, 'top': 0.200, 'mech': 0.210, 'far': 0.200}
HULL = 'hull tail warhead straps flange flangebolts collar skids drains rail railposts pipe fuse fuseknob fusebolts clamps hooks bracket lever'.split()
BALLS = 3

j.MOVING = ()
j.WHEELS = {}
opel.SHIFT = 0.0
opel.CURVED = {}


def tube(o):
    """A layout for what is turned about the boat's axis: unrolled, the cut below; flat ends as they are."""
    me = o.data
    uv = me.uv_layers.active.data
    cy = shape.CY / 1e3
    for p in me.polygons:
        c, n = p.center, p.normal
        mid = math.atan2(c.y, c.z - cy)
        out = n.y * c.y + n.z * (c.z - cy) > 0
        for l in p.loop_indices:
            v = me.vertices[me.loops[l].vertex_index].co
            if abs(n.x) > 0.80:
                uv[l].uv = (v.y + (3 if n.x > 0 else 5), v.z)
            else:
                t = math.atan2(v.y, v.z - cy)
                t = mid + (t - mid + math.pi) % (2 * math.pi) - math.pi if math.hypot(v.y, v.z - cy) > 1e-4 else mid
                uv[l].uv = (t * 0.338, v.x - (0.12 if n.x < 0 else -0.12) * abs(n.x) + (0 if out else 12))


def boxed(o):
    """A layout from six sides: each face on the side it looks to."""
    me = o.data
    uv = me.uv_layers.active.data
    for p in me.polygons:
        n = [abs(v) for v in p.normal]
        k = 1 if n[1] > 0.55 else 0 if n[0] > n[2] else 2       # (the round corners on top go with the lid)
        e, f = [i for i in range(3) if i != k]
        shift = 4 * k + (2 if p.normal[k] > 0 else 0)
        for l in p.loop_indices:
            v = me.vertices[me.loops[l].vertex_index].co
            uv[l].uv = (v[e] + 3 * shift, v[f])


def halves(axis):
    """opel.pressed, with the back beside the front: the shade below a wheel's rim does not come out on top."""
    flat = opel.pressed(axis)

    def go(o):
        flat(o)
        me = o.data
        uv = me.uv_layers.active.data
        e, f = [i for i in range(3) if i != axis]
        for p in me.polygons:                           # (a little askew: a face that stands on edge would have no area, and is then blown up over the whole sheet)
            back = 40 if p.normal[axis] < 0.31 * p.normal[e] + 0.23 * p.normal[f] else 0        # what looks away in the askew view, so that nothing lies double
            for l in p.loop_indices:
                deep = me.vertices[me.loops[l].vertex_index].co[axis]
                uv[l].uv = (uv[l].uv.x + back + 0.31 * deep, uv[l].uv.y + 0.23 * deep)
    return go


# Thin rods and small things, by Blender's axis that they are flattened along
PRESSED = {2: 'telo__rail telo__pipe telo__lidstraps telo__levers telo__pipes telo__ventcock telo__grab ventil__wheel ventil01__wheel ventil02__wheel ventil03__wheel ventil04__wheel '
              'ventil05__wheel ventil__spindle ventil01__spindle ventil02__spindle ventil03__spindle ventil04__spindle ventil05__spindle telo__drains telo__studs telo__cleats telo__hinges telo__handles sop__horns Line30__wires Line30__tubes Line30__screws sop__hinges vop__hinges',
           1: 'telo__railposts telo__hooks telo__hoodbolts telo__hoodwashers telo__rings telo__ribs telo__doorframes telo__stays telo__fusebolts vop__horns telo__clamps telo__lever telo__stick',
           0: 'telo__hoodrim telo__flangebolts telo__gimbal telo__grabfeet telo__padfeet telo__flood'}
j.LAYOUTS = {**{'telo__' + p: tube for p in 'hull tail warhead straps flange collar'.split()}, 'Tube01__guard': tube,
             'telo__tank': boxed, 'telo__seat': boxed, 'telo__deck': boxed, **{p: (opel.pressed if 'bolts' in p else halves)(k) for k, q in PRESSED.items() for p in q.split()}}
j.ROUND = tuple(p for q in PRESSED.values() for p in q.split() if p not in ('telo__clamps', 'telo__cleats', 'telo__stays', 'telo__doorframes', 'telo__ribs')) + ('Line01__bolts',)
j.TEXELS = {'telo__seat': 0.8, 'telo__deck': 0.8, 'telo__hoodrim': 0.8, 'telo__panel': 1.4, 'telo__depth': 3.0, 'telo__pressure': 3.0, 'telo__clock': 3.0, 'telo__card': 3.0, 'telo__compass': 1.5,
            'telo__skids': 0.6, 'telo__stays': 0.4, 'telo__switches': 0.7, 'Line30__tubes': 0.6, 'Line30__wires': 0.4, 'sroub__blades': 1.3, 'sroub__hub': 1.2, 'telo__slots': 0.6, 'telo__flangebolts': 0.8,
            'Line01__bolts': 0.8, 'telo__hoodbolts': 1.2, 'telo__hoodwashers': 1.2, 'telo__panellegs': 0.4}


def parts_of(a, lv, folder, tag=''):
    """The parts of one level as Blender objects, x ahead, y left, z up, in metres; the levels side by side."""
    glb = os.path.join(folder, '%s_%d.glb' % (tag or 'chariot', lv))
    if os.path.exists(glb):
        os.remove(glb)
    code, said = sculta.run(shape.text(lv), glb)
    if code or not os.path.exists(glb):
        raise SystemExit(said)
    bpy.ops.import_scene.gltf(filepath=glb)
    out = []
    bpy.context.view_layer.update()
    for o in [o for o in bpy.data.objects if o.type == 'MESH' and 'part' not in o]:
        place = o.matrix_world.copy()
        o.data = o.data.copy()
        o.data.transform(place)
        o.matrix_world = Matrix()
        o.parent = None
        o['part'], o['paint'], o['level'] = o.name.split('.')[0], o.data.materials[0].name.split('.')[0], lv
        o.data.transform(Matrix.Translation((0, j.AWAY * lv, 0)))
        out.append(o)
    return out


def laid_out(a, o, names, which):
    """Kept for the stage "model" and for --repaint."""
    work = os.path.join(os.path.abspath(a.out), 'work')
    np.save(os.path.join(work, which + '.npy'), [j.arrays(o, names)], allow_pickle=True)
    o['names'] = json.dumps(names)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(work, which + '.blend'))


def textures(o, names, which, a):
    """The picture, and for the nearest level's three the normal and specular maps."""
    more = 1 if which == 'hull' or which == 'top' else 2  # painted at twice their size: thin lines stay whole
    size = SIZES[which] // (2 if a.draft else 1) * more
    pos, nrm, ids = j.maps(o, size)
    used = ids >= 0
    ao = j.shade_map(o, size)[used].astype(float)
    p = pos[used].astype(float)
    lv = np.array([x[2] for x in names])[ids[used]]
    p[:, 0] += lv * j.AWAY
    A, B = opel.edges_in_the_light(o)
    e_lv = np.round(-A[:, 0] / j.AWAY).astype(int)
    d = np.full(len(p), 0.008, np.float32)
    for v in sorted(set(lv)):
        q, e = lv == v, e_lv == v
        if e.any():
            back = np.array((-v * j.AWAY, 0, 0))
            d[q] = surf.near(p[q], A[e] - back, B[e] - back, 0.008)[0]
    keep = {}
    colour = painted(p, nrm[used].astype(float), ids[used], names, ao, d.astype(float), surf.par(paint.noise), j.letters, keep)
    px = np.zeros((size, size, 3))
    px[used] = np.clip(colour / 255, 0, 1)
    have, kept = used, np.zeros((size, size, 5), 'f4')
    kept[used] = np.concatenate((keep['relief'][:, None], keep['light'], keep['gloss'][:, None]), 1)
    if more > 1:
        k = size // more
        weight = used.reshape(k, more, k, more).sum((1, 3))
        small = lambda x: x.reshape(k, more, k, more, -1).sum((1, 3)) / np.maximum(weight, 1)[..., None]      # noqa: E731
        px, kept, have = small(px), small(kept).astype('f4'), weight > 0
    name = 'la_chariot' + SETS[which]
    px = j.finish(px, have, have, name, BRIGHT[which])
    b.save_bmp(px, os.path.join(a.out, 'Maps', name + '.bmp'))
    if a.maps and which != 'far':
        surface(o, have, kept, os.path.join(a.out, 'Maps', name))


def surface(o, used, q, path):
    """PATH_normal.dds and PATH_specular.dds from what `painted` kept: relief in metres, the highlight's colour and its gloss (0 to 1)."""
    size = used.shape[0]
    q = b.bled(q, used, 4)                              # (a step at a piece's end would be a slope)
    own, _ = surface_maps.frames(o, size)
    bent = surface_maps.bend(o, own[..., :3], q[..., 0]) * used[..., None]
    every = b.bled(np.concatenate((bent, q[..., 1:]), 2), used, 12)
    surface_maps.save(path, every[..., :2], np.clip(every[..., 2:5], 0, 1), np.clip(every[..., 5], 0, 1))
    print('%s: highlight %.2f, gloss %.2f, bent %.0f%% of the texels by more than 5 degrees' % (
        os.path.basename(path), q[used][:, 1:4].mean(), q[used][:, 4].mean(), 100 * (np.hypot(*bent[used].T) > 0.087).mean()))


def donor_of(a):
    """The game's model with the propeller on the new axis and the balls for the longer warhead."""
    m = h.load(os.path.join(a.game, MODEL + '.4ds'))
    world = vehicle_check.VehicleChecker.matrices(m['frames'])
    at = {f['name']: i for i, f in enumerate(m['frames'])}
    f = m['frames'][at['sroub']]
    up = world[f['parent'] - 1]
    f['pos'] = tuple(float(v) for v in (np.array((SHIFT, shape.PROP[0] / 1e3, shape.PROP[1] / 1e3)) - up[1]) @ np.linalg.inv(np.array(up[0])))
    first, second = m['frames'][at['Dummy01']], m['frames'][at['Dummy02']]
    step = np.array(first['pos']) - second['pos']
    for i in range(BALLS):
        q = copy.deepcopy(first)
        q['name'], q['pos'] = 'Dummy%d' % (19 + i), tuple(float(v) for v in np.array(first['pos']) + step * (i + 1) * 0.91)
        m['frames'].append(q)
    return m


def assembled(a):
    donor = donor_of(a)
    world = vehicle_check.VehicleChecker.matrices(donor['frames'])
    n, plain = len(donor['materials']), opel.solid(donor)
    donor['materials'] += [b.textured(plain, 'la_chariot%s.bmp' % s) for s in SETS.values()]
    sets = []
    for i, s in enumerate(SETS):
        arrays = np.load(os.path.join(a.out, 'work', s + '.npy'), allow_pickle=True)[0]
        for V, _ in arrays.values():
            V[:, 0] += SHIFT
        sets.append((arrays, n + 1 + i))
    m = h.without_unused_materials(j.assembled(donor, sets, world, METRES, (), 1.0))
    print(MODEL)
    j.report(m)
    h.save(m, os.path.join(a.out, 'Models', MODEL + '.4ds'))
    own_shadow.write(m, os.path.join(a.out, 'Models', 's' + MODEL + '.6ds'))


def group_of(o):
    frame, piece = o['part'].split('__')
    if frame in ('Line01', 'Tube01', 'sop', 'vop') and o['paint'] in ('Paint', 'Bolts') or frame == 'telo' and piece in HULL:
        return 'hull'
    return 'top' if o['paint'] in ('Paint', 'Inside') and frame == 'telo' else 'mech'


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--game', required=True)
    p.add_argument('--out', required=True)
    p.add_argument('--stage', default='hull,top,mech,far,model')
    p.add_argument('--draft', action='store_true', help='textures of half the size, less tightly packed')
    p.add_argument('--repaint', action='store_true', help='only paint again what an earlier run has laid out')
    p.add_argument('--no-maps', dest='maps', action='store_false', help='without the normal and specular maps')
    a = p.parse_args(sys.argv[sys.argv.index('--') + 1:])
    a.stage = a.stage.split(',')
    work = os.path.join(a.out, 'work')
    for d in (work, os.path.join(a.out, 'Models'), os.path.join(a.out, 'Maps')):
        os.makedirs(d, exist_ok=True)
    if a.draft:
        j.PACK = 'AABB'                                 # (the close packing takes a minute)
    for which in [s for s in a.stage if s in SIZES]:
        if a.repaint:
            bpy.ops.wm.open_mainfile(filepath=os.path.join(os.path.abspath(work), which + '.blend'))
            o = bpy.data.objects[which]
            for x in bpy.context.selected_objects:
                x.select_set(False)
            o.select_set(True)
            bpy.context.view_layer.objects.active = o
            textures(o, json.loads(o['names']), which, a)
            continue
        bpy.ops.wm.read_factory_settings(use_empty=True)
        # the others stay for the shade they throw
        parts = j.seen_only([o for lv in ((1, 2, 3) if which == 'far' else (0,)) for o in parts_of(a, lv, work, which)])
        o, names = j.together([o for o in parts if which == 'far' or group_of(o) == which], which)
        j.layout(o, 0.0016)
        laid_out(a, o, names, which)
        textures(o, names, which, a)
    if 'model' in a.stage:
        assembled(a)


if __name__ == '__main__':
    main()
