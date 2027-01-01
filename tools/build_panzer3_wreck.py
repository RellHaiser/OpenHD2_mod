"""Builds the burnt-out Panzer III Ausf. E of Africa 2: its turret as a gun that one can still man, the wreck it stands on, and the turret that lies beside another wreck.

    SCULTA_EXE=.../sculta blender -b --factory-startup -P tools/build_panzer3_wreck.py -- --game MODELS --out DIR [--stage gun,gunfar,hull,mech,hullfar,model] [--draft] [--shape] [--repaint]

--game    the unpacked game's models: la_Pancer_Vez (.4ds, _f00_00.5DS), la_PanzRoz, la_PanzRoz03, la_Panzer IIIAf
--out     gets Models/la_Pancer_Vez.4ds       the gun: seat, names, limits and sight stay the game's
               Models/la_Pancer_Vez_f00_00.5DS  a shot: the barrel jumps back, the eye shakes a little
               Models/la_PanzRoz.4ds          the wreck without its turret
               Models/la_PanzRoz03.4ds        the turret on the ground
               Maps/la_pz3wt.bmp (turret), ..tl.bmp (its levels 1 to 3), ..b.bmp (hull), ..m.bmp (wheels, small things), ..l.bmp (levels 1 to 3), ..k.bmp and ..h.bmp (the tracks: solid, with holes),
               and for OpenHD2 the normal and specular maps (.dds) of the near level: la_pz3wt, ..b, ..m and ..k, and the turret's far levels' specular map (..tl)
All stages but the last can run at the same time; --shape, --draft and --repaint are those of build_panzer3.py.

The shape is that of the tank (panzer3_source.py, panzer3_parts.py) with panzer3_wreck.py's changes.
The missions hide and move some pieces of the wreck by their names (the thrown track, the lost wheel, the muffler ..): frames and places of these stay the game's.
Every mesh has four levels. The game's had three at most, so that the light maps some missions carry for them are not taken for the new ones.
"""
import argparse
import math
import os
import re
import sys

import bmesh
import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_panzer3 as tank        # noqa: E402  (first: it sets up the tables of build_tiger and build_jeep)
import build_tiger as t             # noqa: E402
import build_jeep as j              # noqa: E402
import build_mg34 as b              # noqa: E402
import hand_maps                    # noqa: E402
import hd2_4ds as h                 # noqa: E402
import hd2_5ds as h5                # noqa: E402
import paint                        # noqa: E402
import panzer3_source as shape      # noqa: E402
import panzer3_tracks as tracks     # noqa: E402
import panzer3_wreck as plan        # noqa: E402
import surf                         # noqa: E402
import surface_maps                 # noqa: E402
import vehicle_check                # noqa: E402

GUN, WRECK, LYING = 'la_Pancer_Vez', 'la_PanzRoz', 'la_PanzRoz03'
TURRET, HULL, MECH, FAR, TURRET_FAR = 'gun', 'hull', 'mech', j.FAR, j.BURNT      # (the last two are painted at twice their size)
HALF = (HULL, MECH)                                       # their specular maps are half as large as the pictures
MAPS = {TURRET: 'la_pz3wt.bmp', TURRET_FAR: 'la_pz3wtl.bmp', HULL: 'la_pz3wb.bmp', MECH: 'la_pz3wm.bmp', FAR: 'la_pz3wl.bmp'}
TRACKS = 'la_pz3w'
M = 1e-3
ROUND = 0.0035                                           # the edges in the normal map
DROP = 0.1146                                            # the wreck's and the gun's zero is so much above the tank's
SEAT = shape.AXIS * M                                    # the turret stands so far ahead of the wreck's middle; the game's stood on it
KEPT = ('VIEW00', 'Zamerovac02')
DOORS = {'Mesh01': 'Dverka left', 'Mesh04': 'Dverka Right', 'BARREL02_00': 'BARREL00_00', 'lidR': 'poklop', 'lidL': 'poklop'}
FRAMES, RECOIL, STILL = 10, 0.16, (0.0, 0.0, 0.0, 1.0)
SHAKE = ((0, 0.0, 0.0), (1, 0.45, 0.10), (3, -0.22, -0.08), (5, 0.10, 0.04), (8, 0.0, 0.0), (FRAMES, 0.0, 0.0))      # frame, degrees up, degrees aside
PITCH, ROLL, HANG, LIFT = 5.0, -3.0, 11.0, -0.37                      # the turret on the ground: it follows the slope there, and its gun has come down on it
SMALL = tank.SMALL + ('stub', 'racebolts', 'race', 'shotlip')


