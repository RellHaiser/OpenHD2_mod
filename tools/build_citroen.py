"""Builds the Citroen 11 (Traction Avant) as it was from 1939 to 1945: new meshes and textures on the frames of the game's la_citroen, and its wreck.

    SCULTA_EXE=.../sculta blender -b --factory-startup -P tools/build_citroen.py -- --game MODELS --out DIR [--stage near,far,wreck,model] [--draft]

--game    the unpacked game's la_citroen.4ds (the one in Patch.dta: the game loads that)
--out     gets Models/la_citroen.4ds, cla_citroen.4ds and Maps/la_citroen11.bmp (the body), la_citroen11m.bmp (inside, wheels, mechanics),
          la_citroen11l.bmp (levels 1 to 3), cla_citroen11.bmp (the wreck)

The shape is in citroen_source.py and citroen_parts.py, the paint in citroen_paint.py; the steps are those of build_jeep.py.
The frames stay the game's, but for the two rear lamps: they sit lower and further back, where the wings of the real car end.
The hit zones and the shadow stay the game's own too.
"""
import argparse
import math
import os
import struct
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.kdtree import KDTree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_jeep as j              # noqa: E402
import build_mg34 as b              # noqa: E402
import citroen_source as shape      # noqa: E402
import hd2_4ds as h                 # noqa: E402
import paint                        # noqa: E402
import sculta                       # noqa: E402
import vehicle_check                # noqa: E402
from citroen_paint import burnt, painted      # noqa: E402

MODEL = 'la_citroen'
PANES = ('Object03', 'Object11', 'Object06', 'Object020', 'Object04', 'Object05')
GONE = ('Cylinder10', 'blinkr00', 'blinkr01')           # the mirror on the right and the front's orange lamps: not on a car of these years
GLOWS_GONE = ('BILLBOARD04', 'BILLBOARD05')
LAMPS = {'Blinkr03': (-0.640, 0.452, -2.160), 'Blinkr02': (0.640, 0.452, -2.160)}
GLASS = 1                                               # the game's own material for panes
METRES = (12.0, 26.0, 52.0, 0.0)                        # up to where each level is drawn

j.MOVING = ('WHEEL', 'SWHEEL')
j.MIDDLE = -0.100
j.ROUND = ()
j.LAYOUTS = {'WHEEL__tire': lambda o: j.round_about(o, 1), 'SWHEEL__rim': lambda o: j.round_about(o, 0, 0.190)}
j.TEXELS = {'telo__floor': 0.35, 'telo__wellR': 0.4, 'telo__wellL': 0.4, 'telo__cradle': 0.4, 'telo__arms': 0.4, 'telo__exhaust': 0.5, 'telo__silencer': 0.4,
            'Loft05__irons': 0.4, 'Loft06__irons': 0.4, 'AXIS00__shafts': 0.4, 'AXIS01__beam': 0.4, 'WHEEL__drum': 0.35, 'telo__grilleback': 0.6,
            'Mesh03__speedo': 2.6, 'Rectangle01__plate': 1.6, 'Rectangle02__plate': 1.6, 'WHEEL__disc': 1.4, 'WHEEL__tire': 1.2, 'WHEEL__rim': 1.2,
            'Mesh03__lining': 0.8, 'Mesh03__rearwall': 0.7, 'Mesh03__kick': 0.7, 'Mesh03__scuttle': 0.5, 'Plech01__floor': 0.7, 'telo__nose': 1.3,
            'telo__chevrons': 1.4, 'Object01__lens': 1.6, 'Object02__lens': 1.6, 'Mesh02__flap': 0.6, 'Mesh05__flap': 0.6, 'sed04__cushion': 0.8, 'sed04__back': 0.8}
# Sides of a skin that nothing sees: the inside of the body behind its lining, the outside of the lining
INSIDE_OUT = {'telo__skin': -1, 'Mesh03__lining': 1, 'Mesh03__kick': 1, 'Mesh03__lip': 1, **{'DOOR0%d__card' % i: 1 for i in range(4)}}
# Thin and bent parts: opened flat in one piece as far as they go (their ends)
FLAT = ('skin', 'panel', 'wing', 'lining', 'card', 'lip', 'kick', 'guard', 'floor', 'dash', 'nose', 'rearwall', 'scuttle', 'grilleback', 'cushion', 'back', 'sides')
CURVED = ('telo__skin', 'DOOR00__panel', 'DOOR01__panel', 'DOOR02__panel', 'DOOR03__panel', 'Mesh01__wing', 'Mesh02__wing', 'Mesh05__wing', 'Mesh06__wing')


def source_of(frame):
    if frame in j.WHEELS:
        return 'WHEEL', j.half_turn(j.WHEELS[frame]), None
    return frame, np.eye(3), None if frame == 'SWHEEL' else 'vehicle'


