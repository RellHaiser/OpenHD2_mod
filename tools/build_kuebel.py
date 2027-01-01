"""Builds the game's six Kuebelwagen: one new car on the frames of la_kubelEv, la_kubelAf, la_kubelW (top up), la_kubelEvbez, la_kubelAfbez and la_Kubel_rus (top folded
down), and their wrecks.

    SCULTA_EXE=.../sculta blender -b --factory-startup -P tools/build_kuebel.py -- --game MODELS --out DIR [--stage body,top,mech,far,wreck,model] [--draft]

--game    the game's la_kubel*.4ds, the newest of each (they are in Patch.dta)
--out     gets Models/la_kubel*.4ds, cla_kubel*.4ds, sla_kubel*.6ds and Maps/: la_kb82?b.bmp (body), ?c (canvas top), ?m (inside, wheels, mechanics),
          ?l (levels 1 to 3), cla_kb82?.bmp (the wreck), _normal.dds and _specular.dds for ?b, ?c and ?m; ? is e (grey), d (sand with patches), w (whitewashed) or r (captured, with red stars; it has e's c and m)

The shape is in kuebel_source.py and kuebel_parts.py, the paint in kuebel_paint.py; the steps are those of build_jeep.py. All stages but the last can run at once.
Everything that any of the six has is modelled and laid out once; CARS says who has what. The frames stay the game's but for the headlamps' light, the exhaust's smoke
and the hinges of the open cars' doors. The hit zones stay the game's own; the shadows are new (sla_kubel*.6ds).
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
import build_opel as opel           # noqa: E402    (its settings of build_jeep are all replaced below)
import build_jeep as j              # noqa: E402
import build_mg34 as b              # noqa: E402
import build_shadows                # noqa: E402
import hd2_4ds as h                 # noqa: E402
import kuebel_source as shape       # noqa: E402
import paint                        # noqa: E402
import sculta                       # noqa: E402
import surf                         # noqa: E402
import surface_maps                 # noqa: E402
import vehicle_check                # noqa: E402
from kuebel_paint import LOOKS, burnt, painted      # noqa: E402

UP, DOWN = True, False
# model: paint, top
CARS = {'la_kubelEv': ('e', UP), 'la_kubelAf': ('d', UP), 'la_kubelW': ('w', UP), 'la_kubelEvbez': ('e', DOWN), 'la_kubelAfbez': ('d', DOWN), 'la_Kubel_rus': ('r', DOWN)}
# What the open cars call the frames
CALLED = {'Cylinder59': 'Mesh02', 'Nadrz01': 'nadrz01', 'des0': 'vec252', 'des1': 'vec04', 'des2': 'vec325', 'DOOR0': 'DOOR00', 'DOOR1': 'DOOR01', 'DOOR2': 'DOOR02', 'DOOR3': 'DOOR03'}
DOORS = ('DOOR00', 'DOOR01', 'DOOR02', 'DOOR03')
CURTAINS = tuple(q + 'W' for q in DOORS)
TOP = ('strecha', 'plachetka') + CURTAINS               # only with the top up
FOLDED = ('Box33',)
LAMPS = {'LIGHTRE00': (-0.712, 0.806, 1.594), 'LIGHTRE01': (0.712, 0.806, 1.594), 'EXHAUST00': (-0.505, 0.379, -1.930)}
HINGES = {'DOOR0': (-0.585, 0.022), 'DOOR1': (0.585, 0.022), 'DOOR2': (-0.585, 0.022), 'DOOR3': (0.585, 0.022)}      # x, z; the game's own turn about their middles
METRES = (13.0, 28.0, 55.0, 0.0)                        # up to where each level is drawn
SETS = {'body': 'b', 'top': 'c', 'mech': 'm', 'far': 'l'}
SURFACES = 'body', 'top', 'mech'                        # these get a normal and a specular map, the second of half the size
SHARED = {('r', 'top'): 'e', ('r', 'mech'): 'e'}
SIZES = {'body': 2048, 'top': 2048, 'mech': 2048, 'far': 2048, 'wreck': 1024}
BRIGHT = {'e': (0.185, 0.300, 0.150, 0.200, 0.085), 'd': (0.255, 0.320, 0.170, 0.235, 0.090), 'w': (0.300, 0.330, 0.170, 0.270, 0.095)}
BRIGHT['r'] = BRIGHT['e']
IN = 0.060                                              # the game's front wheels stand 6 cm too far out on each side: the mesh is moved in, the frame stays

j.AWAY = 10.0                                           # (so many stand apart that 50 m between them would cost the seams their precision)
j.MOVING = ('WHEEL', 'DRUM', 'SPARE', 'SWHEEL') + TOP + FOLDED      # these stand apart: they throw no shade on the rest
j.WHEELS = {'WHL00': ('FWHEEL', 0), 'WHR00': ('FWHEEL', 180), 'WHL01': ('RWHEEL', 0), 'WHR01': ('RWHEEL', 180)}
SPARE = np.array((0.0, 0.8505, 1.345)) + shape.UP * 0.088


def fronts(axis):
    """A layout for the pressed ribs: without their backs, which lie on the sheet."""
    def go(o):
        import bmesh
        bm = bmesh.new()
        bm.from_mesh(o.data)
        way = (lambda f: -f.normal.x) if axis == 0 else (lambda f: f.normal.y * np.sign(f.calc_center_median().y))
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if way(f) < -0.3], context='FACES')
        bm.to_mesh(o.data)
        bm.free()
        opel.pressed(axis)(o)
    return go


def unrolled(o):
    """A layout for the folded top: along its way round the car's rear and about its middle, cut open on the inner side."""
    me = o.data
    uv = me.uv_layers.active.data

    def spot(v):
        x, y, z = abs(v[1]), v[2], v[0]
        a, b_ = max(x - 0.47, 0), max(-(z + 1.42), 0)
        off = x - 0.47 if z > -1.42 else b_ if x < 0.47 else math.hypot(a, b_)
        along = x if x < 0.47 else 0.47 + 0.15 * math.atan2(a, max(b_, 1e-6)) + max(z + 1.42, 0)
        mid = np.interp(-z, (0.80, 1.00, 1.22, 1.39, 1.48, 1.52), (1.055, 1.063, 1.075, 1.090, 1.101, 1.105))
        return along * (-1 if v[1] > 0 else 1), math.atan2(y - mid, off - 0.088)
    for p in me.polygons:
        _, mid = spot(p.center)
        for l in p.loop_indices:
            s, t = spot(me.vertices[me.loops[l].vertex_index].co)
            uv[l].uv = (s, 0.078 * (mid + (t - mid + math.pi) % (2 * math.pi) - math.pi))


