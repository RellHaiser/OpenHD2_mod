"""Builds the BMW R 75 with our MG 34 on its sidecar, la_BmwR75M: a new vehicle beside the game's la_BmwR75; and both motorcycles in sand, la_BmwR75Af and la_BmwR75MAf.

    SCULTA_EXE=.../sculta blender -b --factory-startup -P tools/build_bmw_mg34.py -- --mods DIR --out DIR [--stage gun,wreck,model,africa] [--paints e,d] [--draft] [--repaint]

--mods    holds BMW_R75 (tools/build_bmw.py), MG34 and MG34_Ground (tools/build_mg34.py, build_mg34_ground.py): the motorcycle, the gun and its drum come from there
--out     gets Models/ la_BmwR75M.4ds, cla_BmwR75M.4ds (wreck), DMla_BmwR75M.4ds (hit zones), sla_BmwR75M.6ds (shadow), la_BmwR75M_f02_00.5DS (shot) and
          Maps/ la_bmr75g.bmp (mount and drum carrier), cla_bmr75g.bmp (burnt: the mount), cla_bmr75h.bmp (burnt: the gun). The rest of the textures are the three mods'.
          la_bmr75dg.bmp and cla_bmr75dg.bmp are the mount in sand
--stage   africa makes the two in sand from the finished ones in --mods, so it comes last of all, after tools/build_belts.py

The motorcycle keeps its frames. Its bare post is taken out of the sidecar's mesh, the seat becomes a gunner's (SEAT18), and below it hang HORT02 > VERT02 > BARREL02_00. The gun is
the one of w_mg34MP with its folded bipod, but fed from the 50 round drum, as the carried one: a belt would hang into the gunner's lap. The item is the mounted MG 34's with
the drum (201) for ammunition, 369. Run tools/build_belts.py after it: that marks the belt's way in the drum.
"""
import argparse
import copy
import json
import math
import os
import re
import shutil
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_bmw as bb              # noqa: E402    (sets build_jeep up for the motorcycle)
import build_jeep as j              # noqa: E402
import build_mg34 as b              # noqa: E402
import build_mg34_lafette as laf    # noqa: E402
import build_sdkfz222 as car        # noqa: E402    (boxes for the hit zones)
import build_shadows                # noqa: E402
import hd2_4ds as h                 # noqa: E402
import hd2_5ds as h5                # noqa: E402
import near_piece                   # noqa: E402
import vehicle_check                # noqa: E402
import bmw_mg34_parts as mount      # noqa: E402
import bmw_parts                    # noqa: E402
from bmw_paint import burnt, painted        # noqa: E402

MODEL, ITEM = 'la_BmwR75M', 369
AFRICA = {'la_BmwR75': 'la_BmwR75Af', 'la_BmwR75M': 'la_BmwR75MAf'}
PIVOT = np.array((mount.GX, mount.GY, mount.GZ)) / 1e3
SEAT = (0.074, 0.491, -0.306)                           # 5 cm left of the passenger's, so that the butt meets the shoulder
LIMITS = 'up25,down12,left35,right35'
STILL = (0.0, 0.0, 0.0, 1.0)
METRES = (11.0, 24.0, 48.0, 0.0)
# below the barrel, in metres from the pivot
LEFT, RIGHT = ((-0.010, -0.012, -0.452), (0.0000, 0.0877, -0.9956, 0.0000)), ((0.0, -0.057, -0.278), (0.5, 0.5, 0.5, 0.5))
EYE, BEHIND = (0.0, 0.106, -0.394), (-0.003, 0.634, -2.70)
DRUM_POINTS = (None, 1500, 'coarse 0', 'coarse 1')       # the drum's triangles by level; the coarse ones are the carried gun's
SPARE_POINTS = (2600, 'coarse 0', 'coarse 1')                         # each one's in the carrier
SOURCE_TO_FPV = np.array((0.0, b.FPV_UP, b.FPV_AHEAD))  # the first-person gun against the source (x across, y up, z ahead)
SOURCE_TO_GUN = np.array((0.0, -0.030, -0.274))         # w_mg34MP's gun against it