j.source_of = source_of
METAL = np.array((0.001, 0.001, 0.001))
_SKIN = {}


def direction(name):
    """A tree of the true surface's points and their normals (Blender's axes): for the body, or for a wing."""
    if name not in _SKIN:
        if name == 'body':
            G = shape.skin(1815, -2130, 260, 70)
        else:
            G = shape.net(shape.FRONT if name in ('Mesh02', 'Mesh05') else shape.REAR, 90, 60) * np.array((1 if name in ('Mesh02', 'Mesh06') else -1, 1, 1))
        N = shape.pushed(G, 1.0) - G
        turn = lambda v: np.stack((v[..., 2], -v[..., 0], v[..., 1]), -1).reshape(-1, 3)      # noqa: E731
        P, N = turn(G) * METAL, turn(N)
        t = KDTree(len(P))
        for i, p in enumerate(P):
            t.insert(p, i)
        t.balance()
        _SKIN[name] = t, N
    return _SKIN[name]


def parts_of(a, lv, folder, tag=''):
    """The parts of one level as Blender objects, x ahead, y left, z up, in metres; the moving ones beside the vehicle, the levels side by side."""
    glb = os.path.join(folder, '%s_%d.glb' % (tag or 'car', lv))
    if os.path.exists(glb):
        os.remove(glb)
    code, said = sculta.run(shape.text(lv), glb)
    if code or not os.path.exists(glb):
        raise SystemExit(said)
    bpy.ops.import_scene.gltf(filepath=glb)
    out = []
    for o in [o for o in bpy.data.objects if o.type == 'MESH' and 'part' not in o]:
        part = o.name.split('.')[0]
        frame = part.split('__')[0]
        place = o.matrix_world.copy()
        o.data = o.data.copy()
        if frame in j.MOVING:
            place = Matrix.Translation((j.AWAY * (1 + j.MOVING.index(frame)), 0, 0)) @ place
        o.data.transform(place)
        o.matrix_world = Matrix()
        o.parent = None
        o['part'], o['paint'], o['level'] = part, o.data.materials[0].name.split('.')[0], lv
        if part in INSIDE_OUT or (lv > 1 and part in CURVED):
            one_side(o, INSIDE_OUT.get(part, -1))
        if part.split('__')[1] in FLAT:
            opened(o)
        o.data.transform(Matrix.Translation((0, j.AWAY * lv, 0)))
        out.append(o)
    return out


def one_side(o, which):
    """Takes away the faces that look inwards (-1) or outwards (1)."""
    import bmesh
    tree, N = direction(o['part'].split('__')[0] if o['part'].endswith('wing') else 'body')
    bm = bmesh.new()
    bm.from_mesh(o.data)
    # (near by the scuttle's inside stays: it is seen between dashboard and windscreen)
    gone = [f for f in bm.faces if which * f.normal.dot(Vector(N[tree.find(f.calc_center_median())[1]])) > 0.6
            and not (which < 0 and o['level'] == 0 and 0.38 < f.calc_center_median().x < 0.66)]
    bmesh.ops.delete(bm, geom=gone, context='FACES')
    bm.to_mesh(o.data)
    bm.free()


def opened(o):
    """A layout with as few cuts as the shape allows: only along sharp edges, which are cut in the light anyway."""
    import bmesh
    me = o.data
    bm = bmesh.new()
    bm.from_mesh(me)
    cut = o['part'].split('__')[1] in ('skin', 'panel', 'lining', 'card', 'lip')
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=(0.005, 0.008, 0.012, 0.016)[o['level']] if cut else 2e-5)      # the cuts' slivers
    for e in bm.edges:
        e.seam = len(e.link_faces) != 2 or e.calc_face_angle(0) > math.radians(42)
    bm.to_mesh(me)
    bm.free()
    for x in bpy.context.selected_objects:
        x.select_set(False)
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.unwrap(method='ANGLE_BASED', margin=0.002)
    bpy.ops.object.mode_set(mode='OBJECT')


def true_normals(o, names):
    """The panels cut out of one skin get the skin's own normals: the cuts leave no trace in the light."""
    me = o.data
    part = [v.value for v in me.attributes['part'].data]
    N = [Vector(c.vector) for c in me.corner_normals]
    for p in me.polygons:
        name, _, lv = names[part[p.index]]
        if name not in CURVED:
            continue
        tree, D = direction(name.split('__')[0] if name.endswith('wing') else 'body')
        away = Vector((0, j.AWAY * lv, 0))
        for l in p.loop_indices:
            q = me.vertices[me.loops[l].vertex_index].co - away
            d = Vector(D[tree.find(q)[1]])
            k = d.dot(p.normal)
            if abs(k) > 0.72:
                N[l] = d if k > 0 else -d
    me.normals_split_custom_set(N)