# Thin rods and small things, by Blender's axis that they are flattened along
PRESSED = {1: 'WHEEL__nuts telo__ribs DOOR00__ribs DOOR01__ribs DOOR02__ribs DOOR03__ribs',
           0: 'Mesh01__ribs telo__bolts telo__hooks', 2: 'telo__slats'}
j.ROUND = ('Box33__bundle', 'WHEEL__lugs', 'WHEEL__nuts', 'telo__bolts', 'telo__hooks')
j.MIDDLE = 0.0
j.LAYOUTS = {'Box33__bundle': unrolled, 'SWHEEL__rim': lambda o: j.round_about(o, 0, 0.207), 'WHEEL__tire': lambda o: j.round_about(o, 1), 'WHEEL__rim': lambda o: j.round_about(o, 1),
             **{p: opel.pressed(k) for k, q in PRESSED.items() for p in q.split()},
             **{p: fronts(k) for k, q in PRESSED.items() for p in q.split() if p.endswith('__ribs')}}
opel.BACKED = ()
j.TEXELS = {'telo__cluster': 3.2, 'telo__dash': 1.3, 'telo__plate': 1.5, 'telo__rearplate': 1.5, 'telo__tailslots': 1.5, 'WHEEL__tire': 1.2, 'WHEEL__disc': 1.3, 'DRUM__hub': 1.2,
            'WHEEL__nuts': 1.4, 'Mesh01__grip': 1.4, 'telo__hooks': 0.8, 'strecha__bows': 0.6, 'strecha__header': 0.5, 'Box33__bows': 0.8, 'strecha__tabs': 1.3,
            **{'telo__' + q: 0.40 for q in 'underside beams tray engine cylinders heaters bulkhead apronL apronR floor pipes pulley postsL postsR sillinL sillinR'.split()},
            **{'telo__' + q: 0.7 for q in 'liningL liningR silencers pan tunnel battens beam'.split()}, 'telo__floor': 0.6,
            **{q: 0.45 for q in ('AXIS00__beam', 'AXIS00__steering', 'AXIS00__shocks', 'AXIS01__tubes', 'AXIS01__case', 'AXIS01__gears', 'AXIS01__arms', 'DRUM__drum')},
            'vec325__box': 0.5, 'Rectangle04__front': 0.4, 'vec252__springs': 0.8, 'vec04__springs': 0.8}
