"""Builds the game's motorcycle: a new BMW R 75 with sidecar on the frames of la_BmwR75, its wreck and its shadow, and the pictures of the same one in sand.

    SCULTA_EXE=.../sculta blender -b --factory-startup -P tools/build_bmw.py -- --game MODELS --out DIR [--stage body,mech,far,wreck,model] [--paints e,d] [--draft]

--game    the game's la_BmwR75.4ds, the newest (it is in Patch.dta: the older one stands 5 cm higher)
--out     gets Models/la_BmwR75.4ds, cla_bmwR75.4ds, sla_BmwR75.6ds and Maps/: la_bmr75b.bmp (tank, sidecar, mudguards, boxes), la_bmr75m.bmp (engine, frame, wheels, seats),
          la_bmr75l.bmp (levels 1 to 3), cla_bmr75.bmp (the wreck); _normal.dds and _specular.dds for b and m. la_bmr75db.bmp and so on are the same in sand
--paints  e (grey), d (sand). The models in sand are made by build_bmw_mg34.py, which has the hit zones

The shape is in bmw_source.py and bmw_parts.py, the paint in bmw_paint.py; the steps are those of build_jeep.py. All stages but the last can run at once.
The frames stay the game's but for the lamp's light, the exhaust's smoke and the fork's two struts, which are the rubber gaiters here: the game stretches them between
their place on the handlebar and the wheel (C_Vehicle::UpdateStruts). The hit zones stay the game's own.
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
import bmw_source as shape          # noqa: E402
import paint                        # noqa: E402
import surface_maps                 # noqa: E402
import sculta                       # noqa: E402
import surf                         # noqa: E402
import vehicle_check                # noqa: E402
from bmw_paint import LOOKS, burnt, painted      # noqa: E402

MODEL, WRECK = 'la_BmwR75', 'cla_bmwR75'
CALLED = {'Spodni Tlumic': 'Tlumic', 'AXISL0a': 'GAITER', 'AXISL0b': 'GAITER', 'Rectangle29': 'SPARE'}
WITH_THE_WHEEL = ('Spodni Tlumic', 'Box04', 'Cylinder07')       # go up and down with the front wheel
BX, CX = shape.BX / 1e3, shape.CX / 1e3
POINTS = {'LIGHTRE00': (BX, 0.884, 0.852), 'EXHAUST00': (BX + 0.154, 0.446, -0.955), 'EXHAUST01': (BX + 0.150, 0.450, -0.950)}
METRES = (11.0, 24.0, 48.0, 0.0)                        # up to where each level is drawn
SETS = {'body': 'la_bmr75b.bmp', 'mech': 'la_bmr75m.bmp', 'far': 'la_bmr75l.bmp'}
MAPS = dict(SETS, wreck='cla_bmr75.bmp')
SIZES = {'body': 2048, 'mech': 2048, 'far': 2048, 'wreck': 1024}
BRIGHT = {'e': {'body': 0.175, 'mech': 0.175, 'far': 0.170, 'wreck': 0.085}, 'd': {'body': 0.255, 'mech': 0.215, 'far': 0.225, 'wreck': 0.090}}
SURFACES = ['body', 'mech']                             # these get a normal and a specular map, the second of half the size

j.AWAY = 10.0
j.MOVING = ('WHEEL', 'GAITER')                          # these stand apart: they throw no shade on the rest
j.WHEELS = {'WHL00': 0, 'WHL01': 0, 'WHR01': 180}
j.ROUND = ('WHEEL__blocks', 'WHEEL__spokes', 'telo__rivets', 'Loft08__bolts', 'Loft09__bolts', 'Box09__bolts', 'Mesh01__springs')
j.MIDDLE = 0.0
j.MARGIN = 'SCALED'
LIE = np.array((0, 0.974, -0.226)) / np.hypot(0.974, 0.226)
SPARE = (shape.CX / 1e3, 0.796, -0.872)


def ribbed(o):
    """The gaiter: unrolled about its axis, along the way over its folds."""
    me = o.data
    uv = (me.uv_layers.active or me.uv_layers.new(name='UVMap')).data
    for p in me.polygons:
        c = p.center
        mid = math.atan2(c[1], c[2])
        for l in p.loop_indices:
            v = me.vertices[me.loops[l].vertex_index].co
            t = mid + (math.atan2(v[1], v[2]) - mid + math.pi) % (2 * math.pi) - math.pi
            uv[l].uv = (t * 0.034, v[0] * 1.6)


def boxed(o):
    """The tank: each face from the side that it looks to most; a round body flattened in one piece would squeeze its flanks to nothing."""
    me = o.data
    uv = (me.uv_layers.active or me.uv_layers.new(name='UVMap')).data
    for p in me.polygons:
        n = p.normal
        axis = max(range(3), key=lambda i: abs(n[i]) * (0.75, 1.0, 0.9)[i])      # (rather its flanks than its ends)
        side = 1 if n[axis] > 0 else -1
        e, f = [i for i in range(3) if i != axis]
        for l in p.loop_indices:
            v = me.vertices[me.loops[l].vertex_index].co
            uv[l].uv = (side * v[e] + 3 * axis + (1.5 if side > 0 else 0), v[f] - j.AWAY * o['level'] * (f == 1))


PRESSED = {1: 'Box09__finsL Box09__finsR telo__rivets Mesh01__springs', 0: 'Box09__bolts Loft08__bolts Loft09__bolts', 2: 'telo__slats'}
j.LAYOUTS = {'GAITER__gaiter': ribbed, 'Line01__tank': boxed, 'WHEEL__tyre': lambda o: j.round_about(o, 1), 'WHEEL__rim': lambda o: j.round_about(o, 1),
             **{p: opel.pressed(k) for k, q in PRESSED.items() for p in q.split()}}
opel.BACKED = ()
j.TEXELS = {'Svetlo00__dial': 3.0, 'Cylinder07__plate': 1.6, 'Loft08__plate': 1.6, 'Line01__badge': 2.6, 'Line01__tank': 1.1, 'WHEEL__tyre': 1.0, 'WHEEL__rim': 1.0, 'WHEEL__blocks': 0.8, 'WHEEL__spokes': 1.0,
            'Mesh01__springs': 0.7, 'Mesh01__pan': 0.4, 'Torus01__pan': 0.4, 'telo__rivets': 0.6, 'Box09__bolts': 0.7, 'Loft08__bolts': 0.7, 'Loft09__bolts': 0.7,
            **{'telo__' + q: 0.5 for q in 'floor seatbox bulkhead liningL liningR deck cowlback'.split()}, 'Box09__sump': 0.6, 'Box09__fins': 0.5, 'Loft10__join': 0.7}
FLAT = ('wing', 'nose', 'stern', 'sideL', 'sideR', 'liningL', 'liningR')
WRECKED = ('lens', 'glass', 'saddle', 'cushion', 'back', 'cradle', 'rivets', 'knee', 'gripL', 'gripR', 'cableL', 'cableR', 'loop', 'taillens', 'lamplens', 'airL', 'airR', 'ringL', 'ringR',
           'handle', 'pegs', 'badge', 'sparebolt')


def source_of(frame):
    if frame in j.WHEELS:
        return 'WHEEL', j.half_turn(j.WHEELS[frame]), None
    if frame == 'Rectangle29':                          # lies on the boot, its outside up
        ahead = np.array((0, -LIE[2], LIE[1]))
        return 'SPARE', np.array((-LIE, ahead, np.cross(-LIE, ahead))), SPARE
    if CALLED.get(frame) == 'GAITER':
        return 'GAITER', np.eye(3), None
    return CALLED.get(frame, frame), np.eye(3), 'vehicle'


j.source_of = source_of


def mesh_of(name, V, F, UV, material):
    me = bpy.data.meshes.new(name)
    me.from_pydata(V, [], F)
    layer = me.uv_layers.new(name='UVMap')
    for l, q in zip(me.loops, UV):
        layer.data[l.index].uv = q
    me.materials.append(bpy.data.materials.new(material))
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    return o


def blocks():
    """The tread's blocks, four rows staggered, eight points each (Blender's axes: the wheel turns about y, its outside is at +y)."""
    V, F, UV = [], [], []
    count = 32
    for row, (inner, outer) in enumerate(((0.0335, 0.0560), (0.0040, 0.0290), (-0.0290, -0.0040), (-0.0560, -0.0335))):
        for i in range(count):
            t = 2 * math.pi * (i + (0.0, 0.5, 0.0, 0.5)[row] + (0.25 if row in (1, 2) else 0)) / count
            u, v = np.array((math.cos(t), math.sin(t))), np.array((-math.sin(t), math.cos(t)))
            k = len(V)
            half = 0.0245 if row in (1, 2) else 0.0225
            for foot in (1, 0):
                for w, e in ((inner, -1), (inner, 1), (outer, 1), (outer, -1)):
                    edge = abs(w) > 0.05
                    r = (0.296 if edge else 0.316) if foot else (0.329 if edge else 0.336)      # the feet stand in the tyre's round shoulder
                    mid = (inner + outer) / 2
                    z, y = u * r + v * e * half * (1.10 if foot else 0.94)
                    V.append((z, mid + (w - mid) * (1.10 if foot else 0.94), y))
            quads = [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
            m = np.array(V[k:k + 8])
            c = m.mean(0)
            flat = {q: ((-1, 1)[q % 4 in (1, 2)] * half * (1.45 if q < 4 else 1), (-1, 1)[q % 4 > 1] * 0.0125 * (1.9 if q < 4 else 1)) for q in range(8)}
            for q in quads:
                P = m[list(q)]
                normal = np.cross(P[1] - P[0], P[2] - P[0])
                if normal @ (P.mean(0) - c) < 0:
                    q = q[::-1]
                F.append(tuple(k + a for a in q))
                UV += [flat[a] for a in q]
    return mesh_of('WHEEL__blocks', V, F, UV, 'Rubber')


def spokes(lv):
    """Thin three-sided rods from the hub's flanges to the rim, crossing each other."""
    n, thick = ((40, 0.0026), (24, 0.0036), (14, 0.0052), (8, 0.0085))[lv]
    V, F, UV = [], [], []
    for i in range(n):
        t = 2 * math.pi * i / n
        left = i % 2 == 0                                   # (the outside, at +y)
        way = (1 if i % 4 < 2 else -1) * (0.55 if left else 0.20)
        r0, y0 = (0.044, 0.043) if left else (0.106, -0.028)
        a = np.array((r0 * math.cos(t + way), y0, r0 * math.sin(t + way)))
        c = np.array((0.198 * math.cos(t), 0.007 if left else -0.007, 0.198 * math.sin(t)))
        d = (c - a) / np.linalg.norm(c - a)
        e1 = np.cross(d, (0, 1, 0))
        e1 /= np.linalg.norm(e1)
        e2 = np.cross(d, e1)
        k = len(V)
        for end in (a, c):
            V += [tuple(end + thick * (math.cos(q) * e1 + math.sin(q) * e2)) for q in (0.0, 2.0944, 4.18879)]
        long_, w = np.linalg.norm(c - a), thick * 1.732
        for s in range(3):
            q = (k + s, k + (s + 1) % 3, k + 3 + (s + 1) % 3, k + 3 + s)
            uv = ((0, s * w), (0, s * w + w), (long_, s * w + w), (long_, s * w))
            P = np.array([V[x] for x in q])
            if np.cross(P[1] - P[0], P[2] - P[0]) @ (P.mean(0) - (a + c) / 2) < 0:
                q, uv = q[::-1], uv[::-1]
            F.append(q)
            UV += uv
    return mesh_of('WHEEL__spokes', V, F, UV, 'Paint')


