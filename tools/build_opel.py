"""Builds the game's seven Opel Blitz: one new lorry on the frames of la_opelE, la_opelAfK, la_opelAfK_duo, la_opelAf, la_opelWin, la_opelWDuo and la_opelFAf, and
their wrecks. The gun of the last one is our Flak 38 (mods/Flak38), which gun() puts on the lorry.

    SCULTA_EXE=.../sculta blender -b --factory-startup -P tools/build_opel.py -- --game MODELS --out DIR [--stage body,bed,mech,far,wreck,model] [--draft]
        [--flak MODELS_OF_FLAK38]

--game    the game's la_opel*.4ds, the newest of each (some are in Patch.dta, the _duo's in SabreSquadron.dta)
--out     gets Models/la_opel*.4ds, cla_opel*.4ds and Maps/: la_opel36?b.bmp (cab, bonnet, wings), ?c (bed and canvas), ?m (inside, wheels, mechanics),
          ?l (levels 1 to 3), cla_opel36?.bmp (the wreck), _normal.dds and _specular.dds for ?b, ?c and ?m; ? is e (grey), d (sand with patches) or w (whitewashed)

The shape is in opel_source.py and opel_parts.py, the paint in opel_paint.py; the steps are those of build_jeep.py. All stages but the last can run at once.
Everything that any of the seven has is modelled and laid out once; TRUCKS says who has what. The frames stay the game's but for the headlamps' light and the exhaust's
smoke, which moved with the lamps and the pipe. The hit zones stay the game's own; the shadows are new (sla_opel*.6ds).
"""
import argparse
import json
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.kdtree import KDTree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_jeep as j              # noqa: E402
import build_mg34 as b              # noqa: E402
import build_shadows                # noqa: E402
import hd2_4ds as h                 # noqa: E402
import opel_flak                    # noqa: E402
import opel_source as shape         # noqa: E402
import paint                        # noqa: E402
import sculta                       # noqa: E402
import surf                         # noqa: E402
import surface_maps                 # noqa: E402
import vehicle_check                # noqa: E402
from jeep_paint import askew        # noqa: E402,F401
from opel_paint import LOOKS, SHIFT, burnt, painted      # noqa: E402

CANVAS, OPEN, FLAK = ('Box06', 'Mesh01', 'Box15', 'Loft12'), ('Box06', 'Box06O', 'Mesh01'), ('Box06F',)
BEDS = set(CANVAS + OPEN + FLAK)
# model: paint, what its bed has
TRUCKS = {'La_OpelE': ('e', CANVAS), 'la_OpelAfK': ('d', CANVAS), 'la_opelAfK_duo': ('d', CANVAS), 'La_OpelAf': ('d', OPEN), 'la_OpelFAf': ('d', FLAK),
          'La_OpelWin': ('w', CANVAS), 'La_OpelWDuo': ('w', CANVAS)}
# Where a part goes on a lorry that has no frame of its name
ELSE = {'Object01': 'telo', 'palubka': 'telo', 'Object02': 'Mesh02', 'Mesh02': 'Line03', 'Box54': 'Box04', 'Box24': 'Box46', 'Box29': 'Box44', 'Box06F': 'Box06', 'Box06O': 'Box06'}
PANES = ('sklo00', 'sklo01', 'Sklo02', 'Sklo03')
LAMPS = {'LIGHTRE00': (-0.700 + SHIFT, 1.070, 2.650), 'LIGHTRE01': (0.700 + SHIFT, 1.070, 2.650), 'EXHAUST00': (-0.812 + SHIFT, 0.390, 0.410)}
METRES = (17.0, 38.0, 75.0, 0.0)                        # up to where each level is drawn
SETS = {'body': 'b', 'bed': 'c', 'mech': 'm', 'far': 'l'}
SURFACES = 'body', 'bed', 'mech'                        # these get a normal and a specular map, the second of half the size
SIZES = {'body': 2048, 'bed': 2048, 'mech': 2048, 'far': 2048, 'wreck': 1024}
BRIGHT = {'e': (0.180, 0.260, 0.160, 0.205, 0.085), 'd': (0.225, 0.260, 0.165, 0.220, 0.090), 'w': (0.280, 0.320, 0.190, 0.275, 0.095)}