FLAT = ('wing', 'canvas')
WRECKED = ('lens', 'pane', 'ring', 'glass', 'roll', 'ties', 'canvas', 'back', 'window', 'edging', 'bundle', 'frameW', 'straps', 'canstrap')


def source_of(frame):
    if frame in j.WHEELS:
        return j.WHEELS[frame][0], j.half_turn(j.WHEELS[frame][1]), None
    if frame == 'Rectangle13':                          # lies on the bonnet, its outside up
        out, ahead = shape.UP, np.array((0, -shape.UP[2], shape.UP[1]))
        return 'SPARE', np.array((-out, ahead, np.cross(-out, ahead))), tuple(SPARE)
    return CALLED.get(frame, frame), np.eye(3), None if frame == 'SWHEEL' else 'vehicle'


j.source_of = source_of


def lugs(name):
    """The blocks on the shoulders of the tread, six points each: Sculta makes closed solids only."""
    V, F, UV = [], [], []
    count, half = 38, 0.0155
    for s in (1, -1):
        for i in range(count):
            t = 2 * math.pi * (i + (0.5 if s > 0 else 0)) / count
            u, v = np.array((math.cos(t), math.sin(t))), np.array((-math.sin(t), math.cos(t)))
            k = len(V)
            for q, (r, w) in enumerate(((0.3480, 0.0630), (0.3705, 0.0512), (0.3705, 0.0300))):
                for e in (-1, 1):
                    z, y = u * r + v * e * half * (1.0 if q else 1.15)
                    V.append((z, s * w, y))
                    UV.append((q * 0.024, e * half))
            F += [(k, k + 1, k + 3, k + 2), (k + 2, k + 3, k + 5, k + 4), (k, k + 2, k + 4), (k + 1, k + 5, k + 3)]
    return opel.solid_blocks(name, V, F, UV)


def parts_of(a, lv, folder, tag=''):
    """The parts of one level as Blender objects, x ahead, y left, z up, in metres; the moving ones beside the vehicle, the levels side by side."""
    glb = os.path.join(folder, '%s_%d.glb' % (tag or 'kuebel', lv))
    if os.path.exists(glb):
        os.remove(glb)
    code, said = sculta.run(shape.text(lv), glb)
    if code or not os.path.exists(glb):
        raise SystemExit(said)
    bpy.ops.import_scene.gltf(filepath=glb)
    if lv == 0:
        lugs('WHEEL__lugs')
    out = []
    bpy.context.view_layer.update()
    for o in [o for o in bpy.data.objects if o.type == 'MESH' and 'part' not in o]:
        part = o.name.split('.')[0]
        frame = part.split('__')[0]
        place = o.matrix_world.copy()
        o.data = o.data.copy()
        o.data.transform(place)
        o.matrix_world = Matrix()
        o.parent = None
        o['part'], o['paint'], o['level'] = part, o.data.materials[0].name.split('.')[0], lv
        if part.split('__')[1] in FLAT:
            opel.opened(o)
        if frame in j.MOVING:
            o.data.transform(Matrix.Translation((j.AWAY * (1 + j.MOVING.index(frame)), 0, 0)))
        o.data.transform(Matrix.Translation((0, j.AWAY * lv, 0)))
        out.append(o)
    return out


def laid_out(a, o, names, which):
    """Kept for the stage "model" and for --repaint."""
    work = os.path.join(os.path.abspath(a.out), 'work')
    np.save(os.path.join(work, which + '.npy'), [j.arrays(o, names)], allow_pickle=True)
    o['names'] = json.dumps(names)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(work, which + '.blend'))


def kept(noise):
    """`noise` that remembers what it has worked out: the paints ask for the same."""
    had = {}

    def f(p, s, seed=0):
        p = np.asarray(p)
        key = (len(p), p[::9973].tobytes(), s, seed)
        if key not in had:
            had[key] = noise(p, s, seed).astype(np.float32)
        return had[key].astype(float)
    return f


