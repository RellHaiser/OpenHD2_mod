"""Builds the Moto Guzzi Trialce, the Italian army's motor tricycle, a new vehicle: its model, its wreck, its hit zones, its shadow and its pictures.

    SCULTA_EXE=.../sculta blender -b --factory-startup -P tools/build_trialce.py -- --mods mods --out DIR [--stage body,mech,far,wreck,model] [--draft] [--repaint]

--mods    for the frames of mods/BMW_R75/Models/la_BmwR75.4ds, which are the game's
--out     gets Models/la_Trialce.4ds, cla_Trialce.4ds, DMla_Trialce.4ds, sla_Trialce.6ds and Maps/: la_trialceb.bmp (body, tank, shields, mudguards), la_trialcem.bmp (engine, frame, fork, wheels, seats),
          la_trialcel.bmp (levels 1 to 3), cla_trialce.bmp (the wreck); _normal.dds and _specular.dds for b and m

The shape is in trialce_source.py and trialce_parts.py, the paint in trialce_paint.py; the steps are build_bmw.py's. All stages but the last can run at once.

The rig is the motorcycle's, made symmetrical. The game wants an even number of wheels, so the motorcycle has one that is not there (DWHR00) beside its front wheel. Here it stands in the same place as
the front wheel, in the middle: three wheels for the eye, and for the physics a triangle that leans to neither side. The fork's two coil springs are the game's struts, which it stretches between
handlebar and wheel. The box CENTRE is placed so that the motorcycle's own values for the centre of mass (0.35, 0.10, 0.40) put it in the middle, low, and nearer to the rear axle.
"""
import argparse
import json
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Matrix

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_bmw as bb              # noqa: E402    (its settings that differ are replaced below)
import build_sdkfz222 as car        # noqa: E402
import build_jeep as j              # noqa: E402
import build_mg34 as b              # noqa: E402
import build_opel as opel           # noqa: E402
import build_shadows                # noqa: E402
import hd2_4ds as h                 # noqa: E402
import trialce_source as shape      # noqa: E402
import vehicle_check                # noqa: E402
from trialce_paint import LOOKS, burnt, painted      # noqa: E402

MODEL = 'la_Trialce'
WRECK = 'c' + MODEL
M = 1e-3
LOW = shape.DROP * M
CALLED = {'Spodni Tlumic': 'Tlumic', 'AXISL0a': 'COIL', 'AXISL0b': 'COIL'}
WITH_THE_WHEEL = ('Spodni Tlumic', 'Box04', 'Cylinder07')       # go up and down with the front wheel
METRES = bb.METRES

bb.shape, bb.LOOKS = shape, LOOKS
bb.SETS = {'body': 'la_trialceb.bmp', 'mech': 'la_trialcem.bmp', 'far': 'la_trialcel.bmp'}
bb.MAPS = dict(bb.SETS, wreck='cla_trialce.bmp')
bb.BRIGHT = {'e': {'body': 0.235, 'mech': 0.195, 'far': 0.210, 'wreck': 0.085}}
bb.picture = lambda which, coat: bb.MAPS[which]
bb.FLAT = ('wing', 'board', 'shieldL', 'shieldR', 'wall', 'back', 'boardback')
j.MOVING = ('WHEEL', 'COIL')
j.WHEELS = {'WHL00': 0, 'WHL01': 0, 'WHR01': 180}
PRESSED = {0: 'telo__bolts Loft08__bolts Loft09__bolts Loft01__bolts Loft01__boltsL Box09__bolts Torus01__buttons', 1: 'Box09__fins Mesh01__springs COIL__coil'}
j.ROUND = ('WHEEL__blocks', 'WHEEL__spokes', *[p for q in PRESSED.values() for p in q.split()])
j.LAYOUTS = {'Line01__tank': bb.boxed, 'WHEEL__tyre': lambda o: j.round_about(o, 1), 'WHEEL__rim': lambda o: j.round_about(o, 1), **{p: opel.pressed(k) for k, q in PRESSED.items() for p in q.split()}}
j.TEXELS = {'Cylinder07__plate': 2.4, 'telo__plate': 2.2, 'Line01__tank': 1.2, 'WHEEL__tyre': 1.0, 'WHEEL__rim': 1.0, 'WHEEL__blocks': 0.8, 'WHEEL__spokes': 1.0, 'Mesh01__springs': 0.7, 'Mesh01__pan': 0.4,
            'telo__bolts': 0.6, 'Box09__bolts': 0.7, 'Loft08__bolts': 0.6, 'Loft09__bolts': 0.6, 'Loft01__bolts': 0.6, 'Loft01__boltsL': 0.6, 'telo__under': 0.4, 'telo__deck': 0.3, 'telo__floor': 0.6,
            'telo__wallback': 0.6, 'telo__boardback': 0.8, 'Cylinder13__chaincase': 0.3, 'Loft04__girders': 0.5, 'Box06__springs': 0.5, 'Box06__bearers': 0.4, 'Box06__axle': 0.6, 'Loft10__pipe': 0.6}