def parts_of(a, lv, folder, tag=''):
    """The parts of one level as Blender objects, x ahead, y left, z up, in metres; the moving ones beside the vehicle, the levels side by side."""
    glb = os.path.join(folder, '%s_%d.glb' % (tag or 'bmw', lv))
    if os.path.exists(glb):
        os.remove(glb)
    code, said = sculta.run(shape.text(lv), glb)
    if code or not os.path.exists(glb):
        raise SystemExit(said)
    bpy.ops.import_scene.gltf(filepath=glb)
    if lv == 0:
        blocks()
    spokes(lv)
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


def picture(which, coat):
    """The name of a stage's picture: la_bmr75b.bmp, in sand la_bmr75db.bmp."""
    return MAPS[which].replace('bmr75', 'bmr75' + coat.replace('e', ''))


def textures(o, names, which, a, how):
    """build_jeep's texture() for vehicle, levels and moving parts that stand apart."""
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
    noise = surf.par(paint.noise)
    noise = opel.kept(noise) if more == 1 else noise     # (at twice the size it would take 8 GB)
    known = surface_maps.frames(o, size) if which in SURFACES else None
    for coat in a.paints.split(','):
        name, keep = picture(which, coat), {} if known else None
        colour = how(p, nrm[used].astype(float), ids[used], names, ao, d.astype(float), noise, j.letters, LOOKS[coat], *(() if keep is None else (keep,)))
        px = np.zeros((size, size, 3))
        px[used] = np.clip(colour / 255, 0, 1)
        have = used
        if more > 1:
            k = size // more
            weight = used.reshape(k, more, k, more).sum((1, 3))
            px, have = px.reshape(k, more, k, more, 3).sum((1, 3)) / np.maximum(weight, 1)[..., None], weight > 0
        px = j.finish(px, have, have, name, BRIGHT[coat][which])
        b.save_bmp(px, os.path.join(a.out, 'Maps', name))
        if keep:
            j.surface(o, used, keep, os.path.join(a.out, 'Maps', name[:-4]), known)