def textures(o, names, which, a, how):
    """build_jeep's texture(), with the slow part (places, shade, edges) done once for all paints."""
    more = 2 if which in ('far', 'wreck') else 1          # painted at twice their size: thin lines stay whole
    size = SIZES[which] // (2 if a.draft else 1) * more
    pos, nrm, ids = j.maps(o, size)
    used = ids >= 0
    ao = j.shade_map(o, size)[used].astype(float)
    p = pos[used].astype(float)
    away = np.round(p[:, 2] / j.AWAY).astype(int)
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
    noise = kept(surf.par(paint.noise))
    known = surface_maps.frames(o, size) if which in SURFACES else None
    for paint_ in a.paints:
        if (paint_, which) in SHARED:
            continue
        keep = {} if known else None
        colour = how(p, nrm[used].astype(float), ids[used], names, ao, d.astype(float), noise, j.letters, LOOKS[paint_], *(() if keep is None else (keep,)))
        px = np.zeros((size, size, 3))
        px[used] = np.clip(colour / 255, 0, 1)
        have = used
        if more > 1:
            k = size // more
            weight = used.reshape(k, more, k, more).sum((1, 3))
            px, have = px.reshape(k, more, k, more, 3).sum((1, 3)) / np.maximum(weight, 1)[..., None], weight > 0
        name = 'cla_kb82%s.bmp' % paint_ if which == 'wreck' else 'la_kb82%s%s.bmp' % (paint_, SETS[which])
        px = j.finish(px, have, have, name, BRIGHT[paint_][tuple(SIZES).index(which)])
        b.save_bmp(px, os.path.join(a.out, 'Maps', name))
        if keep:
            j.surface(o, used, keep, os.path.join(a.out, 'Maps', name[:-4]), known)


def buckled(o):
    """What the fire leaves: sheets that have warped, the bonnet sprung."""
    frame = o['part'].split('__')[0]
    if frame in ('WHEEL', 'DRUM', 'SPARE', 'SWHEEL'):
        return
    side = j.AWAY * o['level']
    ahead = j.AWAY * (1 + j.MOVING.index(frame)) if frame in j.MOVING else 0
    P = np.array([v.co for v in o.data.vertices])
    P -= (ahead, side, 0)
    up = np.clip((P[:, 2] - 0.42) / 0.3, 0, 1)
    d = np.stack([paint.noise(P, 2.8, 30 + i) - 0.5 for i in range(3)], 1) * 0.10 + np.stack([paint.noise(P, 8, 40 + i) - 0.5 for i in range(3)], 1) * 0.035
    P += d * up[:, None]
    if frame == 'Box02':                                # the windscreen has fallen back a little
        P[:, 0] -= 0.22 * np.clip(P[:, 2] - 0.95, 0, None)
    P += (ahead, side, 0)
    o.data.vertices.foreach_set('co', P.ravel())


def joined(*pieces):
    """Several (points, triangles) as one."""
    V, F, n = [], [], 0
    for v, f in pieces:
        V.append(v)
        F.append(f + n)
        n += len(v)
    return np.concatenate(V), np.concatenate(F)


def for_car(arrays, donor, up):
    """The arrays of what this car has, under the names of the frames in the source."""
    have = {source_of(f['name'])[0] for f in donor['frames'] if f.get('lods')}
    out = {}

    def add(key, v, f):
        out[key] = joined(out[key], (v, f)) if key in out else (v, f)
    for (frame, lv), (V, F) in arrays.items():
        if frame in (FOLDED if up else TOP):
            continue
        if frame in ('WHEEL', 'DRUM'):
            add(('RWHEEL', lv), V, F)
            add(('FWHEEL', lv), V + np.array((IN, 0, 0, 0, 0, 0, 0, 0)), F)      # (its outside is at -x)
        if frame in ('WHEEL', 'SPARE'):
            add(('SPARE', lv), V, F)
        if frame in ('WHEEL', 'DRUM', 'SPARE'):
            continue
        if frame in CURTAINS:
            frame = frame[:-1]
        if frame == 'plachetka' and frame not in have:
            frame = 'strecha'
        assert frame in have, frame
        add((frame, lv), V, F)
    return out