bb.SIZES.update(gun=1024, wreck=512)
bb.MAPS.update(gun='la_bmr75g.bmp', wreck='cla_bmr75g.bmp')
bb.BRIGHT['e'].update(gun=0.175, wreck=0.085)
bb.BRIGHT['d'].update(gun=0.235, wreck=0.090)
bb.SURFACES.append('gun')
bmw_parts.parts = mount.parts
bb.blocks = lambda: None
bb.spokes = lambda lv: None


def points(lod):
    return np.frombuffer(lod['vertices'], '<f4').reshape(-1, 8).copy()


def triangles(lod):
    return np.concatenate([np.frombuffer(g['faces'], '<u2').reshape(-1, 3) for g in lod['groups']]).astype(int)


def lod_of(V, T, material, metres):
    return {'distance': metres ** 2, 'unk': 0, 'vertices': V.astype('<f4').tobytes(), 'groups': [{'faces': T.astype('<u2').tobytes(), 'material': material}]}


def added(lod, V, T, material):
    """More vertices and faces for a level that has some."""
    n = len(lod['vertices']) // 32
    assert n + len(V) < 65535
    lod['vertices'] += V.astype('<f4').tobytes()
    lod['groups'].append({'faces': (T + n).astype('<u2').tobytes(), 'material': material})


def lumps(V, T):
    """The number of the connected piece that each vertex belongs to."""
    _, at = np.unique(V[:, :3].round(5), axis=0, return_inverse=True)
    at = at.reshape(-1)
    low = np.arange(at.max() + 1)
    t = at[T]
    while True:
        least = low[t].min(1)
        new = low.copy()
        for k in range(3):
            np.minimum.at(new, t[:, k], least)
        new = new[new]
        if (new == low).all():
            return low[at]
        low = new


def without_post(f, world):
    """The sidecar's mesh without the motorcycle's own bare post and its collar."""
    axes, place = np.array(world[0]), np.array(world[1])
    for lod in f['lods']:
        V, gone = points(lod), 0
        if len(V) < 5:
            continue
        P = V[:, :3] @ axes + place
        lump = lumps(V, triangles(lod))
        out = np.zeros(len(V), bool)
        for u in np.unique(lump):
            q = P[lump == u]
            lo, hi = q.min(0), q.max(0)
            if lo[0] > 0.050 and hi[0] < 0.142 and lo[2] > 0.235 and hi[2] < 0.345 and hi[1] > 0.82 and lo[1] > 0.74:
                out |= lump == u
        keep = np.flatnonzero(~out)
        new = np.full(len(V), -1)
        new[keep] = np.arange(len(keep))
        for g in lod['groups']:
            t = np.frombuffer(g['faces'], '<u2').reshape(-1, 3).astype(int)
            t = new[t[~out[t].any(1)]]
            g['faces'] = t.astype('<u2').tobytes()
        lod['vertices'] = V[keep].astype('<f4').tobytes()
        print('  post: %d vertices out' % out.sum())


def fewer(V, T, triangles_left):
    """The mesh with about so many triangles; its texture's layout stays."""
    if not triangles_left or triangles_left >= len(T):
        return V, T
    me = bpy.data.meshes.new('d')
    _, first, at = np.unique(V[:, :3].round(5), axis=0, return_index=True, return_inverse=True)
    at = at.reshape(-1)
    F = [tuple(int(at[i]) for i in t) for t in T]
    whole = [i for i, t in enumerate(F) if len(set(t)) == 3]
    me.from_pydata([tuple(float(x) for x in V[i, :3]) for i in first], [], [F[i] for i in whole])
    layer = me.uv_layers.new(name='UVMap')
    layer.data.foreach_set('uv', V[T[whole].reshape(-1), 6:8].astype(np.float32).ravel())
    o = bpy.data.objects.new('d', me)
    bpy.context.scene.collection.objects.link(o)
    m = o.modifiers.new('d', 'DECIMATE')
    m.ratio, m.use_collapse_triangulate = triangles_left / len(whole), True
    b.apply_modifiers(o)
    b.shade(o, 42)
    me = o.data
    me.calc_loop_triangles()
    index, out, tri = {}, [], []
    normals, uv = me.corner_normals, me.uv_layers.active.data
    for t in me.loop_triangles:
        q = []
        for l in t.loops:
            v, n, w = me.vertices[me.loops[l].vertex_index].co, normals[l].vector, uv[l].uv
            key = (me.loops[l].vertex_index, round(n.x, 2), round(n.y, 2), round(n.z, 2), round(w.x, 4), round(w.y, 4))
            if key not in index:
                index[key] = len(out)
                out.append((*v, *n, *w))
            q.append(index[key])
        tri.append(q)
    out, tri = np.array(out), np.array(tri)
    bpy.data.objects.remove(o)
    return out, tri