def buckled(o):
    """What the fire leaves: sheets that have warped, the handlebar and the saddles' springs sunk."""
    frame = o['part'].split('__')[0]
    if frame in ('WHEEL', 'GAITER', 'Tlumic', 'Box04'):
        return
    side = j.AWAY * o['level']
    P = np.array([v.co for v in o.data.vertices])
    P -= (0, side, 0)
    much = 0.045 if frame in ('Loft04', 'Box09', 'Mesh02', 'Cylinder13', 'Box06', 'SWHEEL', 'Svetlo00') else 0.10
    up = np.clip((P[:, 2] - 0.25) / 0.3, 0, 1)
    d = np.stack([paint.noise(P, 3.2, 30 + i) - 0.5 for i in range(3)], 1) * much + np.stack([paint.noise(P, 9, 40 + i) - 0.5 for i in range(3)], 1) * much * 0.35
    P += d * up[:, None] + (0, side, 0)
    o.data.vertices.foreach_set('co', P.ravel())


def whole_tyre(V, F, n=44):
    """Gives the near tyre back what `seen_only` took from it between the blocks, where one can look in after all: each gap gets the piece that lies there elsewhere on the same ring."""
    r, t = np.hypot(V[:, 1], V[:, 2]) * 1e3, np.arctan2(V[:, 2], V[:, 1])
    rings = [(262, -59), (292, -58), (312, -52), (321, -40), (323, -20), (323, 0), (323, 20), (321, 40), (312, 52), (292, 58), (262, 59)]
    on = np.full(len(V), -9)
    for i, (radius, x) in enumerate(rings):
        on[(np.abs(r - radius) < 0.3) & (np.abs(np.abs(V[:, 0]) * 1e3 - abs(x)) < 0.3) & ((V[:, 0] * x > 0) | (x == 0))] = i
    step, at = 2 * np.pi / n, on[F]
    strip = np.where(np.ptp(at, 1) == 1, at.min(1), -9)
    first = t[F[:, 0]]
    mid = first + ((t[F] - first[:, None] + np.pi) % (2 * np.pi) - np.pi).mean(1)
    place = np.floor(mid / step).astype(int) % n
    gone, more, points = [], [], [V]
    count = len(V)
    for i in range(len(rings) - 1):
        have = {k: np.flatnonzero((strip == i) & (place == k)) for k in range(n)}
        for k in [k for k in have if len(have[k]) < 2]:
            like = min((q for q in have if len(have[q]) == 2), key=lambda q: min((q - k) % n, (k - q) % n))
            turn = (k - like) * step
            c, s_ = math.cos(turn), math.sin(turn)
            W = V[F[have[like]].ravel()].copy()
            for a in (1, 4):                                    # place and normal
                W[:, a], W[:, a + 1] = c * W[:, a] - s_ * W[:, a + 1], s_ * W[:, a] + c * W[:, a + 1]
            gone += list(have[k])
            points.append(W)
            more.append(np.arange(6).reshape(2, 3) + count)
            count += 6
    if more:
        print('  tyre: %d gaps closed' % len(more))
        V, F = np.concatenate(points), np.concatenate([np.delete(F, gone, 0)] + more)
    return V, F