def donor_of(a, model):
    donor = h.load(os.path.join(a.game, model + '.4ds'))
    world = vehicle_check.VehicleChecker.matrices(donor['frames'])
    for i, f in enumerate(donor['frames']):
        if f['name'] in LAMPS:                          # (what they hang on is not turned)
            f['pos'] = tuple(float(q + new - old) for q, new, old in zip(f['pos'], LAMPS[f['name']], world[i][1]))
        if f['name'] in HINGES:
            new = HINGES[f['name']]
            f['pos'] = (float(f['pos'][0] + new[0] - world[i][1][0]), f['pos'][1], float(f['pos'][2] + new[1] - world[i][1][2]))
    # A whole axle is put at the right wheel and stretched to the left one as soon as the game runs (C_Vehicle::UpdateStruts). Placed so here, the mesh, which is made
    # for its place, fits then too.
    at = {f['name']: donor['frames'][f['parent'] - 1]['pos'] for f in donor['frames'] if f['name'] in j.WHEELS}
    for f in donor['frames']:
        if f['name'] in ('AXIS00', 'AXIS01'):
            assert '[' not in f['params']                # (an offset would count too)
            left, right = at['WHL' + f['name'][4:]], at['WHR' + f['name'][4:]]
            f['pos'], f['scale'] = tuple(right), (1.0, 1.0, math.dist(left, right))
    return donor, vehicle_check.VehicleChecker.matrices(donor['frames'])


def panes_of(donor):
    """{frame of a pane: the source's pane}"""
    name = {i: f['name'] for i, f in enumerate(donor['frames'], 1)}
    return {f['name']: 'SCREEN' if name[f['parent']] == 'Box02' else 'PANE' + name[f['parent']][-2:] for f in donor['frames'] if f['name'].startswith('Glass')}


def assembled(a, model):
    paint_, up = CARS[model]
    donor, world = donor_of(a, model)
    n, plain, panes = len(donor['materials']), opel.solid(donor), panes_of(donor)
    donor['materials'] += [b.textured(plain, 'la_kb82%s%s.bmp' % (SHARED.get((paint_, k), paint_), s)) for k, s in SETS.items()]
    work = os.path.join(a.out, 'work')
    sets = []
    for i, s in enumerate(SETS):
        arr = np.load(os.path.join(work, s + '.npy'), allow_pickle=True)[0]
        sets.append((for_car(arr, donor, up), n + 1 + i))
    m = j.assembled(donor, sets, world, METRES, tuple(panes), 1.0)
    mine = np.load(os.path.join(work, 'panes.npy'), allow_pickle=True)[0]
    # The game's picture for the doors' panes has a frame painted round it; ours are modelled, so they get the windscreen's plain glass (as on the game's winter car).
    glass = next(f['lods'][0]['groups'][0]['material'] for f in donor['frames'] if panes.get(f['name']) == 'SCREEN')
    for i, f in enumerate(m['frames']):
        if f['name'] in panes:
            V, F = mine[panes[f['name']]]
            v, q = j.packed(V, F, place=world[i])
            f['lods'] = [{'distance': 0.0, 'unk': 0, 'vertices': v, 'groups': [{'faces': q, 'material': glass}]}]
    m = h.without_unused_materials(m)
    print(model)
    j.report(m)
    h.save(m, os.path.join(a.out, 'Models', model + '.4ds'))
    shadow(a, model, m, panes)