def drum_of(a):
    """The carried gun's drum in the mounted gun's space."""
    m = h.load(os.path.join(a.mods, 'MG34', 'Models', 'w_mg34FPV.4ds'))
    f = next(f for f in m['frames'] if f['name'] == 'magazine')
    axes, place = vehicle_check.VehicleChecker.matrices(m['frames'])[m['frames'].index(f)]
    holder = next(f for f in m['frames'] if f['name'] == 'fpv_weapon')
    V, T = points(f['lods'][0]), triangles(f['lods'][0])
    axes = np.array(axes)
    V[:, :3] = V[:, :3] @ axes + np.array(place) - np.array(holder['pos']) - SOURCE_TO_FPV + SOURCE_TO_GUN
    V[:, 3:6] = V[:, 3:6] @ axes
    print('  drum', V[:, :3].min(0).round(3), V[:, :3].max(0).round(3))
    carried = h.load(os.path.join(a.mods, 'MG34', 'Models', 'w_mg34.4ds'))
    coarse = [(points(l), triangles(l)) for l in next(f for f in carried['frames'] if f['name'] == 'mag2')['lods']]
    return V, T, coarse


def drum_level(drum, how):
    """The drum about its middle with so many triangles, and the name of its material."""
    V, T, coarse = drum
    if isinstance(how, str):
        V, T = coarse[int(how.split()[1])]
    V = V.copy()
    V[:, :3] -= (V[:, :3].min(0) + V[:, :3].max(0)) / 2
    return (V, T, 'coarse') if isinstance(how, str) else (*fewer(V, T, how), 'drum')


def rig(model, gun, arrays, drum, numbers, burnt_ones=False):
    """The gunner's seat, the fork, the cradle and the gun below it, at the end of the model's frames."""
    F = model['frames']
    index = {f['name']: i + 1 for i, f in enumerate(F)}
    theirs = {f['name']: f for f in gun['frames']}
    if 'VIEW00' in theirs and not burnt_ones:                                                   # (this gun has the walls, not the part that replaces them)
        theirs['BARREL00_00']['lods'][0] = near_piece.joined(gun, theirs['BARREL00_00']['lods'][0])
        laf.closed_inside(theirs['BARREL00_00']['lods'][0], theirs['CAMERAFPV']['pos'])
    seat = index.get('SEAT02')
    if seat:
        body = np.array(vehicle_check.VehicleChecker.matrices(F)[index['BODY'] - 1][1])
        F[seat - 1].update(params='SEAT18,name7101', pos=tuple(float(q) for q in np.array(SEAT) - body))
    base = np.array(SEAT) if seat else np.zeros(3)

    def add(name, parent, pos, like, params='', rot=STILL, lods=None):
        f = copy.deepcopy(theirs[like])
        f.update(name=name, parent=index[parent] if parent else 0, pos=tuple(float(q) for q in pos), rot=rot, params=params)
        if lods is not None:
            f['lods'] = lods
        F.append(f)
        index[name] = len(F)
    levels = range(1, 4) if burnt_ones else range(4)
    metres = (0, 20.0, 45.0, 0.0) if burnt_ones else METRES
    mounted = lambda frame: [lod_of(*local(arrays[(frame, lv)], PIVOT), numbers['mount'], metres[lv]) for lv in levels if (frame, lv) in arrays]      # noqa: E731

    def closed(lods):
        if lods[-1]['distance']:
            lods.append(j.tiny(numbers['mount']))
        return lods
    if seat:
        add('HORT02', 'SEAT02', PIVOT - base, 'HORT00', 'SOUNDM78')
        add('VERT02', 'HORT02', (0, 0, 0), 'VERT00')
        first, second, zero = 'HORT02', 'VERT02', (0, 0, 0)
    else:
        first = second = None                           # (the wreck has only meshes; the game finds them by their names)
        zero = PIVOT
    lods = []
    for i, lv in enumerate(levels):
        q = copy.deepcopy(theirs['BARREL00_00']['lods'][lv])
        q['distance'] = metres[lv] ** 2
        for g in q['groups']:
            g['material'] = numbers['gun'] if lv < 2 or burnt_ones else numbers['far']
        folded = theirs['Stojan']['lods'][lv]
        added(q, points(folded), triangles(folded), q['groups'][0]['material'])
        q['groups'] = [{'faces': b''.join(g['faces'] for g in q['groups']), 'material': q['groups'][0]['material']}]
        lods.append(q)
    add('BARREL02_00', second, zero, 'BARREL00_00', 'itemid%d,%s,matid12,hs180,vs180' % (ITEM, LIMITS), lods=lods)
    add('mgfork', first, zero, 'vidlice', 'matid12', lods=closed(mounted('mgfork')))
    add('mgcradle', second, zero, 'koliba', 'matid12', lods=closed(mounted('mgcradle')))
    if burnt_ones:
        add('mgdrum', None, zero, 'vidlice', lods=[j.tiny(numbers['mount'])])           # it is gone
        return
    G = 'BARREL02_00'
    add('SHDUM02', G, theirs['SHDUM00']['pos'], 'SHDUM00')
    add('CARDUM02', G, theirs['CARDUM00']['pos'], 'CARDUM00', rot=theirs['CARDUM00']['rot'])
    add('CAMERAFPVGun', G, EYE, 'CAMERAFPV')
    add('CAMERA3RDGun', G, BEHIND, 'CAMERA3RD')
    add('LWS', G, LEFT[0], 'LWS', rot=LEFT[1])
    add('RWS', G, RIGHT[0], 'RWS', rot=RIGHT[1])
    V, T, _ = drum
    middle = (V[:, :3].min(0) + V[:, :3].max(0)) / 2
    lods = []
    for how, m in zip(DRUM_POINTS, METRES):
        W, F_, name = drum_level(drum, how)
        lods.append(lod_of(W, F_, numbers[name], m))
    add('mgdrum', G, middle, 'vidlice', 'matid12', lods=lods)