def lined(V, F):
    """The sidecar's nose and sides before the cowl with an inner side everywhere: `seen_only` had taken pieces of it that one does see, from behind down into the footwell. They get the
    picture of the nearest piece that is there."""
    P, n = V[F][:, :, :3], V[F][:, :, 3:6].mean(1)
    mid = P.mean(1)
    half = np.array([shape.half(z * 1e3) for z in P[:, :, 2].ravel()], float).reshape(-1, 3) / 1e3
    beside = np.abs(P[:, :, 0] - CX)
    side = (np.abs(beside - half) < 0.004).all(1) & (np.abs(n[:, 0]) > 0.8)
    profile = np.array(shape.NOSE, float) / 1e3
    a, way = profile[:-1], np.diff(profile, axis=0)
    q = P[:, :, [2, 1]].reshape(-1, 1, 2) - a
    t = np.clip((q * way).sum(2) / (way ** 2).sum(1), 0, 1)
    off = np.linalg.norm(q - t[..., None] * way, axis=2).min(1).reshape(-1, 3)
    nose = (off < 0.026).all(1) & (beside < half + 0.004).all(1) & (np.abs(n[:, 0]) < 0.6)
    out = np.stack((mid[:, 0] - CX, mid[:, 1] - 0.47, mid[:, 2] - 0.35), 1)
    faces_out = np.where(side, n[:, 0] * out[:, 0], (n[:, 1:] * out[:, 1:]).sum(1)) > 0
    sheet = (side | nose) & (P[:, :, 2].min(1) > shape.COWL / 1e3 - 0.002)
    key = [tuple(sorted(map(tuple, t_.round(3)))) for t_ in P]
    inner = np.flatnonzero(sheet & ~faces_out)
    have = {key[i] for i in inner}
    more, points = [], [V]
    for i in np.flatnonzero(sheet & faces_out):
        if key[i] in have or not len(inner):
            continue
        like = inner[np.linalg.norm(mid[inner] - mid[i], axis=1).argmin()]
        W = V[F[i][::-1]].copy()
        W[:, 3:6] *= -1
        W[:, 6:8] = V[F[like]][:, 6:8]
        more.append(len(V) + 3 * len(more) + np.arange(3))
        points.append(W)
    print('  sidecar: %d pieces lined, %d were' % (len(more), len(inner)))
    return np.concatenate(points), np.concatenate((F, np.array(more, F.dtype).reshape(-1, 3)))