j.MOVING = ('FWHEEL', 'RWHEEL', 'SWHEEL', 'Box06F', 'Box15', 'Loft12', 'Box06O')     # these stand apart: they throw no shade on the rest
APART = ('Box06F', 'Box15', 'Loft12', 'Box06O')
j.WHEELS = {'WHL00': ('FWHEEL', 0), 'WHR00': ('FWHEEL', 180), 'WHL01': ('RWHEEL', 0), 'WHR01': ('RWHEEL', 180)}
SPARE = (SHIFT, 0.425, -2.420)


def pressed(axis):
    """A layout for many small pieces: each flattened along `axis` (Blender's), without a cut. With round shading a bolt has 12 vertices."""
    def go(o):
        import bmesh
        bm = bmesh.new()
        bm.from_mesh(o.data)
        if o['part'] in BACKED:
            bmesh.ops.delete(bm, geom=[q for q in bm.faces if q.normal.y * (q.calc_center_median().y + SHIFT) < 0 and abs(q.normal.y) > 0.25], context='FACES')
        uv = bm.loops.layers.uv.active or bm.loops.layers.uv.new('UVMap')
        e, f = [i for i in range(3) if i != axis]
        todo, k = set(bm.faces), 0
        for first in bm.faces:                          # (in their order: the layout is the same in every run)
            if first not in todo:
                continue
            todo.discard(first)
            one, more = [], [first]
            while more:
                q = more.pop()
                one.append(q)
                for x in {x for v in q.verts for x in v.link_faces} & todo:
                    todo.discard(x)
                    more.append(x)
            mid = sum((v.co for q in one for v in q.verts), Vector()) / sum(len(q.verts) for q in one)
            for q in one:
                back = 0.15 * (o['part'] == 'Box15__rope' and q.normal[axis] < 0)      # its strands run the other way behind
                for l in q.loops:
                    d = l.vert.co - mid
                    l[uv].uv = (d[e] + 0.3 * (k % 16), d[f] + 0.3 * (k // 16) + back)
            k += 1
        bm.to_mesh(o.data)
        bm.free()
    return go


# Thin rods and small things, by Blender's axis that they are flattened along
PRESSED = {1: 'telo__louvres FWHEEL__nuts RWHEEL__nuts Box06__bolts Box06__hooks Box06__barrels Box06O__levers telo__catches telo__crease telo__gutter telo__bead Loft16__bead '
              'Loft17__bead Loft07__bead Loft18__bead Box15__rope Box15__knots DOORL00__bead DOORR00__bead pedals__arm pedals03__arm pedals04__arm Box25__springR Box25__springL Box29__springR Box29__springL',
           0: 'Loft12__bows telo__cowlbead palubka__knobs telo__backrim telo__wipers Loft02__bolts', 2: 'telo__hinge'}
BACKED = 'telo__crease telo__gutter telo__bead DOORL00__bead DOORR00__bead telo__louvres Box06__barrels'.split()      # nobody sees their backs
j.ROUND = ('FWHEEL__lugs', 'RWHEEL__lugs') + tuple(p for q in PRESSED.values() for p in q.split())
j.MIDDLE = 0.0
j.LAYOUTS = {'SWHEEL__rim': lambda o: j.round_about(o, 0, 0.200), **{p: pressed(k) for k, q in PRESSED.items() for p in q.split()},
             **{p: lambda o: j.round_about(o, 1) for p in ('FWHEEL__tire', 'RWHEEL__tireo', 'RWHEEL__tirei')}}
j.TEXELS = {'telo__radiator': 0.35, 'telo__radiatortop': 0.3, 'telo__sill': 0.4, 'telo__badge': 2.6, 'palubka__cluster': 3.2, 'palubka__panel': 1.2, 'SPZtka00__plate': 1.4, 'SPZtka01__plate': 1.4,
            'Object01__lining': 0.8, 'Object01__back': 0.7, 'Object01__firewall': 0.4, 'Object01__kick': 0.6, 'Object01__floor': 0.8, 'Object01__lip': 0.4, 'Object02__box': 0.5,
            'Prism02__shaft': 0.5, 'Box07__box': 0.8, 'Box53__tank': 0.8, 'FWHEEL__drum': 0.35, 'RWHEEL__drum': 0.35, 'FWHEEL__tire': 1.1,
            'RWHEEL__tireo': 1.1, 'RWHEEL__tirei': 0.7, 'RWHEEL__rimi': 0.5, 'RWHEEL__disci': 0.5, 'FWHEEL__disc': 1.3, 'RWHEEL__disco': 1.2, 'Box06F__floor': 0.9,
            'Box15__front': 0.7, 'Box15__rope': 3.0, 'Box15__knots': 2.4, 'Box15__eyes': 1.6, 'Box15__holes': 0.3, 'Box15__fronthooks': 0.4, 'Loft12__bows': 0.5, 'Loft12__laths': 0.4, 'Loft16__apron': 0.4, 'Box06__joints': 0.3, 'Box06F__joints': 0.3, 'Mesh01__joints': 0.3, 'Loft17__apron': 0.4,
            **{'%s__%s' % (f, q): 0.45 for f, qs in (('Box54', 'railR railL cross gussets engine exhaust silencer battery carrier'), ('Box24', 'bearers clamps'), ('Box25', 'cross straps springR springL shacklesR shacklesL'),
                                                    ('Box29', 'springR springL shacklesR shacklesL'), ('AXIS00', 'beam steering'), ('AXIS01', 'tube case'), ('Box53', 'hangers tray')) for q in qs.split()}}
INSIDE_OUT = {'telo__skin': -1, 'Object01__lip': -1, 'telo__bonnet': -1, 'Object01__lining': 1, 'Object01__kick': 1, 'Mesh03__card': 1, 'Mesh04__card': 1}
FLAT = ('skin', 'bonnet', 'panel', 'wing', 'lining', 'card', 'lip', 'kick', 'floor', 'rearwall', 'back', 'shell', 'canvas', 'front', 'apron', 'valance', 'cushiona', 'cushionb', 'backa', 'backb', 'disc', 'disco', 'disci')
CURVED = {'telo__skin': 'cab', 'DOORL00__panel': 'cab', 'DOORR00__panel': 'cab', 'telo__bonnet': 'bonnet', 'Loft16__wing': 'FL', 'Loft17__wing': 'FR', 'Loft07__wing': 'RL', 'Loft18__wing': 'RR'}


def source_of(frame):
    if frame in j.WHEELS:
        return j.WHEELS[frame][0], j.half_turn(j.WHEELS[frame][1]), None
    if frame == 'kolo06':                               # hangs flat below the frame, its outside down
        return 'SPARE', np.array(((0.0, 1, 0), (-1, 0, 0), (0, 0, 1))), SPARE
    return frame, np.eye(3), None if frame == 'SWHEEL' else 'vehicle'


j.source_of = source_of
METAL = np.array((0.001, 0.001, 0.001))
_SKIN = {}


def turned(v):
    """The source's axes as Blender's."""
    return np.stack((v[..., 2], -v[..., 0], v[..., 1]), -1).reshape(-1, 3)


def direction(name):
    """A tree of the true surface's points and their normals (Blender's axes, without SHIFT): cab, bonnet or a wing."""
    if name not in _SKIN:
        if name == 'cab':
            G = shape.skin(745, 1770, 200, 90)
        elif name == 'bonnet':
            G = shape.skin(1764, 2742, 60, 90)
        else:
            G = shape.net(shape.FRONT if name[0] == 'F' else shape.REAR, 90, 60) * np.array((1 if name[1] == 'R' else -1, 1, 1))
        N = shape.pushed(G, 1.0) - G
        P, N = turned(G) * METAL, turned(N)
        t = KDTree(len(P))
        for i, p in enumerate(P):
            t.insert(p, i)
        t.balance()
        _SKIN[name] = t, N
    return _SKIN[name]


def lugs(name, rows):
    """The blocks on the shoulders of the tread, six points each: Sculta makes closed solids only."""
    V, F, UV = [], [], []
    count, half = 38, 0.0195
    for off, s in rows:
        for i in range(count):
            if True:
                t = 2 * math.pi * (i + (0.5 if s > 0 else 0)) / count
                u, v = np.array((math.cos(t), math.sin(t))), np.array((-math.sin(t), math.cos(t)))
                k = len(V)
                for q, (r, w) in enumerate(((0.436, 0.084), (0.4646, 0.068), (0.459, 0.040))):
                    for e in (-1, 1):
                        z, y = u * r + v * e * half * (1.0 if q else 1.15)
                        V.append((z, s * w + off, y))               # the wheel's outside is Blender's +y
                        UV.append((q * 0.028, e * half))
                faces = [(k, k + 1, k + 3, k + 2), (k + 2, k + 3, k + 5, k + 4), (k, k + 2, k + 4), (k + 1, k + 5, k + 3)]
                F += faces
    return solid_blocks(name, V, F, UV)


def solid_blocks(name, V, F, UV, each=6):
    """Blocks of `each` points around a wheel as an object of rubber, their faces turned outwards."""
    me = bpy.data.meshes.new(name)
    me.from_pydata(V, [], F)
    layer = me.uv_layers.new(name='UVMap')
    for l in me.loops:
        layer.data[l.index].uv = UV[l.vertex_index]
    me.materials.append(bpy.data.materials.new('Rubber'))
    # all outwards
    C = np.array(V)
    for p in me.polygons:
        c = p.center
        out = Vector((c.x, 0, c.z)).normalized()
        lug = C[(p.vertices[0] // each) * each:(p.vertices[0] // each + 1) * each].mean(0)
        to = (c - Vector(lug)) + out * 0.004
        if p.normal.dot(to) < 0:
            p.flip()
    me.update()
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    return o


def parts_of(a, lv, folder, tag=''):
    """The parts of one level as Blender objects, x ahead, y left, z up, in metres; the moving ones beside the vehicle, the levels side by side."""
    glb = os.path.join(folder, '%s_%d.glb' % (tag or 'opel', lv))
    if os.path.exists(glb):
        os.remove(glb)
    code, said = sculta.run(shape.text(lv), glb)
    if code or not os.path.exists(glb):
        raise SystemExit(said)
    bpy.ops.import_scene.gltf(filepath=glb)
    if lv == 0:
        lugs('FWHEEL__lugs', ((0, 1), (0, -1)))
        lugs('RWHEEL__lugs', ((0.135, 1), (-0.135, -1)))        # (nobody looks between the twins)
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
        if part in INSIDE_OUT or (lv > 1 and part in CURVED):
            one_side(o, INSIDE_OUT.get(part, -1))
        if part.split('__')[1] in FLAT:
            opened(o)
        shift = Matrix.Translation((0, 0 if frame in ('FWHEEL', 'RWHEEL', 'SWHEEL') else -SHIFT, 0))
        if frame in j.MOVING:
            shift = Matrix.Translation((j.AWAY * (1 + j.MOVING.index(frame)), 0, 0)) @ shift
        o.data.transform(Matrix.Translation((0, j.AWAY * lv, 0)) @ shift)
        out.append(o)
    return out


def one_side(o, which):
    """Takes away the faces that look inwards (-1) or outwards (1)."""
    import bmesh
    part = o['part']
    tree, N = direction(CURVED.get(part, 'cab'))
    bm = bmesh.new()
    bm.from_mesh(o.data)
    # (its inside is seen at the windscreen's foot, behind the doors and through the grille)
    def seen(c):
        return part == 'telo__skin' and o['level'] < 2 and (1.56 < c.x < 1.80 and c.z > 1.40 or c.x < 0.83 and abs(c.y) > 0.6) or part == 'telo__bonnet' and o['level'] < 1 and c.x > 2.2
    gone = [f for f in bm.faces if which * f.normal.dot(Vector(N[tree.find(f.calc_center_median())[1]])) > 0.6
            and not (which < 0 and seen(f.calc_center_median()))]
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
    if o['part'] in ('Box15__canvas',):   # along the ridge: a skin that goes round lies flat in two halves
        for e in bm.edges:
            if all(abs(v.co.y) < 1e-4 for v in e.verts):
                e.seam = True
    if o['part'] == 'telo__shell':                      # the top and the two cheeks
        def lies(f):
            return 0 if f.normal.z > 0.72 else 1 if f.normal.y > 0 else -1
        for e in bm.edges:
            if len(e.link_faces) == 2 and lies(e.link_faces[0]) != lies(e.link_faces[1]):
                e.seam = True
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
        tree, D = direction(CURVED[name])
        away = Vector((0, j.AWAY * lv - SHIFT, 0))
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
    A, B = edges_in_the_light(o)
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
        keep = {} if known else None
        colour = how(p, nrm[used].astype(float), ids[used], names, ao, d.astype(float), noise, j.letters, LOOKS[paint_], *(() if keep is None else (keep,)))
        px = np.zeros((size, size, 3))
        px[used] = np.clip(colour / 255, 0, 1)
        have = used
        if more > 1:
            k = size // more
            weight = used.reshape(k, more, k, more).sum((1, 3))
            px, have = px.reshape(k, more, k, more, 3).sum((1, 3)) / np.maximum(weight, 1)[..., None], weight > 0
        name = 'cla_opel36%s.bmp' % paint_ if which == 'wreck' else 'la_opel36%s%s.bmp' % (paint_, SETS[which])
        px = j.finish(px, have, have, name, BRIGHT[paint_][tuple(SIZES).index(which)])
        b.save_bmp(px, os.path.join(a.out, 'Maps', name))
        if keep:
            j.surface(o, used, keep, os.path.join(a.out, 'Maps', name[:-4]), known)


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
    return j.packed(V, at.reshape(-1)[np.array(F)], place=place)


def buckled(o):
    """What the fire leaves: sheets that have warped, the roof sunk in, the boards out of line."""
    if o['part'].split('__')[0] in ('FWHEEL', 'RWHEEL', 'SWHEEL'):
        return
    frame = o['part'].split('__')[0]
    side = j.AWAY * o['level']
    ahead = j.AWAY * (1 + j.MOVING.index(frame)) if frame in j.MOVING else 0
    P = np.array([v.co for v in o.data.vertices])
    P[:, 1] -= side
    P[:, 0] -= ahead
    up = np.clip((P[:, 2] - 0.55) / 0.4, 0, 1)
    d = np.stack([paint.noise(P, 2.4, 30 + i) - 0.5 for i in range(3)], 1) * 0.13 + np.stack([paint.noise(P, 7, 40 + i) - 0.5 for i in range(3)], 1) * 0.04
    P += d * up[:, None]
    roof = np.clip((P[:, 2] - 1.86) / 0.15, 0, 1) * (P[:, 0] > 0.70) * np.exp(-((P[:, 0] - 1.15) / 0.45) ** 2 - (P[:, 1] / 0.55) ** 2)
    P[:, 2] -= 0.11 * roof
    hood = np.clip((P[:, 2] - 1.36) / 0.1, 0, 1) * np.exp(-((P[:, 0] - 2.3) / 0.4) ** 2 - (P[:, 1] / 0.35) ** 2)
    P[:, 2] += 0.035 * hood
    P[:, 1] += side
    P[:, 0] += ahead
    o.data.vertices.foreach_set('co', P.ravel())


def for_truck(arrays, donor, bed):
    """The arrays of what this lorry has, under the names of its own frames."""
    have = {f['name'] for f in donor['frames'] if f.get('lods')}
    out = {}
    for (frame, lv), (V, F) in arrays.items():
        if frame in BEDS and frame not in bed:
            continue
        if frame == 'FWHEEL' and lv:                    # the spare below the bed does with a level less
            out['SPARE', lv - 1] = V, F
        while frame not in have and frame in ELSE:
            frame = ELSE[frame]
        if (frame, lv) in out:
            V0, F0 = out[frame, lv]
            V, F = np.concatenate((V0, V)), np.concatenate((F0, F + len(V0)))
        out[frame, lv] = V, F
    return out


def donor_of(a, model):
    donor = h.load(os.path.join(a.game, model + '.4ds'))
    world = vehicle_check.VehicleChecker.matrices(donor['frames'])
    for i, f in enumerate(donor['frames']):
        if f['name'] in LAMPS:                          # (what they hang on is not turned)
            f['pos'] = tuple(float(q + new - old) for q, new, old in zip(f['pos'], LAMPS[f['name']], world[i][1]))
    # A whole axle is put at the right wheel and stretched to the left one as soon as the game runs (C_Vehicle::UpdateStruts). Placed so here, the mesh, which is made
    # for its place, fits then too.
    at = {f['name']: donor['frames'][f['parent'] - 1]['pos'] for f in donor['frames'] if f['name'] in j.WHEELS}       # (the winter ones call it DWHL0)
    for f in donor['frames']:
        if f['name'] in ('AXIS00', 'AXIS01'):
            assert '[' not in f['params']                # (an offset would count too)
            left, right = at['WHL' + f['name'][4:]], at['WHR' + f['name'][4:]]
            f['pos'], f['scale'] = tuple(right), (1.0, 1.0, math.dist(left, right))
    return donor, vehicle_check.VehicleChecker.matrices(donor['frames'])


def solid(donor):
    """A material for paint: opaque, no opacity map."""
    return next(m for m in donor['materials'] if m['flags'] == 0x00840001 and m['diffuse_map'])


def assembled(a, model, only=None):
    paint_, bed = TRUCKS[model]
    donor, world = donor_of(a, model)
    if 'Box06F' in bed:
        donor = opel_flak.prepared(a.flak, donor)
        opel_flak.shot(a.flak, a.game, os.path.join(a.out, 'Models'))
        world = opel_flak.matrices(donor['frames'])
    n = len(donor['materials'])
    plain, glass = solid(donor), {}
    donor['materials'] += [b.textured(plain, 'la_opel36%s%s.bmp' % (paint_, s)) for s in SETS.values()]
    work = os.path.join(a.out, 'work')
    sets = []
    for i, s in enumerate(SETS):
        arr = np.load(os.path.join(work, s + '.npy'), allow_pickle=True)[0]
        sets.append((for_truck(arr, donor, bed), n + 1 + i))
    keep = [f['name'] for f in donor['frames'] if f.get('kept')]
    m = j.assembled(donor, sets, world, METRES, PANES + tuple(keep), 1.0)
    panes = np.load(os.path.join(work, 'panes.npy'), allow_pickle=True)[0]
    index = {f['name']: i for i, f in enumerate(donor['frames'])}
    for f, old in zip(m['frames'], donor['frames']):
        if f['name'] in PANES:
            V, F = panes[f['name']]
            v, q = j.packed(V, F, place=world[index[f['name']]])
            f['lods'] = [{'distance': 0.0, 'unk': 0, 'vertices': v, 'groups': [{'faces': q, 'material': old['lods'][0]['groups'][0]['material']}]}]
        f.pop('kept', None)
        # The game's own words, but for one it has misspelt: "[DEFORM WING[" never dents
        f['params'] = f['params'].replace('[DEFORM WING[', '[DEFORM WING]')
    m = h.without_unused_materials(m)
    print(model)
    j.report(m)
    h.save(m, os.path.join(a.out, 'Models', model + '.4ds'))
    shadow(a, model, m)


def shadow(a, model, m):
    """What throws the shadow: the farthest level, each mesh under the name of the frame it follows. (The game draws the shadow from its outline.)"""
    parts = []
    for f in m['frames']:
        if f.get('lods') and f['name'] not in PANES and not f['name'].startswith('BILLBOARD'):
            full = [l for l in f['lods'] if len(l['vertices']) > 32 * 4]
            if full:
                parts.append(dict(f, lods=[full[-1]]))
    data = build_shadows.convert(dict(m, frames=parts))
    with open(os.path.join(a.out, 'Models', 's' + model + '.6ds'), 'wb') as f:
        f.write(data)
    print('  shadow: %d parts, %d vertices, %d bytes' % (len(parts), sum(len(f['lods'][0]['vertices']) // 32 for f in parts), len(data)))


def wreck(a, model):
    paint_, bed = TRUCKS[model]
    donor, world = donor_of(a, model)
    if 'Box06F' in bed:
        donor = opel_flak.prepared(a.flak, donor, True)
        world = opel_flak.matrices(donor['frames'])
    donor['materials'].append(b.textured(solid(donor), 'cla_opel36%s.bmp' % paint_))
    material = len(donor['materials'])
    arr = np.load(os.path.join(a.out, 'work', 'wreck.npy'), allow_pickle=True)[0]
    arr = {k: v for k, v in arr.items() if k[0] != 'Box15'}               # the canvas is burnt, the bows stand
    mine = for_truck(arr, donor, bed)
    have = {k[0] for k in mine}
    gone = [f['name'] for f in donor['frames'] if f.get('lods') and not f.get('kept') and source_of(f['name'])[0] not in have and not f['name'].startswith('BILLBOARD')]
    keep = [f['name'] for f in donor['frames'] if f.get('kept')]
    m = j.assembled(donor, [(mine, material)], world, (0, 24.0, 55.0, 0.0), tuple(gone) + tuple(keep), 1.0)
    for f in m['frames']:
        if f['name'] in gone:                           # each with a material of its own: a pane that cracks changes its material's texture
            m['materials'].append(dict(m['materials'][material - 1]))
            f['lods'] = [j.tiny(len(m['materials']))]
        f.pop('kept', None)
    m = h.without_unused_materials(j.meshes_only(m, ('VIEW02',)))
    print('c' + model, 'gone:', gone)
    j.report(m)
    h.save(m, os.path.join(a.out, 'Models', 'c' + model + '.4ds'))


def group_of(o):
    frame = o['part'].split('__')[0]
    if frame in BEDS | {'Box30', 'Box45', 'Box24', 'Box25', 'SPZtka01'}:
        return 'bed'
    return 'body' if o['paint'] == 'Paint' and frame not in ('FWHEEL', 'RWHEEL') else 'mech'


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--game', required=True)
    p.add_argument('--out', required=True)
    p.add_argument('--flak', help='the folder Models of mods/Flak38')
    p.add_argument('--stage', default='body,bed,mech,far,wreck,model')
    p.add_argument('--paints', default='e,d,w')
    p.add_argument('--trucks', default=','.join(TRUCKS))
    p.add_argument('--draft', action='store_true', help='textures of half the size, less tightly packed')
    p.add_argument('--no-wreck', action='store_true')
    p.add_argument('--repaint', action='store_true', help='only paint again what an earlier run has laid out')
    a = p.parse_args(sys.argv[sys.argv.index('--') + 1:])
    a.stage, a.paints = a.stage.split(','), a.paints.split(',')
    j.SMALLER = 1                                       # (here, as others import this file)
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

    for which in ('body', 'bed', 'mech'):
        if which not in a.stage:
            continue
        bpy.ops.wm.read_factory_settings(use_empty=True)
        parts = parts_of(a, 0, work, 'n' + which)
        if which == 'mech':
            panes = {o['part'].split('__')[0]: pane(o, None) for o in parts if o['paint'] == 'Glass'}
            panes = {k: (np.frombuffer(v, '<f4').reshape(-1, 8).astype(float), np.frombuffer(f, '<u2').reshape(-1, 3).astype(int)) for k, (v, f) in panes.items()}
            np.save(os.path.join(work, 'panes.npy'), [panes], allow_pickle=True)
        for o in [o for o in parts if o['paint'] == 'Glass']:
            parts.remove(o)
            bpy.data.objects.remove(o)
        parts = j.seen_only(parts)
        # the others stay for the shade they throw
        o, names = j.together([o for o in parts if group_of(o) == which], which)
        true_normals(o, names)
        j.layout(o, 0.0016)
        laid_out(a, o, names, which)
        textures(o, names, which, a, painted)
    if 'far' in a.stage:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        o, names = j.together(j.seen_only([o for lv in (1, 2, 3) for o in parts_of(a, lv, work, 'f') if o['paint'] != 'Glass']), 'far')
        true_normals(o, names)
        j.layout(o, 0.0016)
        laid_out(a, o, names, 'far')
        textures(o, names, 'far', a, painted)
    if 'wreck' in a.stage:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        lost = ('lens', 'flap', 'bead', 'pane', 'ring', 'knob', 'glassR', 'glassL', 'rodR', 'rodL', 'ballR', 'ballL', 'roll', 'rope', 'treads')
        left = [o for lv in (1, 2, 3) for o in parts_of(a, lv, work, 'w') if o['part'].split('__')[1] not in lost and not o['part'].startswith('Box15')]
        for o in left:
            buckled(o)
        o, names = j.together(j.seen_only(left), 'wreck')
        j.layout(o, 0.0022)
        laid_out(a, o, names, 'wreck')
        textures(o, names, 'wreck', a, burnt)
    if 'model' in a.stage:
        for model in a.trucks.split(','):
            assembled(a, model)
            if not a.no_wreck:
                wreck(a, model)


if __name__ == '__main__':
    main()