def local(mesh, place):
    V, T = mesh
    V = V.copy()
    V[:, :3] -= place
    return V, T


def spare_drums(drum):
    """Two drums side by side in the carrier, by level: their axes across, each one's feed outward."""
    x, y, z = np.array(mount.TRAY) / 1e3
    out = []
    for n in SPARE_POINTS:
        W, F, name = drum_level(drum, n)
        P, Q = [], []
        for s in (1, -1):
            turn = np.array(((0, 0, -s), (0, 1, 0), (s, 0, 0)), float)      # z to x: turned about the vertical
            q = W.copy()
            q[:, :3], q[:, 3:6] = W[:, :3] @ turn, W[:, 3:6] @ turn
            lo, hi = q[:, :3].min(0), q[:, :3].max(0)
            q[:, :3] += (x + s * 0.0615 - (lo[0] + hi[0]) / 2, y + 0.005 - lo[1], z - (lo[2] + hi[2]) / 2)
            Q.append(F + sum(len(p) for p in P))
            P.append(q)
        out.append((np.concatenate(P), np.concatenate(Q), name))
    return out


def in_frame(mesh, world):
    V, T = mesh
    axes = np.linalg.inv(np.array(world[0]))
    V = V.copy()
    V[:, :3] = (V[:, :3] - np.array(world[1])) @ axes
    V[:, 3:6] = V[:, 3:6] @ np.linalg.inv(axes).T
    V[:, 3:6] /= np.maximum(np.linalg.norm(V[:, 3:6], axis=1), 1e-9)[:, None]
    return V, T


def material(model, like, picture):
    model['materials'].append(b.textured(like, picture))
    return len(model['materials'])