def for_frames(arrays):
    """The arrays under the names that source_of() asks for: the spare is a wheel too, the gaiter as long as the game wants its struts (1 m)."""
    out = {}
    for (frame, lv), (V, F) in arrays.items():
        if frame == 'WHEEL':
            V, F = whole_tyre(np.array(V), np.array(F)) if lv == 0 else (V, F)
            out[('SPARE', lv)] = (V, F)
        if frame == 'telo' and lv < 2:
            V, F = lined(np.array(V), np.array(F))
        if frame == 'GAITER':
            V = V.copy()
            V[:, 2] *= 1000 / (shape.COVER - shape.SLIDER)
        out[(frame, lv)] = (V, F)
    return out


def donor_of(a):
    donor = h.load(os.path.join(a.game, MODEL + '.4ds'))
    frames = donor['frames']
    index = {f['name']: i for i, f in enumerate(frames)}
    find = vehicle_check.VehicleChecker.matrices

    def put(name, place):
        world = find(frames)
        axes, at = world[frames[index[name]]['parent'] - 1]
        frames[index[name]]['pos'] = tuple(float(q) for q in (np.array(place) - np.array(at)) @ np.linalg.inv(np.array(axes)))
    for name, place in POINTS.items():
        put(name, place)
    squeezed = shape.COVER - shape.SLIDER - shape.REST['front']         # with the wheel pushed up, as the file has it
    for name, s in (('AXISL0b', -1), ('AXISL0a', 1)):
        put(name, shape.fork(shape.COVER, s * shape.LEG) / 1e3)
        frames[index[name]]['scale'] = (1.0, 1.0, squeezed / 1e3)
        frames[index[name]]['params'] = '[%.1f 0 %.1f]' % (s * shape.LEG / 10, -shape.SLIDER / 10)
    world = find(frames)
    for name in WITH_THE_WHEEL:                         # the source has them where the wheel is at rest
        axes, at = world[index[name]]
        world[index[name]] = (axes, tuple(np.array(at) - shape.UP * shape.REST['front'] / 1e3))
    return donor, world