def beaten(o):
    """Thin sheet has warped; over the lost wheel the bang has thrown the fender up; the springs are weak, so the wheels' arms stand higher."""
    frame, piece = o['part'].split('__')
    side = j.AWAY * o['level']
    if piece in ('fender', 'lip', 'angle', 'flaps', 'hinge'):       # cut across, so that it can bend
        bm = bmesh.new()
        bm.from_mesh(o.data)
        cuts = [(x, 0) for x in np.arange(-2.55, 2.75, (0.34, 0.51, 0.85, 1.7)[o['level']])]
        if frame.startswith('Loft') and o['level'] == 0:
            cuts += [(0, y * s) for y in (1.06, 1.22) for s in (1, -1)]
        if frame == 'Loft05' and o['level'] < 2:         # finer where it is thrown up: else its two sides would cross
            cuts += [(x, 0) for x in np.arange(-1.6, 1.3, (0.17, 0.24)[o['level']]) + 0.02] + [(0, 1.12), (0, 1.29)]
        for x, y in cuts:
            bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(x, y + side, 0), plane_no=(1, 0, 0) if x else (0, 1, 0))
        bmesh.ops.triangulate(bm, faces=bm.faces)
        bm.to_mesh(o.data)
        bm.free()
    P = np.array([v.co for v in o.data.vertices])        # x ahead, y left, z up
    P[:, 1] -= side
    o.data.attributes.new('rest', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', P.ravel())
    if frame.startswith(('Loft', 'Mesh03', 'Line04', 'Box2')):
        d = np.stack([paint.noise(P, 2.6, 30 + i) - 0.5 for i in range(3)], 1) * 0.09
        small = np.stack([paint.noise(P, 8, 40 + i) - 0.5 for i in range(3)], 1) * 0.03
        if frame.startswith('Loft'):                     # (dents finer than the cuts would make the sheet's two sides cross)
            small[:, 2] = 0
        d += small
        if frame.startswith('Loft'):                     # (the track runs close below)
            d[:, 2] = np.maximum(d[:, 2], -0.4 * d[:, 2]) + 0.004
        P += d
    if frame == 'Loft05':
        out = np.clip((P[:, 1] - 0.93) / 0.52, 0, 1.2)
        k = out * np.exp(-((P[:, 0] + 0.15) / 0.55) ** 2)
        P[:, 2] += 0.34 * k
        P[:, 1] -= 0.16 * k * out
        P[:, 2] += (0.05 + 0.10 * out) * np.clip((P[:, 0] - 1.95) / 0.8, 0, 1) ** 1.5
    if frame == 'Loft04':
        out = np.clip((-P[:, 1] - 0.93) / 0.52, 0, 1.2)
        P[:, 2] += (0.02 + 0.12 * out) * np.clip((-1.95 - P[:, 0]) / 0.65, 0, 1) ** 1.5
    if piece == 'arms' and np.ptp(P[:, 0]) > 0.3:
        P[:, 2] += plan.SAG * np.clip((P[:, 0].max() - 0.056 - P[:, 0]) / 0.4, 0, 1)
    P[:, 1] += side
    o.data.vertices.foreach_set('co', P.ravel())


def as_new(layout):
    """The layout of a piece as it was before it was bent: a dented plate is still one plate, not hundreds of planes."""
    def do(o):
        me = o.data
        rest = me.attributes.get('rest')
        if not rest:
            return layout(o)
        bent, flat = np.empty(3 * len(me.vertices)), np.empty(3 * len(me.vertices))
        me.vertices.foreach_get('co', bent)
        rest.data.foreach_get('vector', flat)
        me.vertices.foreach_set('co', flat)
        me.update()
        layout(o)
        me.vertices.foreach_set('co', bent)
        me.update()
        me.attributes.remove(me.attributes['rest'])
    return do


def parts(a, kind, levels, work, tag, keep=lambda o: True):
    a.early = kind                                       # (parts_of hands it on to text())
    out = []
    for lv in levels:
        for o in t.parts_of(a, lv, work, tag):
            if keep(o):
                beaten(o)
                out.append(o)
            else:
                bpy.data.objects.remove(o)
    return out


def track_maps(a):
    """The burnt tracks, but browner and with the desert's sand in their recesses."""
    keep = {}
    solid, keyed, full = tracks.textures(surf.par(paint.noise), None, 0.3, True, keep)
    gloss = 0.25 * keep['gloss'][::-1]                   # (rust has next to none)
    n = np.concatenate((-keep['slope'], np.ones((*gloss.shape, 1))), 2)
    n = (n / np.linalg.norm(n, axis=2, keepdims=True))[::-1]
    surface_maps.save(os.path.join(a.out, 'Maps', TRACKS + 'k'), n[..., :2], np.repeat(0.04 + 0.5 * gloss[..., None], 3, 2), (0.16 + 0.8 * gloss).clip(0, 1), 1)

    def sandy(px):
        light = px.mean(-1, keepdims=True)
        sand = 0.08 + 0.34 * np.clip(1.15 - light / light[light > 4].mean(), 0, 1)
        return np.clip(px * (1.40, 1.55, 1.60) * (1 - sand) + np.array((150.0, 124, 88)) * sand, 0, 255)
    b.save_bmp(sandy(solid)[::-1] / 255, os.path.join(a.out, 'Maps', TRACKS + 'k.bmp'))
    tracks.save_keyed(sandy(keyed), full, os.path.join(a.out, 'Maps', TRACKS + 'h.bmp'), (52, 41, 32))


def with_maps(a, work, tex, *more):
    """t.laid_out, and from the same paint the picture's normal map (the near level only) and specular map."""
    if a.shape:
        return t.laid_out(a, work, tex, *more, plan.painted)
    keep = {}
    t.laid_out(a, work, tex, *more, lambda *q: plan.painted(*q, keep=keep))
    o, k = bpy.data.objects[tex], 2 if tex == TURRET_FAR else 1
    size = j.SIZES[tex] * k
    used = j.maps(o, size)[2] >= 0
    q = np.zeros((size, size, 3), 'f4')
    q[used] = np.stack([keep[x] for x in ('light', 'gloss', 'relief')], 1)
    bent = None
    if k > 1:                                            # painted at twice its size
        n = size // k
        weight = used.reshape(n, k, n, k).sum((1, 3))
        q = q.reshape(n, k, n, k, 3).sum((1, 3)) / np.maximum(weight, 1)[..., None]
        used = weight > 0
    else:
        normals, there = hand_maps.rounded(o, size, ROUND)
        there &= used
        bent = surface_maps.bend(o, normals, b.bled(q[..., 2:], used, 4)[..., 0]) * there[..., None]
        print('%s: %.0f%% of the texels bent by more than 5 degrees' % (tex, 100 * (np.hypot(*bent[there].T) > 0.087).mean()))
        bent = b.bled(bent, there, 12)
    print('%s: highlight %.3f, gloss %.2f' % (tex, *q[used][:, :2].mean(0)))
    q = np.clip(b.bled(q, used, 12), 0, 1)
    surface_maps.save(os.path.join(a.out, 'Maps', os.path.splitext(MAPS[tex])[0]), bent, np.repeat(q[..., :1], 3, 2), q[..., 1], *((1,) if tex in HALF else ()))


def merged(arr):
    """Arrays of one frame and level joined."""
    V, F, n = [], [], 0
    for v, q in arr:
        V.append(v)
        F.append(q + n)
        n += len(v)
    return np.concatenate(V), np.concatenate(F)


def turned(V, about, axis, degrees):
    """The arrays turned about an axis (0 x, 1 y, 2 z of the game) through `about`; from the axis after it to the one after that."""
    q, V = math.radians(degrees), V.copy()
    i, k = (axis + 1) % 3, (axis + 2) % 3
    R = np.eye(3)
    R[i, i] = R[k, k] = math.cos(q)
    R[i, k], R[k, i] = math.sin(q), -math.sin(q)
    V[:, :3] = (V[:, :3] - about) @ R + about
    V[:, 3:6] = V[:, 3:6] @ R
    return V


def four_levels(model):
    """Four levels for every mesh, see above."""
    for f in model['frames']:
        if f.get('lods') and f['name'] not in KEPT:
            l = [x for x in f['lods'] if len(x['vertices']) > 3 * 32] or f['lods'][:1]
            while len(l) < 4:
                l.append(j.tiny(l[0]['groups'][0]['material']))
            for x, far in zip(l, t.METRES):
                x['distance'] = far ** 2
            f['lods'] = l
    return model


def loaded(work, names):
    return [np.load(os.path.join(work, x + '.npy'), allow_pickle=True)[0] for x in names]


def finish(a, model, name):
    model = four_levels(h.without_unused_materials(model))
    j.report(model)
    h.save(model, os.path.join(a.out, 'Models', name + '.4ds'))


def gun(a, work, plain):
    model = h.load(os.path.join(a.game, GUN + '.4ds'))
    by = {f['name']: f for f in model['frames']}
    x, y, z = by['SEAT00']['pos']
    by['SEAT00']['pos'] = (x, y, z + SEAT)
    n = len(model['materials'])
    model['materials'] += [b.textured(plain, MAPS[k]) for k in (TURRET, TURRET_FAR)]
    # as the frames stand with the turret straight ahead
    straight = [dict(f, rot=STILL) if f['name'] == 'HORT00' else f for f in model['frames']]
    places = vehicle_check.VehicleChecker.matrices(straight)
    world = {f['name']: q for f, q in zip(model['frames'], places)}
    shift = np.array(world['HORT00'][1]) - np.array(a.hort)
    print('  tank to gun', shift.round(4))
    sets = []
    for arr, material in zip(loaded(work, (TURRET, TURRET_FAR)), (n + 1, n + 2)):
        new = {}
        for (frame, lv), (V, F) in arr.items():
            if frame != 'lidhole':
                V = V.copy()
                V[:, :3] += shift
                new.setdefault((DOORS.get(frame, frame), lv), []).append((V, F))
        sets.append(({k: merged(v) for k, v in new.items()}, material))
    j.source_of = lambda frame: (frame, np.eye(3), 'vehicle')
    out = j.assembled(model, sets, places, t.METRES, KEPT, 1.0)
    finish(a, out, GUN)
    at = {f['name']: f['pos'] for f in out['frames']}
    x, y, z = at['BARREL00_00']

    def turn(up, aside):                                 # (the keys are the frame's own rotation: x, y, z, w)
        u, v = math.radians(up) / 2, math.radians(aside) / 2
        return math.sin(u) * math.cos(v), math.cos(u) * math.sin(v), 0.0, math.cos(u) * math.cos(v)
    objects = [('BARREL00_00', {'rot': [(0, STILL), (FRAMES, STILL)], 'pos': [(k, (x, y, z - d)) for k, d in ((0, 0.0), (1, RECOIL), (3, RECOIL * 0.8), (8, 0.012), (FRAMES, 0.0))]}),
               ('CAMERAFPV', {'rot': [(k, turn(u, v)) for k, u, v in SHAKE]})]
    with open(os.path.join(a.out, 'Models', GUN + '_f00_00.5DS'), 'wb') as f:
        f.write(h5.build(FRAMES, objects, h5.load(os.path.join(a.game, GUN + '_f00_00.5DS'))['raw'][6:14]))


def lying(a, work, plain):
    """One mesh, about the middle of the turret's ring: its gun hangs on the ground, one of the cupola's lids is gone. In Africa 2 a machine gun fires over its cupola: that is no higher than the game's."""
    model = h.load(os.path.join(a.game, LYING + '.4ds'))
    n = len(model['materials'])
    model['materials'] += [b.textured(plain, MAPS[k]) for k in (TURRET, TURRET_FAR)]
    trunnion = np.array(shape.GUN) * M
    foot = np.array((0, 1.437, shape.AXIS * M))
    f = model['frames'][0]
    levels = {}
    for arr, material in zip(loaded(work, (TURRET, TURRET_FAR)), (n + 1, n + 2)):
        for (frame, lv), (V, F) in sorted(arr.items()):
            if frame in ('Celo_veze01', 'BARREL02_00'):
                V = turned(V, trunnion, 0, HANG)
            if frame == 'lidL':                          # blown off
                continue
            V = V.copy()
            V[:, :3] -= foot
            V = turned(turned(V, np.zeros(3), 0, -PITCH), np.zeros(3), 2, ROLL)
            V[:, 1] += LIFT
            levels.setdefault(lv, []).append((V, F))
        for lv, q in levels.items():
            if isinstance(q, list):
                levels[lv] = (*merged(q), material)
    f['lods'] = []
    for lv in sorted(levels):
        V, F, material = levels[lv]
        v, q = j.packed(V, F)
        f['lods'].append({'distance': 1.0, 'unk': 0, 'vertices': v, 'groups': [{'faces': q, 'material': material}]})
    finish(a, model, LYING)


def wreck(a, work, plain, holes):
    model = h.load(os.path.join(a.game, WRECK + '.4ds'))
    n = len(model['materials'])
    model['materials'] += [b.textured(plain, MAPS[k]) for k in (HULL, MECH, FAR)] + [b.textured(plain, TRACKS + 'k.bmp'), dict(b.textured(holes, TRACKS + 'h.bmp'), flags=holes['flags'] | 0x10000000)]
    hull, mech, far, solid, keyed = range(n + 1, n + 6)
    homes, wheels = [], {1: {}, -1: {}}                  # where a frame's mesh belongs in the tank, though the frame may lie on the ground
    for f in model['frames']:
        x, y, z = f['pos']
        home = np.array((x, y + DROP, z))
        m = re.match(r'WH([LR])0(\d)$', f['name'])
        if m:
            side, axle = 1 if m.group(1) == 'R' else -1, int(m.group(2))
            q = a.wheels[side][axle]
            home = np.array((side * 1.22, q[1] + (plan.SAG if 0 < axle < 7 else 0) - tracks.s.DROP[axle], q[0]))
            wheels[side][axle] = (q[0], q[1] + (plan.SAG if 0 < axle < 7 else 0), q[2])
            if f['name'] != 'WHL04':
                f['pos'] = tuple(home - (0, DROP, 0))
        if f['name'] == 'Cylinder46':
            home = np.array((1.208, shape.ROLLERS[1] * M, shape.ROLLERS[0][1][0] * M))
        if f['name'] == 'Box22':
            home = np.array((-1.048, 1.310, -1.062))
        homes.append((np.eye(3), home))
    world = {f['name']: q for f, q in zip(model['frames'], homes)}
    j.source_of = tank.frames_of(world)
    strips = {'STRIPL01': tracks.mesh(wheels, 1), 'STRIPL02': plan.thrown(wheels[-1], DROP)}
    sets = list(zip(loaded(work, (HULL, MECH, FAR)), (hull, mech, far)))
    have = {k[0] for arr, _ in sets for k in arr}
    for f in model['frames']:
        src = j.source_of(f['name'])[0]
        if f.get('lods') and f['name'] not in strips and src not in have:
            print('  nothing for', f['name'])
            f['lods'] = [j.tiny(mech)]
    bare = tuple(f['name'] for f in model['frames'] if f.get('lods') and f['name'] not in strips and j.source_of(f['name'])[0] not in have)
    out = j.assembled(model, sets, homes, t.METRES, bare + tuple(strips), 1.0)
    for f in out['frames']:
        if f['name'] in strips:
            f['lods'] = []
            for lv in range(4):
                data, groups, k = b'', [], 0
                for (V, F), material in list(zip(strips[f['name']], (solid, keyed)))[:2 if lv < 2 else 1]:
                    v, q = j.packed(V, F + k, place=world[f['name']])
                    data, k = data + v, k + len(V)
                    groups.append({'faces': q, 'material': material})
                f['lods'].append({'distance': 1.0, 'unk': 0, 'vertices': data, 'groups': groups})
    finish(a, out, WRECK)


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--game', required=True)
    p.add_argument('--out', required=True)
    p.add_argument('--stage', default='gun,gunfar,hull,mech,hullfar,model')
    p.add_argument('--draft', action='store_true', help='textures of half the size')
    p.add_argument('--shape', action='store_true', help='no textures')
    p.add_argument('--repaint', action='store_true', help='only the textures again, on the last layout')
    a = p.parse_args(sys.argv[sys.argv.index('--') + 1:])
    a.stage = a.stage.split(',')
    if a.shape:
        j.layout = lambda o, margin: None
    t.shape = plan
    j.SIZES.update({TURRET: 2048, HULL: 2048, MECH: 2048, FAR: 1024, TURRET_FAR: 1024})
    if a.draft:
        j.SIZES.update({k: v // 2 for k, v in j.SIZES.items()})
    j.LAYOUTS.update({'Box2%s__wires' % q: tank.face_on for q in '23'} | {'Box2%s__gridbolts' % q: tank.face_on for q in '23'} | {'telo__racebolts': tank.face_on} | {'Box2%s__%s' % (q, x): tank.planes for q in '23' for x in ('airboxes', 'gridframes')})
    j.LAYOUTS = {k: as_new(v) for k, v in j.LAYOUTS.items()}
    j.ROUND += ('Box22__wires', 'Box23__wires', 'Box22__gridbolts', 'Box23__gridbolts', 'telo__racebolts')
    j.TEXELS.update({'telo__gearbox': 0.4, 'telo__tunnel': 0.4, 'telo__bins': 0.4, 'telo__seats': 0.4, 'telo__springs': 0.3, 'telo__bars': 0.4, 'telo__cases': 0.5, 'telo__race': 0.7, 'telo__stub': 0.4,
                     'telo__well': 0.3, 'lidhole__dark': 0.2, 'Box22__intakes': 1.2, 'Box23__intakes': 1.2, 'telo__gridframes': 1.0, 'telo__shothole': 0.4, 'vez__shothole': 0.4})
    a.jeep = j.Jeep(WRECK, '', None, (), (), (), tank.colours.DESERT, (None,) * 4)
    a.jeep.maps.update(MAPS)
    a.jeep.bright.update({k: None for k in MAPS})
    work = os.path.join(a.out, 'work')
    for d in (work, os.path.join(a.out, 'Models'), os.path.join(a.out, 'Maps')):
        os.makedirs(d, exist_ok=True)

    def small(o):
        frame, piece = o['part'].split('__')
        return o['paint'] != 'Paint' or frame.startswith('Cylinder') or piece in SMALL
    if TURRET in a.stage:
        with_maps(a, work, TURRET, lambda: parts(a, 'turret', (0,), work, 'gun'), 0.0014)
    if 'gunfar' in a.stage:
        with_maps(a, work, TURRET_FAR, lambda: parts(a, 'turret', (1, 2, 3), work, 'gunfar'), 0.0022)
    if HULL in a.stage:
        with_maps(a, work, HULL, lambda: parts(a, 'hull', (0,), work, 'hull', lambda o: not small(o)), 0.0014)
    if 'tracks' in a.stage:
        track_maps(a)
    if MECH in a.stage:
        with_maps(a, work, MECH, lambda: parts(a, 'hull', (0,), work, 'mech', small), 0.0014)
        if not a.shape:
            track_maps(a)
    if 'hullfar' in a.stage:
        t.laid_out(a, work, FAR, lambda: parts(a, 'hull', (1, 2, 3), work, 'hullfar'), 0.0022, plan.painted)
    if 'model' in a.stage:
        donor = h.load(os.path.join(a.game, 'la_Panzer IIIAf.4ds'))
        tank.rebuilt(donor)
        world = {f['name']: q for f, q in zip(donor['frames'], vehicle_check.VehicleChecker.matrices(donor['frames']))}
        a.hort = world['HORT02'][1]
        a.wheels = {1: {}, -1: {}}
        for name, (_, at) in world.items():
            m = re.match(r'WH([LR])0(\d)$', name)
            if m:
                axle = int(m.group(2))
                a.wheels[1 if m.group(1) == 'R' else -1][axle] = (at[2], at[1], {0: shape.SPROCKET, 7: shape.IDLER}.get(axle, shape.WHEEL) * M)
        plain = next(m for m in donor['materials'] if m['flags'] == 0x840001)
        holes = next(m for m in donor['materials'] if m['flags'] == 0x20048001)
        gun(a, work, plain)
        lying(a, work, plain)
        wreck(a, work, plain, holes)


if __name__ == '__main__':
    main()