FINE = ('WHEEL__tyre', 'WHEEL__drum', 'Loft01__shieldL', 'Loft01__shieldR', 'telo__board', 'telo__boardtop', 'Svetlo00__case')        # of the wreck's near level: as good as the vehicle's second one
WRECKED = ('lens', 'saddle', 'cushion', 'arms', 'rivets', 'padL', 'padR', 'gripL', 'gripR', 'cableL', 'cableR', 'taillens', 'slats', 'clipL', 'clipR', 'wingL', 'wingR', 'straps', 'knob', 'lampstays', 'carb', 'bearers', 'dynamocover', 'posts', 'ring', 'cover', 'dynamo', 'bridges', 'cap', 'tail')


def source_of(frame):
    if frame in j.WHEELS:
        return 'WHEEL', j.half_turn(j.WHEELS[frame]), None
    if CALLED.get(frame) == 'COIL':
        return 'COIL', np.eye(3), None
    return CALLED.get(frame, frame), np.eye(3), 'vehicle'


j.source_of = source_of


def rot_of(W):
    """The file's quaternion for the axes W (rows), the opposite of h5.quat_matrix."""
    W = np.array(W, float)
    (a, b_, c), (d, e, f), (g, i, k) = W                    # the eigenvector of the largest eigenvalue, which is safe for half turns too
    K = np.array(((a - e - k, b_ + d, c + g, f - i), (b_ + d, e - a - k, f + i, g - c), (c + g, f + i, k - a - e, b_ - d), (f - i, g - c, b_ - d, a + e + k)))
    q = np.linalg.eigh(K)[1][:, -1]
    for s in (1, -1):
        out = (*(float(s * v) for v in q[:3]), float(q[3]))
        if np.abs(np.array(vehicle_check.h5.quat_matrix(out)) - W).max() < 1e-5:
            return out
    raise SystemExit('no quaternion for %s' % W)


def at_rest(P):
    """A place of trialce_source.py in the model's metres."""
    return np.array(P, float) * M - (0, LOW, 0)