def assembled(a):
    m = h.load(os.path.join(a.mods, 'BMW_R75', 'Models', 'la_BmwR75.4ds'))
    gun = h.load(os.path.join(a.mods, 'MG34_Ground', 'Models', 'w_mg34MP.4ds'))
    arrays = np.load(os.path.join(a.out, 'work', 'gun.npy'), allow_pickle=True)[0]
    drum = drum_of(a)
    plain = next(q for q in m['materials'] if q['diffuse_map'].lower() == 'la_bmr75b.bmp')
    numbers = {k: material(m, plain, v) for k, v in (('mount', 'la_bmr75g.bmp'), ('gun', 'w_mg34gnd.bmp'), ('far', 'w_mg34gndlod.bmp'), ('drum', 'w_mg34drum.bmp'), ('coarse', 'w_mg34lod.bmp'))}
    world = dict(zip([f['name'] for f in m['frames']], vehicle_check.VehicleChecker.matrices(m['frames'])))
    telo = next(f for f in m['frames'] if f['name'] == 'telo')
    without_post(telo, world['telo'])
    spares = spare_drums(drum)
    for lv, lod in enumerate(telo['lods']):
        if ('telo', lv) in arrays:
            added(lod, *in_frame(arrays[('telo', lv)], world['telo']), numbers['mount'])
        if lv < len(spares):
            added(lod, *in_frame(spares[lv][:2], world['telo']), numbers[spares[lv][2]])
    rig(m, gun, arrays, drum, numbers)
    m = h.without_unused_materials(m)
    print(MODEL)
    j.report(m)
    h.save(m, os.path.join(a.out, 'Models', MODEL + '.4ds'))
    parts = [dict(f, lods=[[l for l in f['lods'] if len(l['vertices']) > 32 * 4][-1]]) for f in m['frames']
             if f.get('lods') and not f['name'].startswith('BILLBOARD') and any(len(l['vertices']) > 32 * 4 for l in f['lods'])]
    with open(os.path.join(a.out, 'Models', 's' + MODEL + '.6ds'), 'wb') as f:
        f.write(build_shadows.convert(dict(m, frames=parts)))
    print('  shadow: %d vertices' % sum(len(f['lods'][0]['vertices']) // 32 for f in parts))
    shot(a, MODEL)
    damage(a, MODEL, m['frames'], (SEAT[0], SEAT[2]))


def shot(a, model):
    """The tripod gun's recoil; the drum moves with the barrel, the eye by the shake it has there."""
    old = h5.load(os.path.join(a.mods, 'MG34_Ground', 'Models', 'w_mg34MP_f00_00.5DS'))
    keys = []
    for name, new in (('BARREL00_00', 'BARREL02_00'), ('CAMERAFPV', 'CAMERAFPVGun')):
        t = h5.tracks(old, next(o for o in old['objects'] if o['name'] == name))
        d = {}
        for kind, (times, at) in t.items():
            n = 4 if kind == 'rot' else 3
            d[kind] = [(x, tuple(float(v) for v in np.frombuffer(old['raw'], '<f4', n, at + 4 * n * i))) for i, x in enumerate(times)]
        keys.append((new, d))
    with open(os.path.join(a.out, 'Models', model + '_f02_00.5DS'), 'wb') as f:
        f.write(h5.build(old['frames'], keys, old['raw'][6:14]))


def damage(a, model, vehicle, beside):
    """The hit zones: our own boxes about the parts, with the health that the game's motorcycle has there. `beside`: x and z of who sits in the sidecar."""
    F, index = [], {}
    like = next(f for f in vehicle if f['name'] == 'telo')
    dummy = next(f for f in vehicle if f['name'] == 'SMOKE_MOTOR')
    shell = {'flags': 134250497}

    def add(name, params, mesh=None, at=(0.0, 0.0, 0.0), parent='D_ZONE00'):
        f = {k: v for k, v in (like if mesh else dummy).items() if k != 'lods'}
        if mesh:
            at = np.mean([v[:3] for v in mesh[0]], 0)
            f['lods'] = [car.as_lod(mesh, (np.eye(3), at))]
        base = np.array(F[index[parent] - 1]['pos']) if index else np.zeros(3)
        f.update(name=name, params=params, parent=index.get(parent, 0), pos=tuple(float(q) for q in np.array(at) - base), rot=STILL, scale=(1.0, 1.0, 1.0))
        F.append(f)
        index[name] = len(F)
    zone, people = 1, 2
    add('D_ZONE00', '', at=(0.0, 0.34, 0.0))
    L, R, B, N = -0.180, 0.372, -1.186, 0.802           # the sidecar's sides, stern, nose
    side = lambda x: car.polygons([[(x, 0.25, B), (x, 0.68, B), (x, 0.80, -0.46), (x, 0.62, -0.20), (x, 0.62, 0.10), (x, 0.71, 0.25), (x, 0.60, 0.69), (x, 0.36, N), (x, 0.25, 0.54)]], zone, (0.096, 0.5, -0.2))      # noqa: E731
    top = lambda P: car.polygons([[(L, y, z), (R, y, z), (R, q, w), (L, q, w)] for (z, y), (w, q) in zip(P, P[1:])], zone, (0.096, 0.45, -0.2))      # noqa: E731
    boxes = {1: ('HP600', top([(B, 0.25), (0.54, 0.25), (N, 0.36)])), 7: ('HP600', side(L)), 8: ('HP600', side(R)), 9: ('HP600', top([(B, 0.68), (-0.46, 0.80)])),
             10: ('HP600', top([(B, 0.25), (B - 0.004, 0.68)])), 11: ('HP600', top([(0.25, 0.71), (0.69, 0.60), (N, 0.36)]))}
    x0, x1, y0, y1, z0, z1 = -0.725, -0.381, 0.585, 0.885, -0.10, 0.485      # the tank
    q = [(x, y, z) for z in (z0, z1) for y in (y0, y1) for x in (x0, x1)]
    for i, k in {2: (0, 1, 5, 4), 3: (0, 4, 6, 2), 4: (1, 3, 7, 5), 5: (4, 5, 7, 6), 6: (2, 6, 7, 3)}.items():
        boxes[i] = ('HP800', car.polygons([[q[n] for n in k]], zone, (-0.553, 0.73, 0.19)))
    add('EXPL_D00', 'EXPL0,PARTID75', car.polygons(car.boxed((-0.69, 0.61, -0.07), (-0.415, 0.86, 0.45)), zone))
    for i in range(1, 12):
        add('D_ZONE%02d' % i, boxes[i][0] + ',matid12', boxes[i][1])
    add('PARTICLE', 'SID20,PFIRE93,PSMOKE78', at=(-0.46, 0.72, 0.12))
    man = lambda s, h_: car.polygons(car.boxed((s[0] - 0.27, 0.45, s[1] - 0.29), (s[0] + 0.27, h_, s[1] + 0.33)), people)      # noqa: E731
    add('SEAT00', '', man((-0.53, -0.20), 1.62))
    add('SEAT01', '', man((-0.53, -0.76), 1.76))
    add('SEAT02', '', man(beside, 1.50))
    plain = vehicle_material(a)
    h.save({'magic': b'4DS\0', 'version': 41, 'stamp': bytes(8), 'materials': [dict(plain, **shell), dict(plain, **shell)], 'frames': F, 'tail': b'\0'},
           os.path.join(a.out, 'Models', 'DM' + model + '.4ds'))


def africa(a):
    """Both motorcycles in sand: the same models with the other pictures."""
    have = os.path.join(a.mods, 'BMW_R75', 'Models')
    there = {n.lower(): os.path.join(have, n) for n in os.listdir(have)}        # (the game writes cla_bmwR75)
    for old, new in AFRICA.items():
        for c in ('', 'c'):
            m = h.load(there[(c + old + '.4ds').lower()])
            for q in m['materials']:
                q['diffuse_map'] = re.sub('(?i)(bmr75)(?=[bmlg]?[.])', r'\1D', q['diffuse_map'])
            h.save(m, os.path.join(a.out, 'Models', c + new + '.4ds'))
            if not c:
                world = dict(zip([f['name'] for f in m['frames']], vehicle_check.VehicleChecker.matrices(m['frames'])))
                seat = world['SEAT02'][1]
                damage(a, new, m['frames'], (seat[0], seat[2]))
                print(new, sorted(q['diffuse_map'] for q in m['materials']), 'beside', np.round(seat, 3))
        shutil.copyfile(there[('s' + old + '.6ds').lower()], os.path.join(a.out, 'Models', 's' + new + '.6ds'))
    shot(a, AFRICA[MODEL])


def vehicle_material(a):
    """A material without a picture."""
    m = h.load(os.path.join(a.mods, 'SdKfz_222', 'Models', 'DMla_kfz222.4ds'))
    return m['materials'][0]


def wreck(a):
    m = h.load(os.path.join(a.mods, 'BMW_R75', 'Models', 'cla_bmwR75.4ds'))
    gun = h.load(os.path.join(a.mods, 'MG34_Ground', 'Models', 'w_mg34MP.4ds'))
    arrays = np.load(os.path.join(a.out, 'work', 'wreck.npy'), allow_pickle=True)[0]
    plain = next(q for q in m['materials'] if q['diffuse_map'].lower() == 'cla_bmr75.bmp')
    numbers = {'mount': material(m, plain, 'cla_bmr75g.bmp'), 'gun': material(m, plain, 'cla_bmr75h.bmp')}
    world = dict(zip([f['name'] for f in m['frames']], vehicle_check.VehicleChecker.matrices(m['frames'])))
    telo = next(f for f in m['frames'] if f['name'] == 'telo')
    without_post(telo, world['telo'])
    for i, lod in enumerate(telo['lods']):
        if ('telo', i + 1) in arrays and len(lod['vertices']) > 32 * 4:
            added(lod, *in_frame(arrays[('telo', i + 1)], world['telo']), numbers['mount'])
    rig(m, gun, arrays, None, numbers, True)
    m = h.without_unused_materials(m)
    print('c' + MODEL)
    j.report(m)
    h.save(m, os.path.join(a.out, 'Models', 'c' + MODEL + '.4ds'))
    # the gun's own texture, burnt: dark, brown where the wood was
    im = bpy.data.images.load(os.path.join(a.mods, 'MG34_Ground', 'Maps', 'w_mg34gnd.bmp'))
    im.scale(1024, 1024)
    px = np.empty(1024 * 1024 * 4, np.float32)
    im.pixels.foreach_get(px)
    px = px.reshape(1024, 1024, 4)[:, :, :3].astype(float)
    grey = px.mean(2, keepdims=True)
    yy, xx = np.mgrid[0:1024, 0:1024] / 1024.0
    spot = bb.paint.noise(np.stack([xx, yy, 0 * xx], -1).reshape(-1, 3), 14, 3).reshape(1024, 1024, 1)
    q = (0.55 * grey + 0.012) * (np.array((1.0, 0.90, 0.80)) * (1 - spot) + np.array((1.35, 0.95, 0.68)) * spot)
    b.save_bmp(np.clip(q, 0, 1), os.path.join(a.out, 'Maps', 'cla_bmr75h.bmp'))


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--mods', required=True)
    p.add_argument('--out', required=True)
    p.add_argument('--stage', default='gun,wreck,model')
    p.add_argument('--paints', default='e,d')
    p.add_argument('--draft', action='store_true')
    p.add_argument('--repaint', action='store_true')
    a = p.parse_args(sys.argv[sys.argv.index('--') + 1:])
    a.stage, work, j.SMALLER = a.stage.split(','), os.path.join(a.out, 'work'), 1
    for d in (work, os.path.join(a.out, 'Models'), os.path.join(a.out, 'Maps')):
        os.makedirs(d, exist_ok=True)
    for which in [s for s in a.stage if s in ('gun', 'wreck')]:
        how = burnt if which == 'wreck' else painted
        if a.repaint:
            bpy.ops.wm.open_mainfile(filepath=os.path.join(os.path.abspath(work), which + '.blend'))
            o = bpy.data.objects[which]
            bpy.context.view_layer.objects.active = o
            o.select_set(True)
            bb.textures(o, json.loads(o['names']), which, a, how)
            continue
        bpy.ops.wm.read_factory_settings(use_empty=True)
        parts = j.seen_only([o for lv in ((1, 2, 3) if which == 'wreck' else (0, 1, 2, 3)) for o in bb.parts_of(a, lv, work, 'm' + which)
                             if which == 'gun' or not o['part'].startswith('telo__tray')])
        o, names = j.together(parts, which)
        for _ in range(2):
            j.layout(o, 0.0030)
        bb.laid_out(a, o, names, which)
        bb.textures(o, names, which, a, how)
    if 'model' in a.stage:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        assembled(a)
        wreck(a)
    if 'africa' in a.stage:
        africa(a)


if __name__ == '__main__':
    main()