def shadow(a, model, m, panes):
    """What throws the shadow: the farthest level, each mesh under the name of the frame it follows. (The game draws the shadow from its outline.)"""
    parts = []
    for f in m['frames']:
        if f.get('lods') and f['name'] not in panes and not f['name'].startswith('BILLBOARD'):
            full = [l for l in f['lods'] if len(l['vertices']) > 32 * 4]
            if full:
                parts.append(dict(f, lods=[full[-1]]))
    data = build_shadows.convert(dict(m, frames=parts))
    with open(os.path.join(a.out, 'Models', 's' + model + '.6ds'), 'wb') as f:
        f.write(data)
    print('  shadow: %d parts, %d vertices, %d bytes' % (len(parts), sum(len(f['lods'][0]['vertices']) // 32 for f in parts), len(data)))


def wreck(a, model):
    paint_, up = CARS[model]
    donor, world = donor_of(a, model)
    donor['materials'].append(b.textured(opel.solid(donor), 'cla_kb82%s.bmp' % paint_))
    material = len(donor['materials'])
    arr = np.load(os.path.join(a.out, 'work', 'wreck.npy'), allow_pickle=True)[0]
    mine = for_car(arr, donor, up)
    have = {k[0] for k in mine}
    gone = [f['name'] for f in donor['frames'] if f.get('lods') and source_of(f['name'])[0] not in have and not f['name'].startswith('BILLBOARD')]
    m = j.assembled(donor, [(mine, material)], world, (0, 24.0, 50.0, 0.0), tuple(gone), 1.0)
    for f in m['frames']:
        if f['name'] in gone:                           # each with a material of its own: a pane that cracks changes its material's texture
            m['materials'].append(dict(m['materials'][material - 1]))
            f['lods'] = [j.tiny(len(m['materials']))]
    m = h.without_unused_materials(j.meshes_only(m))
    print('c' + model, 'gone:', gone)
    j.report(m)
    h.save(m, os.path.join(a.out, 'Models', 'c' + model + '.4ds'))


def group_of(o):
    frame = o['part'].split('__')[0]
    if frame in TOP + FOLDED:
        return 'top'
    return 'body' if o['paint'] in ('Paint', 'Plate') and frame not in ('WHEEL', 'DRUM', 'nadrz01') else 'mech'


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--game', required=True)
    p.add_argument('--out', required=True)
    p.add_argument('--stage', default='body,top,mech,far,wreck,model')
    p.add_argument('--paints', default='e,d,w,r')
    p.add_argument('--cars', default=','.join(CARS))
    p.add_argument('--draft', action='store_true', help='textures of half the size, less tightly packed')
    p.add_argument('--no-wreck', action='store_true')
    p.add_argument('--repaint', action='store_true', help='only paint again what an earlier run has laid out')
    a = p.parse_args(sys.argv[sys.argv.index('--') + 1:])
    a.stage, a.paints = a.stage.split(','), a.paints.split(',')
    j.SMALLER = 1                                       # (here, as build_halftrack.py imports this file)
    work = os.path.join(a.out, 'work')
    for d in (work, os.path.join(a.out, 'Models'), os.path.join(a.out, 'Maps')):
        os.makedirs(d, exist_ok=True)

    if a.draft:
        j.PACK = 'AABB'                                 # (the close packing takes a minute)
    if a.repaint:
        for which in [s for s in a.stage if s in SIZES]:
            bpy.ops.wm.open_mainfile(filepath=os.path.join(os.path.abspath(work), which + '.blend'))
            o = bpy.data.objects[which]
            for x in bpy.context.selected_objects:
                x.select_set(False)
            o.select_set(True)
            bpy.context.view_layer.objects.active = o
            textures(o, json.loads(o['names']), which, a, burnt if which == 'wreck' else painted)
        a.stage = [s for s in a.stage if s not in SIZES]

    for which in ('body', 'top', 'mech'):
        if which not in a.stage:
            continue
        bpy.ops.wm.read_factory_settings(use_empty=True)
        parts = parts_of(a, 0, work, 'n' + which)
        if which == 'mech':
            panes = {o['part'].split('__')[0]: opel.pane(o, None) for o in parts if o['paint'] == 'Glass'}
            panes = {k: (np.frombuffer(v, '<f4').reshape(-1, 8).astype(float), np.frombuffer(f, '<u2').reshape(-1, 3).astype(int)) for k, (v, f) in panes.items()}
            np.save(os.path.join(work, 'panes.npy'), [panes], allow_pickle=True)
        for o in [o for o in parts if o['paint'] == 'Glass']:
            parts.remove(o)
            bpy.data.objects.remove(o)
        parts = j.seen_only(parts)
        # the others stay for the shade they throw
        o, names = j.together([o for o in parts if group_of(o) == which], which)
        j.layout(o, 0.0016)
        laid_out(a, o, names, which)
        textures(o, names, which, a, painted)
    if 'far' in a.stage:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        o, names = j.together(j.seen_only([o for lv in (1, 2, 3) for o in parts_of(a, lv, work, 'f') if o['paint'] != 'Glass']), 'far')
        j.layout(o, 0.0016)
        laid_out(a, o, names, 'far')
        textures(o, names, 'far', a, painted)
    if 'wreck' in a.stage:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        left = [o for lv in (1, 2, 3) for o in parts_of(a, lv, work, 'w') if o['part'].split('__')[1] not in WRECKED and not o['part'].split('__')[0] in CURTAINS]
        for o in left:
            buckled(o)
        o, names = j.together(j.seen_only(left), 'wreck')
        j.layout(o, 0.0022)
        laid_out(a, o, names, 'wreck')
        textures(o, names, 'wreck', a, burnt)
    if 'model' in a.stage:
        for model in a.cars.split(','):
            assembled(a, model)
            if not a.no_wreck:
                wreck(a, model)


if __name__ == '__main__':
    main()