def donor_of(a):
    """The motorcycle's frames in this vehicle's places; and where each is for its mesh (those on the front wheel as if it were at rest)."""
    donor = h.load(os.path.join(a.mods, 'BMW_R75', 'Models', 'la_BmwR75.4ds'))
    F = donor['frames']
    out = [i for i, f in enumerate(F) if f['name'] == 'Rectangle29']            # the sidecar's spare wheel
    keep = [i for i in range(len(F)) if i not in out]
    new = {i + 1: k + 1 for k, i in enumerate(keep)}
    for i in keep:
        F[i]['parent'] = new[F[i]['parent']] if F[i]['parent'] else 0
    donor['frames'] = F = [F[i] for i in keep]
    index = {f['name']: i for i, f in enumerate(F)}
    find = vehicle_check.VehicleChecker.matrices
    before = {f['name']: (np.array(w[0]), np.array(w[1])) for f, w in zip(F, find(F))}
    I = np.eye(3)

    def put(name, place, axes=None, scale=None, params=None):
        """Parents first: the frame's place in the model and its axes, which stay level if none are given."""
        f = F[index[name]]
        above, base = find(F)[f['parent'] - 1] if f['parent'] else (I, np.zeros(3))
        inv = np.linalg.inv(np.array(above))
        W = (I if axes is None else np.array(axes)) @ inv
        size = np.linalg.norm(W, axis=1)
        f['rot'], f['scale'] = rot_of(W / size[:, None]), tuple(float(q) for q in (size if scale is None else scale))
        f['pos'] = tuple(float(q) for q in (np.array(place, float) - np.array(base)) @ inv)
        if params is not None:
            f['params'] = params

    def after(name, like, more):
        """A copy of the frame `like`, last in the file."""
        F.append(dict(F[index[like]], name=name, **more))
        index[name] = len(F) - 1
    turned = before                                         # (only for axes)
    S, B = at_rest(shape.SEAT), at_rest(shape.BENCH)
    front, rear = at_rest(shape.FRONT + shape.UP * shape.REST['front']), at_rest(shape.REAR) + (0, LOW, 0)
    fork = np.array(((1.0, 0, 0), shape.AHEAD, -shape.UP))
    zero = (0.0, 0.0, 0.0)
    put('BODY', (0, 0.28, 0))
    for name in [f['name'] for f in F if f.get('lods') and F[f['parent'] - 1]['name'] == 'BODY' and f['name'] != 'SWHEEL']:
        put(name, {'telo': (0, 0.55, -0.85), 'Line01': (0, 0.72, 0.42), 'Rectangle15': (0, 0.82, 0.56), 'Loft04': (0, 0.35, 0.2), 'Loft01': (0, 0.5, 0.62), 'Loft08': (-0.6, 0.55, -0.95), 'Loft09': (0.6, 0.55, -0.95),
                   'Loft10': (-0.15, 0.15, -0.2), 'Box06': (0, 0.28, -0.95), 'Box09': (0, 0.37, 0.25), 'Mesh02': (0, 0.35, -0.12), 'Cylinder13': (0, 0.22, -0.5), 'Mesh01': (0, 0.64, -0.04),
                   'Torus01': (0, 0.7, -0.85)}[name])
    put('AI00', (0, 0.349, 1.36))
    put('AI01', (0, 0.283, -1.42))
    put('CENTRE', (0.200, 0.814, -0.138), turned['CENTRE'][0])
    put('SEAT00', S)
    put('cameraFPV', S + (0, 0.573, -0.039))
    put('camera3RD', S + (0, 1.30, -3.05))
    for name, s in (('SEAT01', -1), ('SEAT02', 1)):
        put(name, B * (s, 1, 1), params='SEAT157,name710%d' % (5 if s < 0 else 6))
    for name, x in (('EXHAUST00', 0.0), ('EXHAUST01', 0.004)):
        put(name, at_rest((-300 + x * 1e3, 280, -1470)), turned[name][0])
    put('SMOKE_MOTOR', (0, 0.48, 0.38))
    put('SWHEEL', at_rest(shape.fork(700, 0, shape.AXIS)), fork)
    put('LWC', S + (-0.370, 0.383, 0.543), turned['LWC'][0])
    put('RWC', S + (0.370, 0.383, 0.543), turned['RWC'][0])
    lens = at_rest((0, 950, 992))
    put('Svetlo00', lens - (0, 0, 0.08))
    put('PROJECTOR00', lens + (0, 0.044, -0.304), turned['PROJECTOR00'][0])
    after('LIGHTRE01', 'LIGHTRE00', {})                     # two lamps in one glass: with one alone the game shows no beam
    after('BILLBOARD01', 'BILLBOARD00', {'parent': index['LIGHTRE01'] + 1})
    for i, x in enumerate((-0.030, 0.030)):
        put('LIGHTRE0%d' % i, lens + (x, 0, 0.016))
        put('BILLBOARD0%d' % i, lens + (x, 0, 0.060), turned['BILLBOARD00'][0])
    put('DWHL00', front, ((1, 0, 0), shape.UP, shape.AHEAD))
    put('WHL00', front)
    for name in WITH_THE_WHEEL:
        put(name, front + {'Spodni Tlumic': np.zeros(3), 'Box04': np.zeros(3), 'Cylinder07': np.array((0, 0.3, 0))}[name])
    t0, t1, aside, ahead = shape.SPRING
    squeezed = (t1 - t0 - shape.REST['front']) * M          # with the wheel pushed up, as the file has it
    for name, s in (('AXISL0b', -1), ('AXISL0a', 1)):
        put(name, at_rest(shape.fork(t1, s * aside, ahead)), fork, (1.0, 1.0, squeezed), '[%.2f %.2f %.2f]' % (s * aside / 10, ahead / 10, -t0 / 10))
    put('DWHR00', front)
    put('WHR00', front)
    for name, s in (('L01', -1), ('R01', 1)):
        put('DWH' + name, rear * (s, 1, 1), turned['DWH' + name][0])
        put('WH' + name, rear * (s, 1, 1), turned['WH' + name][0])
    # what it bumps into things with: nine balls along it; and the two boxes for what flies or walks against it
    put('BODYCOLB00', (0, 0.62, -0.05), np.diag((0.62, 0.52, 1.30)))
    balls = [(0, 0.50, 1.08), (0, 0.50, 0.56), (0, 0.50, 0.05)] + [(s * 0.34, 0.50, z) for z in (-0.47, -0.86, -1.19) for s in (-1, 1)]
    for i, q in enumerate(balls):
        put('Dummy0%d' % (i + 1), q, np.eye(3))
    half = 1.133
    put('SPECCOLL00', (0, 0.60, -0.86), np.diag((0.545, 0.455, 0.605)) / half)
    put('SPECCOLL01', (0, 0.55, 0.56), np.diag((0.20, 0.42, 0.80)) / half)
    world = find(F)
    for name in WITH_THE_WHEEL:                             # the source has them where the wheel is at rest
        axes, at = world[index[name]]
        world[index[name]] = (axes, tuple(np.array(at) - shape.UP * shape.REST['front'] * M))
    return donor, world