def assembled(a):
    donor, world = donor_of(a)
    n, plain = len(donor['materials']), opel.solid(donor)
    donor['materials'] += [b.textured(plain, m) for m in SETS.values()]
    work = os.path.join(a.out, 'work')
    sets = [(for_frames(np.load(os.path.join(work, s + '.npy'), allow_pickle=True)[0]), n + 1 + i) for i, s in enumerate(SETS)]
    m = h.without_unused_materials(j.assembled(donor, sets, world, METRES, (), 1.0))
    print(MODEL)
    j.report(m)
    h.save(m, os.path.join(a.out, 'Models', MODEL + '.4ds'))
    # What throws the shadow: the second farthest level, each mesh under the name of the frame it follows. (The game draws the shadow from its outline.)
    parts = [dict(f, lods=[[l for l in f['lods'] if len(l['vertices']) > 32 * 4][-1]]) for f in m['frames']
             if f.get('lods') and not f['name'].startswith('BILLBOARD') and any(len(l['vertices']) > 32 * 4 for l in f['lods'])]
    data = build_shadows.convert(dict(m, frames=parts))
    with open(os.path.join(a.out, 'Models', 's' + MODEL + '.6ds'), 'wb') as f:
        f.write(data)
    print('  shadow: %d parts, %d vertices, %d bytes' % (len(parts), sum(len(f['lods'][0]['vertices']) // 32 for f in parts), len(data)))


def wreck(a):
    donor, world = donor_of(a)
    donor['materials'].append(b.textured(opel.solid(donor), MAPS['wreck']))
    material = len(donor['materials'])
    mine = for_frames(np.load(os.path.join(a.out, 'work', 'wreck.npy'), allow_pickle=True)[0])
    have = {k[0] for k in mine}
    gone = [f['name'] for f in donor['frames'] if f.get('lods') and source_of(f['name'])[0] not in have and not f['name'].startswith('BILLBOARD')]
    m = j.assembled(donor, [(mine, material)], world, (0, 20.0, 45.0, 0.0), tuple(gone), 1.0)
    for f in m['frames']:
        if f['name'] in gone:
            f['lods'] = [j.tiny(material)]
    m = h.without_unused_materials(j.meshes_only(m))
    print(WRECK, 'gone:', gone)
    j.report(m)
    h.save(m, os.path.join(a.out, 'Models', WRECK + '.4ds'))


def group_of(o):
    return 'body' if o['paint'] in ('Paint', 'Plate') and o['part'].split('__')[0] in ('telo', 'Line01', 'Rectangle15', 'Loft08', 'Loft09', 'Cylinder07', 'Loft01', 'Svetlo00', 'SWHEEL') else 'mech'


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--game', required=True)
    p.add_argument('--out', required=True)
    p.add_argument('--stage', default='body,mech,far,wreck,model')
    p.add_argument('--paints', default='e,d')
    p.add_argument('--draft', action='store_true', help='textures of half the size, less tightly packed')
    p.add_argument('--repaint', action='store_true', help='only paint again what an earlier run has laid out')
    a = p.parse_args(sys.argv[sys.argv.index('--') + 1:])
    a.stage, j.SMALLER = a.stage.split(','), 1
    work = os.path.join(a.out, 'work')
    for d in (work, os.path.join(a.out, 'Models'), os.path.join(a.out, 'Maps')):
        os.makedirs(d, exist_ok=True)
    if a.draft:
        j.PACK = 'AABB'

    for which in [s for s in a.stage if s in SIZES]:
        how = burnt if which == 'wreck' else painted
        if a.repaint:
            bpy.ops.wm.open_mainfile(filepath=os.path.join(os.path.abspath(work), which + '.blend'))
            o = bpy.data.objects[which]
            for x in bpy.context.selected_objects:
                x.select_set(False)
            o.select_set(True)
            bpy.context.view_layer.objects.active = o
            textures(o, json.loads(o['names']), which, a, how)
            continue
        bpy.ops.wm.read_factory_settings(use_empty=True)
        if which in ('body', 'mech'):                       # the other's parts stay for the shade they throw
            parts = [o for o in j.seen_only(parts_of(a, 0, work, 'n' + which)) if group_of(o) == which]
        else:
            parts = [o for lv in (1, 2, 3) for o in parts_of(a, lv, work, which[0])]
            if which == 'wreck':
                parts = [o for o in parts if o['part'].split('__')[1] not in WRECKED]
                for o in parts:
                    buckled(o)
            parts = j.seen_only(parts)
        o, names = j.together(parts, which)
        for _ in range(2):                                  # the first packing leaves thousands of small pieces far apart, the second one closes the gaps
            j.layout(o, 0.0022 if which == 'wreck' else 0.0016)
        laid_out(a, o, names, which)
        textures(o, names, which, a, how)
    if 'model' in a.stage:
        assembled(a)
        wreck(a)


if __name__ == '__main__':
    main()