def edges_in_the_light(o):
    """The convex edges where the light breaks, as two arrays of points in the game's axes: paint wears there, not along the skin's smooth cuts."""
    me = o.data
    at = {}
    for p in me.polygons:
        for l in p.loop_indices:
            at.setdefault(me.loops[l].edge_index, []).append((p.index, l))
    A = []
    for e, q in at.items():
        if len(q) != 2:
            continue
        (p0, l0), (p1, l1) = q
        first, many = me.polygons[p1].loop_start, me.polygons[p1].loop_total
        l1 = first + (l1 - first + 1) % many                               # the neighbour runs the other way: its corner at the same point
        if me.loops[l0].vertex_index != me.loops[l1].vertex_index:
            continue
        a, b_ = Vector(me.corner_normals[l0].vector), Vector(me.corner_normals[l1].vector)
        if a.dot(b_) > 0.8 or (me.polygons[p1].center - me.polygons[p0].center).dot(me.polygons[p0].normal) > 0:
            continue
        v = [me.vertices[i].co for i in me.edges[e].vertices]
        A.append((tuple(v[0]), tuple(v[1])))
    A = np.array(A)
    turn = lambda v: np.stack((-v[..., 1], v[..., 2], v[..., 0]), -1)      # noqa: E731
    return turn(A[:, 0]), turn(A[:, 1])


j.sharp_edges = edges_in_the_light


def pane(o, place):
    """A window's mesh in the file's form, with the game's glass laid flat over it."""
    me = o.data
    me.calc_loop_triangles()
    P = np.array([v.co for v in me.vertices])
    P = np.stack((-P[:, 1], P[:, 2], P[:, 0]), 1)
    lo, hi = P.min(0), P.max(0)
    u = 2 if hi[2] - lo[2] > hi[0] - lo[0] else 0
    V, F = [], []
    for t in me.loop_triangles:
        n = np.array((-t.normal[1], t.normal[2], t.normal[0]))
        if abs(n[1]) > 0.97 or abs(n[0 if u == 2 else 2]) < 0.2:          # not the narrow edges
            continue
        k = len(V)
        for i in t.vertices:
            p = P[i]
            V.append((*p, *n, (p[u] - lo[u]) / (hi[u] - lo[u]), 1 - (p[1] - lo[1]) / (hi[1] - lo[1])))
        F.append((k + 2, k + 1, k))
    V, at = np.unique(np.round(V, 5), axis=0, return_inverse=True)
    v, q = j.packed(V, at.reshape(-1)[np.array(F)], place=place)
    return [{'distance': 0.0, 'unk': 0, 'vertices': v, 'groups': [{'faces': q, 'material': GLASS}]}]


def buckled(o):
    """What the fire leaves: sheets that have warped, the roof sunk in. One field of movement for all, so that the car stays in one piece."""
    if o['part'].split('__')[0] in j.MOVING:
        return
    side = j.AWAY * o['level']
    P = np.array([v.co for v in o.data.vertices])
    P[:, 1] -= side
    up = np.clip((P[:, 2] - 0.35) / 0.4, 0, 1)
    d = np.stack([paint.noise(P, 3.2, 30 + i) - 0.5 for i in range(3)], 1) * 0.10 + np.stack([paint.noise(P, 9, 40 + i) - 0.5 for i in range(3)], 1) * 0.035
    P += d * up[:, None]
    roof = np.clip((P[:, 2] - 1.22) / 0.15, 0, 1) * np.exp(-((P[:, 0] + 0.45) / 0.55) ** 2 - (P[:, 1] / 0.42) ** 2)
    P[:, 2] -= 0.085 * roof
    hood = np.clip((P[:, 2] - 0.86) / 0.1, 0, 1) * np.exp(-((P[:, 0] - 1.15) / 0.35) ** 2 - (P[:, 1] / 0.25) ** 2)
    P[:, 2] += 0.030 * hood
    P[:, 1] += side
    o.data.vertices.foreach_set('co', P.ravel())


def close_all(model, names):
    """Frames whose mesh is gone keep a point of a mesh: they stay in the file as the game knows them."""
    for f in model['frames']:
        if f['name'] in names:
            f['lods'] = [j.tiny(1)]