def for_frames(arrays):
    """The tyre's gaps closed; the spring as long as the game wants its struts (1 m), its foot at the far end."""
    out = {}
    for (frame, lv), (V, F) in arrays.items():
        V, F = np.array(V), np.array(F)
        if frame == 'WHEEL' and lv == 0:
            V, F = bb.whole_tyre(V, F)
        if frame == 'COIL':
            V[:, 2] *= 1000 / (shape.SPRING[1] - shape.SPRING[0])
        out[(frame, lv)] = (V, F)
    return out


def assembled(a):
    donor, world = donor_of(a)
    n, plain = len(donor['materials']), opel.solid(donor)
    donor['materials'] += [b.textured(plain, m) for m in bb.SETS.values()]
    work = os.path.join(a.out, 'work')
    sets = [(for_frames(np.load(os.path.join(work, s + '.npy'), allow_pickle=True)[0]), n + 1 + i) for i, s in enumerate(bb.SETS)]
    m = h.without_unused_materials(j.assembled(donor, sets, world, METRES, (), 1.0))
    print(MODEL)
    j.report(m)
    h.save(m, os.path.join(a.out, 'Models', MODEL + '.4ds'))
    parts = [dict(f, lods=[[l for l in f['lods'] if len(l['vertices']) > 32 * 4][-1]]) for f in m['frames']
             if f.get('lods') and not f['name'].startswith('BILLBOARD') and any(len(l['vertices']) > 32 * 4 for l in f['lods'])]
    data = build_shadows.convert(dict(m, frames=parts))
    with open(os.path.join(a.out, 'Models', 's' + MODEL + '.6ds'), 'wb') as f:
        f.write(data)
    print('  shadow: %d parts, %d vertices, %d bytes' % (len(parts), sum(len(f['lods'][0]['vertices']) // 32 for f in parts), len(data)))
    damage(a, m)


def damage(a, vehicle):
    """The hit zones: our own boxes about the parts. The tank has the health of the motorcycle's; the body has two to three times the sidecar's, as it is much easier to hit."""
    F, index, frames = [], {}, vehicle['frames']
    like = next(f for f in frames if f['name'] == 'telo')
    dummy = next(f for f in frames if f['name'] == 'SMOKE_MOTOR')
    zone, people = 1, 2

    def add(name, params, mesh=None, at=(0.0, 0.0, 0.0)):
        f = {k: v for k, v in (like if mesh else dummy).items() if k != 'lods'}
        if mesh:
            at = np.mean([v[:3] for v in mesh[0]], 0)
            f['lods'] = [car.as_lod(mesh, (np.eye(3), at))]
        base = np.array(F[0]['pos']) if F else np.zeros(3)
        f.update(name=name, params=params, parent=index.get('D_ZONE00', 0), pos=tuple(float(q) for q in np.array(at) - base), rot=(0.0, 0.0, 0.0, 1.0), scale=(1.0, 1.0, 1.0))
        F.append(f)
        index[name] = len(F)
    add('D_ZONE00', '', at=(0.0, 0.34, 0.0))
    W, D = shape.SIDE * M, LOW
    y = lambda q: q * M - D                                 # noqa: E731
    Z0, Z1, Z2 = shape.STERN * M, shape.CHEEK * M, shape.PANEL * M
    mid = (0, 0.5, -0.85)
    side = lambda x: car.polygons([[(x, y(226), Z2), (x, y(540), Z2), (x, y(540), Z1), (x, y(884), Z1), (x, y(900), -1.03), (x, y(1128), -1.09), (x, y(1128), Z0), (x, y(470), Z0), (x, y(420), -0.64), (x, y(226), -0.64)]], zone, mid)      # noqa: E731
    flat = lambda P, x=W: car.polygons([[(-x, p, z) for z, p in P][:1] + [(x, P[0][1], P[0][0])] + [(x, P[1][1], P[1][0]), (-x, P[1][1], P[1][0])]], zone, mid)      # noqa: E731
    boxes = {1: ('HP1800', flat([(-0.64, y(290)), (Z2, y(290))])), 7: ('HP1200', side(-W)), 8: ('HP1200', side(W)), 9: ('HP1200', flat([(-1.10, y(1128)), (Z0, y(1128))])),
             10: ('HP1800', flat([(Z0, y(470)), (Z0 - 0.002, y(1126))])), 11: ('HP1800', flat([(Z2, y(250)), (Z2 + 0.002, y(900))]))}
    x0, x1, y0, y1, z0, z1 = -0.148, 0.148, y(650), y(905), 0.19, 0.695       # the tank
    q = [(u, v, w) for w in (z0, z1) for v in (y0, y1) for u in (x0, x1)]
    for i, k in {2: (0, 1, 5, 4), 3: (0, 4, 6, 2), 4: (1, 3, 7, 5), 5: (4, 5, 7, 6), 6: (2, 6, 7, 3)}.items():
        boxes[i] = ('HP800', car.polygons([[q[n] for n in k]], zone, (0, (y0 + y1) / 2, 0.44)))
    add('EXPL_D00', 'EXPL0,PARTID75', car.polygons(car.boxed((-0.125, y0 + 0.025, 0.22), (0.125, y1 - 0.025, 0.66)), zone))
    for i in range(1, 12):
        add('D_ZONE%02d' % i, boxes[i][0] + ',matid12', boxes[i][1])
    add('PARTICLE', 'SID20,PFIRE93,PSMOKE78', at=(0.0, y(760), 0.40))
    man = lambda s, low, high: car.polygons(car.boxed((s[0] - 0.27, s[1] + low, s[2] - 0.29), (s[0] + 0.27, s[1] + high, s[2] + 0.33)), people)      # noqa: E731
    S, B = at_rest(shape.SEAT), at_rest(shape.BENCH)
    add('SEAT00', '', man(S, -0.19, 0.98))
    add('SEAT01', '', man(B * (-0.99, 1, 1), -0.19, 0.98))
    add('SEAT02', '', man(B * (0.99, 1, 1), -0.19, 0.98))
    plain = dict(h.load(os.path.join(a.mods, 'BMW_R75', 'Models', 'DMla_BmwR75M.4ds'))['materials'][0], flags=134250497)
    h.save({'magic': b'4DS\0', 'version': 41, 'stamp': bytes(8), 'materials': [dict(plain), dict(plain)], 'frames': F, 'tail': b'\0'}, os.path.join(a.out, 'Models', 'DM' + MODEL + '.4ds'))


def wreck(a):
    donor, world = donor_of(a)
    donor['materials'].append(b.textured(opel.solid(donor), bb.MAPS['wreck']))
    material = len(donor['materials'])
    mine = for_frames(np.load(os.path.join(a.out, 'work', 'wreck.npy'), allow_pickle=True)[0])
    have = {k[0] for k in mine}
    gone = [f['name'] for f in donor['frames'] if f.get('lods') and source_of(f['name'])[0] not in have]
    m = j.assembled(donor, [(mine, material)], world, (0, 24.0, 0.0, 0.0), tuple(gone), 1.0)
    for f in m['frames']:
        if f['name'] in gone:
            f['lods'] = [j.tiny(material)]
    m = h.without_unused_materials(j.meshes_only(m))
    print(WRECK, 'gone:', gone)
    j.report(m)
    h.save(m, os.path.join(a.out, 'Models', WRECK + '.4ds'))


def group_of(o):
    return 'body' if o['part'].split('__')[0] in ('telo', 'Line01', 'Loft01', 'Loft08', 'Loft09', 'Cylinder07') else 'mech'


def wreck_parts(a, work):
    """The wreck's: near, what is seen first from the second level and the rest from the third one, which stays within the 8,000 vertices that the guide allows; far, the fourth."""
    near, mid = (bb.parts_of(a, lv, work, 'w') for lv in (1, 2))
    fine = [o for o in near if o['part'] in FINE]
    have = {o['part'] for o in fine}
    for o in mid:
        if o['part'] not in have:                           # moved up a level: that is a place as well as a number (build_bmw.parts_of)
            o.data.transform(Matrix.Translation((0, -j.AWAY, 0)))
            o['level'] = 1
            fine.append(o)
    for o in near:
        if o['part'] not in have:
            bpy.data.objects.remove(o)
    return fine + bb.parts_of(a, 3, work, 'w')


def lost(part):
    """Whether the fire took it."""
    piece = part.split('__')[1]
    return piece in WRECKED or part in ('Torus01__back', 'telo__plate', 'Cylinder07__plate', 'Cylinder07__stays', 'Box06__plates')


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--mods', required=True)
    p.add_argument('--out', required=True)
    p.add_argument('--stage', default='body,mech,far,wreck,model')
    p.add_argument('--draft', action='store_true', help='textures of half the size, less tightly packed')
    p.add_argument('--repaint', action='store_true', help='only paint again what an earlier run has laid out')
    a = p.parse_args(sys.argv[sys.argv.index('--') + 1:])
    a.stage, a.paints, j.SMALLER = a.stage.split(','), 'e', 1
    work = os.path.join(a.out, 'work')
    for d in (work, os.path.join(a.out, 'Models'), os.path.join(a.out, 'Maps')):
        os.makedirs(d, exist_ok=True)
    if a.draft:
        j.PACK = 'AABB'
    for which in [s for s in a.stage if s in bb.SIZES]:
        how = burnt if which == 'wreck' else painted
        if a.repaint:
            bpy.ops.wm.open_mainfile(filepath=os.path.join(os.path.abspath(work), which + '.blend'))
            o = bpy.data.objects[which]
            for x in bpy.context.selected_objects:
                x.select_set(False)
            o.select_set(True)
            bpy.context.view_layer.objects.active = o
            bb.textures(o, json.loads(o['names']), which, a, how)
            continue
        bpy.ops.wm.read_factory_settings(use_empty=True)
        if which in ('body', 'mech'):                       # the other's parts stay for the shade they throw
            parts = [o for o in j.seen_only(bb.parts_of(a, 0, work, 'n' + which)) if group_of(o) == which]
        else:
            parts = wreck_parts(a, work) if which == 'wreck' else [o for lv in (1, 2, 3) for o in bb.parts_of(a, lv, work, which[0])]
            if which == 'wreck':
                parts = [o for o in parts if not lost(o['part'])]
                for o in parts:
                    bb.buckled(o)
            parts = j.seen_only(parts)
        o, names = j.together(parts, which)
        for _ in range(2):                                  # the first packing leaves thousands of small pieces far apart, the second one closes the gaps
            j.layout(o, 0.0022 if which == 'wreck' else 0.0016)
        bb.laid_out(a, o, names, which)
        bb.textures(o, names, which, a, how)
    if 'model' in a.stage:
        assembled(a)
        wreck(a)


if __name__ == '__main__':
    main()