def wreck(a, donor, world, material, work):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    lost = ('lens', 'flap', 'bead', 'glass', 'pane', 'ring', 'knob')
    parts = [o for lv in (1, 2, 3) for o in parts_of(a, lv, work, 'w')]
    left = [o for o in parts if o['part'].split('__')[1] not in lost]
    for o in left:
        buckled(o)
    o, names = j.together(j.seen_only(left), 'wreck')
    j.layout(o, 0.0022)
    arr = j.arrays(o, names)
    j.texture(o, names, j.BURNT, a, burnt)
    model = j.assembled(donor, [(arr, material)], world, (0, 18.0, 38.0, 0.0), PANES + GONE, 1.0)
    for f in model['frames']:
        if f['name'] in PANES + GONE:                   # each with a material of its own: a pane that cracks changes its material's texture
            model['materials'].append(dict(model['materials'][material - 1]))
            f['lods'] = [j.tiny(len(model['materials']))]
    model = j.meshes_only(h.without_unused_materials(model))
    j.report(model)
    h.save(model, os.path.join(a.out, 'Models', 'c' + MODEL + '.4ds'))


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--game', required=True)
    p.add_argument('--out', required=True)
    p.add_argument('--stage', default='near,far,wreck,model', help='the first three can run at the same time')
    p.add_argument('--draft', action='store_true', help='textures of half the size')
    a = p.parse_args(sys.argv[sys.argv.index('--') + 1:])
    a.stage = a.stage.split(',')
    a.jeep = j.Jeep(MODEL, 'citroen11', None, (), PANES, (), None, (None,) * 4)
    if a.draft:
        j.SIZES.update({k: v // 2 for k, v in j.SIZES.items()})
    work = os.path.join(a.out, 'work')
    for d in (work, os.path.join(a.out, 'Models'), os.path.join(a.out, 'Maps')):
        os.makedirs(d, exist_ok=True)
    donor = h.load(os.path.join(a.game, MODEL + '.4ds'))
    world = vehicle_check.VehicleChecker.matrices(donor['frames'])
    for i, f in enumerate(donor['frames']):
        if f['name'] in LAMPS:                          # (the wing they hang on is not turned)
            f['pos'] = tuple(float(q + new - old) for q, new, old in zip(f['pos'], LAMPS[f['name']], world[i][1]))
    world = vehicle_check.VehicleChecker.matrices(donor['frames'])
    plain = donor['materials'][8]
    n = len(donor['materials'])
    donor['materials'] += [b.textured(plain, a.jeep.maps[x]) for x in (j.BODY, j.MECH, j.FAR, j.BURNT)]

    if 'near' in a.stage:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        parts = parts_of(a, 0, work)
        index = {f['name']: i for i, f in enumerate(donor['frames'])}
        panes = {o['part'].split('__')[0]: pane(o, world[index[o['part'].split('__')[0]]]) for o in parts if o['paint'] == 'Glass'}
        for o in [o for o in parts if o['paint'] == 'Glass']:
            parts.remove(o)
            bpy.data.objects.remove(o)
        parts = j.seen_only(parts)
        is_body = lambda o: o['paint'] == 'Paint'                             # noqa: E731
        sets = []
        for name, some, tex in (('body', [o for o in parts if is_body(o)], j.BODY), ('mech', [o for o in parts if not is_body(o)], j.MECH)):
            o, names = j.together(some, name)
            true_normals(o, names)
            j.layout(o, 0.0016)
            sets.append((o, names, tex))
        np.save(os.path.join(work, 'near.npy'), [j.arrays(o, names) for o, names, _ in sets], allow_pickle=True)
        np.save(os.path.join(work, 'panes.npy'), [panes], allow_pickle=True)
        for o, names, tex in sets:
            j.texture(o, names, tex, a, painted)
    if 'far' in a.stage:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        far, names = j.together(j.seen_only([o for lv in (1, 2, 3) for o in parts_of(a, lv, work, 'f')]), 'far')
        true_normals(far, names)
        j.layout(far, 0.0022)
        np.save(os.path.join(work, 'far.npy'), [j.arrays(far, names)], allow_pickle=True)
        j.texture(far, names, j.FAR, a, painted)
    if 'wreck' in a.stage:
        wreck(a, donor, world, n + 4, work)
    if 'model' in a.stage:
        near, far, panes = (np.load(os.path.join(work, x + '.npy'), allow_pickle=True) for x in ('near', 'far', 'panes'))
        model = j.assembled(donor, [(near[0], n + 1), (near[1], n + 2), (far[0], n + 3)], world, METRES, PANES + GONE, 1.0)
        for f in model['frames']:
            if f['name'] in panes[0]:
                f['lods'] = panes[0][f['name']]
            elif f['name'] in GONE + GLOWS_GONE:
                f['lods'] = [j.tiny(GLASS)]
        model = h.without_unused_materials(model)
        j.report(model)
        h.save(model, os.path.join(a.out, 'Models', MODEL + '.4ds'))


if __name__ == '__main__':
    main()
