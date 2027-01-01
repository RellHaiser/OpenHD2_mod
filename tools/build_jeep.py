"""Builds the Jeeps: new meshes and textures on the game's frames, and their wrecks.

    us      la_jeepuvj, the US Jeep
    sas     la_Jeepsas, the SAS's desert Jeep, still with the game's old gun: tools/build_m1919.py puts ours on it
    winter  la_JeepW, the US Jeep under whitewash with its hood up
    hood    la_JeepK, the same in olive drab, without the snow

    SCULTA_EXE=.../sculta blender -b --factory-startup -P tools/build_jeep.py -- --source source_models --game MODELS --out DIR [--jeep sas|winter|hood]

--source  holds JeepMB.sculta (what stands still, as it stands in the game), JeepMB_moving.sculta (wheel, steering
          wheel, axle, each about its own frame), JeepSAS.sculta and JeepWinter.sculta (what only those have; the hood of both that have it up). All are written with a level L, 0 near to 3 far.
--game    the unpacked game's la_jeepuvj.4ds, la_Jeepsas.4ds (the one in Patch.dta: the game loads that), la_JeepW.4ds or la_JeepK.4ds, whose frames stay exactly as they are
--out     gets Models/<model>.4ds, c<model>.4ds and Maps/la_usjeep.bmp (body), la_usjeepm.bmp (wheels, seats, mechanics),
          la_usjeepl.bmp (levels 1 to 3), cla_usjeep.bmp (the wreck), the near ones also as _normal.dds and _specular.dds; for the SAS
          Jeep la_sasjeep.bmp ..., for the winter Jeep la_usjeepw.bmp ... and la_usjeepwh.bmp (its hood); for the green one with its hood up
          the same with la_usjeepk

The hit zones and the shadow stay the game's own: the outline is the same.
A part is named <frame of the game>__<part>. docs/Vehicle_Pipeline.md explains the steps.
"""
import argparse
import copy
import math
import os
import struct
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_mg34 as b       # noqa: E402
from jeep_paint import painted, burnt, US, DESERT, WINTER, HOODED      # noqa: E402  (what is painted where)
import hd2_4ds as h          # noqa: E402
import paint                 # noqa: E402
import sculta                # noqa: E402
import surf                  # noqa: E402
import surface_maps          # noqa: E402
import vehicle_check         # noqa: E402

METRES = (10.0, 22.0, 45.0, 0.0)        # up to where each level is drawn
BODY, MECH, FAR, BURNT, HOOD = 'body', 'mech', 'far', 'burnt', 'hood'
SIZES = {BODY: 2048, MECH: 2048, FAR: 1024, BURNT: 1024, HOOD: 2048}
SURFACES = BODY, MECH, HOOD                          # with Jeep.surface: these get a normal and a specular map
SMALLER = 0                                          # how many times that specular map is half as large as the picture


class Jeep:
    def __init__(self, model, maps, more, without, panes, gun, look, bright, wheel=1.0, hood=(), surface=False, far=1024, light=False, smaller=0):
        self.model, self.more, self.without, self.look = model, more, without, look
        self.maps = {BODY: 'la_%s.bmp' % maps, MECH: 'la_%sm.bmp' % maps, FAR: 'la_%sl.bmp' % maps, BURNT: 'cla_%s.bmp' % maps, HOOD: 'la_%sh.bmp' % maps}
        self.panes, self.gun = panes, gun            # the game's own meshes that stay (and the lamps' glow, BILLBOARD..)
        self.wheel = wheel                           # the size of the game's wheels against the source's (0.3405 m)
        self.bright = dict(zip((BODY, MECH, FAR, BURNT, HOOD), bright))  # mean brightness of the textures
        self.hood = hood                             # frames of cloth with a texture of their own, which burn away
        self.surface, self.far = surface, far        # normal and specular maps for the near textures; the far levels' texture
        self.smaller = smaller                       # SMALLER for this one
        self.light = light                           # a wreck within the guide's 8,000 vertices


JEEPS = {
    'us': Jeep('la_jeepuvj', 'usjeep', None, (), ('sklo01', 'sklo02'), (), US, (0.185, 0.150, 0.170, 0.095), surface=True, smaller=1),
    # No windscreen, no hood's bows, no tools on the side, no blackout lamp on the wing; its own grille.
    'sas': Jeep('la_Jeepsas', 'sasjeep', 'JeepSAS',
                ('Box09__', 'telo__bow', 'telo__grille', 'telo__toolhandles', 'telo__shovel', 'telo__axe', 'telo__straps', 'Line40__lamp', 'Line40__guard'),
                (), ('BARREL01_00', 'ammo', 'zaver', 'Object01', 'Box04'), DESERT, (0.290, 0.205, 0.265, 0.100), 0.3356 / 0.3405,
                surface=True, smaller=1),
    # The hood up on its bows, not folded behind the seats, and the windscreen higher.
    'winter': Jeep('la_JeepW', 'usjeepw', 'JeepWinter', ('Box09__frame', 'Box09__rib', 'Box09__wipers', 'telo__bow'), ('sklo01', 'sklo02'), (), WINTER,
                   (0.325, 0.205, 0.330, 0.095, 0.375), 0.336 / 0.3405, hood=('Roof',), surface=True, far=2048, light=True),
    # The same without the whitewash: the game's two differ in nothing but their pictures.
    'hood': Jeep('la_JeepK', 'usjeepk', 'JeepWinter', ('Box09__frame', 'Box09__rib', 'Box09__wipers', 'telo__bow'), ('sklo01', 'sklo02'), (), HOODED,
                 (0.185, 0.150, 0.203, 0.095, 0.290), 0.336 / 0.3405, hood=('Roof',), surface=True, far=2048, light=True),
}
WHEELS = {'WHL00': 0, 'WHL01': 0, 'WHR00': 180, 'WHR01': 180}
AWAY = 50.0                             # moving parts are laid out beside the vehicle, metres apart
MOVING = ('WHEEL', 'SWHEEL', 'AXLE', 'DIFF')

# The last level each part is in; what is not named is in all four.
LAST = {0: 'Box02__bolts WHEEL__lugs WHEEL__nuts telo__ribs telo__gauges telo__dashlamps telo__knobs telo__starter telo__grab '
           'telo__plates telo__fan telo__manifold telo__airfilter telo__battery telo__hoses telo__oilfilter telo__generator telo__engine '
           'telo__bowclips telo__handles telo__straps telo__canstrap telo__glovebox telo__lids telo__cantop telo__lamprings telo__markers '
           'telo__pintle telo__crossmembers telo__tank telo__rearframe telo__grillerim telo__axe telo__shovel telo__canrack '
           'Box01__boot Box06__boot Box26__boot Line05__clamp Line04__brake Box03__pedal Box22__pedal Line07__pedal Box09__clamps '
           'Box09__rib Box09__wipers Object03__catches Line44__flap Loft12__flap Line40__guard SWHEEL__hub Cylinder14__case WHEEL__drum '
           'telo__compass Kondenz00__cap Kondenz00__strap telo__loops',
        1: 'telo__rim telo__taillamps telo__carrier telo__radiator telo__tunnel telo__toolhandles telo__bows '
           'Box01__lever Box01__knob Box06__lever Box06__knob Box26__lever Box26__knob Box09__arms Box09__mirrorglass Box09__mirror '
           'telo__rollstraps telo__brackets Roof__straps Kondenz00__tray kanyst13__top kanyst15__top kanyst13__strap kanyst15__strap '
           'Line40__lamp Line40__lampglass Object03__blocks SWHEEL__spokes DIFF__case Line44__frame Loft12__frame Cylinder14__exhaust',
        2: 'telo__tailglass telo__rearback telo__rearunder Cylinder14__shafts Box25__springs Mesh01__springs AXLE__tube Object03__lip '
           'Kondenz00__hose kanyst13__tray kanyst15__tray '
           'Line40__flange Line43__flange SWHEEL__column Box02__horns Line44__pan Loft12__pan'}
LAST = {p: k for k, names in LAST.items() for p in names.split()}
PACK = 'CONCAVE'                         # 'CONVEX' uses a little less of the texture, but never takes minutes
MARGIN = 'FRACTION'                      # Blender's way to keep the pieces apart; with many round ones that search can take forever: then 'SCALED'
SHARP = 38                               # degrees between two faces that make a sharp edge
MENDED = False                           # flat pieces laid out anew where Sculta drew them out, and no false dark places in the baked shade; main()
                                         # sets it for the Jeeps. Off elsewhere, so that a finished vehicle comes out as it was
ROUND = ('WHEEL__lugs',)                  # no sharp edges: vertices that share their normal are shared
# Texels for a metre, against the others'
TEXELS = {'telo__gauges': 2.4, 'telo__compass': 2.4, 'telo__plates': 2.4, 'telo__dash': 1.5, 'telo__grille': 1.25, 'Object03__bonnet': 1.2, 'SWHEEL__rim': 1.4,
          'telo__rearunder': 0.4, 'telo__wells': 0.6, 'telo__firewall': 0.5, 'telo__engine': 0.5, 'telo__radiator': 0.8, 'telo__rails': 0.45,
          'telo__crossmembers': 0.4, 'telo__aprons': 0.6, 'telo__lenses': 1.5, 'Cylinder14__exhaust': 0.6, 'Cylinder14__case': 0.6,
          'telo__carrier': 0.6, 'telo__airfilter': 0.5, 'telo__battery': 0.5, 'WHEEL__drum': 0.35, 'WHEEL__tire': 1.25, 'WHEEL__rim': 1.3,
          'telo__bedroll': 0.8, 'telo__net': 0.8, 'Kondenz00__tray': 0.6, 'kanyst13__tray': 0.7, 'kanyst15__tray': 0.7,
          'Box25__springs': 0.5, 'Mesh01__springs': 0.5, 'telo__floor': 0.8, 'telo__manifold': 0.5, 'telo__generator': 0.5}


# ---- geometry ----------------------------------------------------------------------------------------------

def parts_of(a, lv, folder, tag=''):
    """The source's parts of one level as Blender objects, x ahead, y left, z up, in metres; the moving ones beside the vehicle."""
    out = []
    for name in ('JeepMB', 'JeepMB_moving') + ((a.jeep.more,) if a.jeep.more else ()):
        text = 'L=%d\n%s' % (lv, open(os.path.join(a.source, name + '.sculta'), encoding='utf-8').read())
        glb = os.path.join(folder, '%s%s_%d.glb' % (tag, name, lv))
        if os.path.exists(glb):
            os.remove(glb)
        code, said = sculta.run(text, glb)
        if code or not os.path.exists(glb):
            raise SystemExit(said)
        before = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=glb)
        for o in [o for o in bpy.data.objects if o not in before]:
            if o.type != 'MESH':
                continue
            part = o.name.split('.')[0]
            if lv > LAST.get(part, 3) or (name != a.jeep.more and part.startswith(a.jeep.without or '-')):
                bpy.data.objects.remove(o)
                continue
            place = o.matrix_world.copy()
            o.data = o.data.copy()                         # Sculta gives equal parts one mesh
            if part.split('__')[0] in MOVING:
                place = Matrix.Translation((AWAY * (1 + MOVING.index(part.split('__')[0])), 0, 0)) @ place
            o.data.transform(place)
            o.matrix_world = Matrix()
            o.parent = None
            o['part'], o['paint'], o['level'] = part, o.data.materials[0].name.split('.')[0], lv
            o.data.transform(Matrix.Translation((0, AWAY * lv, 0)))
            out.append(o)
    return out


def seen_only(parts, rays=40, whole=()):
    """Takes away the faces that nothing outside sees. Only parts of the same frame hide each other: the others can fall off.
    The parts `whole` keep all of theirs."""
    dirs, gone = b.sphere(rays * 2), 0
    for frame in {(o['part'].split('__')[0], o['level']) for o in parts}:
        mine = [o for o in parts if (o['part'].split('__')[0], o['level']) == frame]
        verts, faces = [], []
        for o in mine:
            n = len(verts)
            verts += [v.co.copy() for v in o.data.vertices]
            faces += [[n + i for i in p.vertices] for p in o.data.polygons]
        tree = BVHTree.FromPolygons(verts, faces)
        for o in mine:
            bm = bmesh.new()
            bm.from_mesh(o.data)
            hidden = []
            for f in bm.faces:
                c, n = f.calc_center_median(), f.normal
                q = [c] + [c.lerp(v.co, t) for v in f.verts for t in (0.55, 0.93)]
                if f.calc_area() > 0.01:                   # (a large one can be covered at all of these and show between them)
                    v0 = f.verts[0].co
                    q += [c.lerp(v0 + (v1.co - v0) * (i / 9) + (v2.co - v1.co) * (k / 9), 0.97) for v1, v2 in zip(f.verts[1:], f.verts[2:]) for i in range(10) for k in range(i + 1)]
                if o['part'] not in whole and not any(d.dot(n) > 0.05 and any(tree.ray_cast(x + n * 1e-4, d)[0] is None for x in q) for d in dirs):
                    hidden.append(f)
            gone += len(hidden)
            bmesh.ops.delete(bm, geom=hidden, context='FACES')
            bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-5)
            bmesh.ops.triangulate(bm, faces=bm.faces)
            bm.to_mesh(o.data)
            bm.free()
            if o['part'] in LAYOUTS and len(o.data.polygons):
                away = Matrix.Translation((AWAY * (1 + MOVING.index(o['part'].split('__')[0]) if o['part'].split('__')[0] in MOVING else 0), AWAY * o['level'], 0))
                o.data.transform(away.inverted())
                LAYOUTS[o['part']](o)
                o.data.transform(away)
    print('  %d hidden faces taken away' % gone)
    return [o for o in parts if len(o.data.polygons)]


def together(parts, name):
    """One object of all parts, with the face attributes "part" (its number in the list returned) and "texels"."""
    names = []
    for o in parts:
        me = o.data
        for key, kind, value in (('part', 'INT', len(names)), ('texels', 'FLOAT', TEXELS.get(o['part'], 1.0))):
            at = me.attributes.new(key, kind, 'FACE')
            at.data.foreach_set('value', [value] * len(me.polygons))
        me.uv_layers[0].name = 'UVMap'
        names.append((o['part'], o['paint'], o.get('level', 0)))
    o = b.join(parts, name)
    me = o.data
    me.shade_smooth()
    me.set_sharp_from_angle(angle=math.radians(SHARP))
    round_ = {i for i, x in enumerate(names) if x[0] in ROUND}
    part = [v.value for v in me.attributes['part'].data]
    for p in me.polygons:
        if part[p.index] in round_:
            for l in p.loop_indices:
                me.edges[me.loops[l].edge_index].use_edge_sharp = False
    m = o.modifiers.new('n', 'WEIGHTED_NORMAL')
    m.keep_sharp = True
    b.apply_modifiers(o)
    return o, names


def open_lugs(o):
    """A layout for the tyre's lugs that needs no cut: each one flattened from above, wider at its foot."""
    me = o.data
    bm = bmesh.new()
    bm.from_mesh(me)
    uv = bm.loops.layers.uv.active
    bm.faces.ensure_lookup_table()
    todo = set(bm.faces)
    k = 0
    for first in bm.faces:                                 # (in their order: the layout is the same in every run)
        if first not in todo:
            continue
        todo.discard(first)
        lug, more = set(), [first]
        while more:
            f = more.pop()
            lug.add(f)
            for e in f.edges:
                for q in e.link_faces:
                    if q in todo:
                        todo.discard(q)
                        more.append(q)
        vs = sorted({v for f in lug for v in f.verts}, key=lambda v: v.index)
        c = sum((Vector((v.co.x, 0, v.co.z)) for v in vs), Vector()).normalized()
        side = Vector((c.z, 0, -c.x))
        for f in lug:
            for l in f.loops:
                out = abs(l.vert.co.y - 0.0135)
                l[uv].uv = (l.vert.co.dot(side) + 0.05 * (k % 8), out + 0.6 * max(0.0, out - 0.05) + 0.12 * (k // 8))
        k += 1
    bm.to_mesh(me)
    bm.free()


def undistorted(o, most=3.0):
    """Lays flat pieces out as they are where their layout is drawn out more than `most` times: one such piece can end up
    longer than all the others, and the whole texture is then made to fit it."""
    me = o.data
    uv = me.uv_layers.active.data
    root = list(range(len(me.polygons)))

    def top(i):
        while root[i] != i:
            root[i] = root[root[i]]
            i = root[i]
        return i
    seen = {}
    for p in me.polygons:
        for l in p.loop_indices:
            k = (me.loops[l].vertex_index, round(uv[l].uv.x, 6), round(uv[l].uv.y, 6))
            root[top(p.index)] = top(seen.setdefault(k, p.index))
    pieces = {}
    for p in me.polygons:
        pieces.setdefault(top(p.index), []).append(p)
    count = 0
    for piece in pieces.values():
        big = max(piece, key=lambda p: p.area)
        n = big.normal.copy()
        if big.area < 1e-5 or any(p.normal.dot(n) < 0.9995 for p in piece if p.area > 1e-8):
            continue
        a, b_, c = [me.vertices[me.loops[l].vertex_index].co for l in big.loop_indices][:3]
        x = (b_ - a).normalized()
        y = n.cross(x)
        flat = np.array([[(b_ - a).dot(x), (c - a).dot(x)], [(b_ - a).dot(y), (c - a).dot(y)]])
        t = [uv[l].uv for l in big.loop_indices][:3]
        size = np.linalg.svd(np.array([[t[1].x - t[0].x, t[2].x - t[0].x], [t[1].y - t[0].y, t[2].y - t[0].y]]) @ np.linalg.inv(flat), compute_uv=False)
        if size[0] <= most * size[1]:
            continue
        # along the longest side, so that it packs well
        ends = max(((me.vertices[me.loops[i].vertex_index].co, me.vertices[me.loops[j].vertex_index].co) for p in piece
                    for i, j in zip(p.loop_indices, list(p.loop_indices)[1:] + [p.loop_indices[0]])), key=lambda e: (e[0] - e[1]).length)
        x = (ends[1] - ends[0]).normalized()
        y = n.cross(x)
        for p in piece:
            for l in p.loop_indices:
                v = me.vertices[me.loops[l].vertex_index].co - a
                uv[l].uv = v.dot(x), v.dot(y)
        count += 1
    print('  %d flat pieces of %d laid out anew' % (count, len(pieces)))


def layout(o, margin):
    """Sculta has cut the surfaces open; here the pieces get their sizes and places."""
    for x in bpy.context.selected_objects:
        x.select_set(False)
    o.select_set(True)
    bpy.context.view_layer.objects.active = o

    def edit(*ops):
        bpy.ops.object.mode_set(mode='EDIT')
        bpy.ops.mesh.select_all(action='SELECT')
        bpy.ops.uv.select_all(action='SELECT')
        for f in ops:
            f()
        bpy.ops.object.mode_set(mode='OBJECT')
    if MENDED:
        undistorted(o)
    edit(lambda: bpy.ops.uv.average_islands_scale())
    uv = o.data.uv_layers.active.data
    for p, t in zip(o.data.polygons, [v.value for v in o.data.attributes['texels'].data]):
        for l in p.loop_indices:
            uv[l].uv *= t
    if MARGIN == 'SCALED':                               # (one pass, not a search; its margin is in the layout's own measure, before all is made to fit)
        q = np.empty(len(uv) * 2, np.float32)
        uv.foreach_get('uv', q)
        q = q.reshape(-1, 2)
        margin *= math.sqrt(sum(abs((q[p.loop_start + 1, 0] - q[p.loop_start, 0]) * (q[p.loop_start + 2, 1] - q[p.loop_start, 1])
                                    - (q[p.loop_start + 1, 1] - q[p.loop_start, 1]) * (q[p.loop_start + 2, 0] - q[p.loop_start, 0])) / 2 for p in o.data.polygons) / 0.6)
    edit(lambda: bpy.ops.uv.pack_islands(rotate=True, margin_method=MARGIN, margin=margin, shape_method=PACK))


def round_about(o, axis, ring=0.0):
    """A layout for a turned part about `axis` (0 x, 1 y): both sides flat, the rest unrolled; with `ring` a tube of that radius unrolled."""
    me = o.data
    uv = me.uv_layers.active.data
    e, f = (1, 2) if axis == 0 else (0, 2)
    near_to = lambda t, c: c + (t - c + math.pi) % (2 * math.pi) - math.pi      # noqa: E731
    for p in me.polygons:
        c, n = p.center, p.normal
        mid = math.atan2(c[e], c[f])
        r = math.hypot(c[e], c[f])
        for l in p.loop_indices:
            v = me.vertices[me.loops[l].vertex_index].co
            t = near_to(math.atan2(v[e], v[f]), mid)
            if ring:
                turn = lambda q: math.atan2(q[axis] - MIDDLE, math.hypot(q[e], q[f]) - ring)      # noqa: E731
                uv[l].uv = (t * ring, near_to(turn(v), turn(c)) * 0.0125)
            elif abs(n[axis]) > 0.45:
                side = 1 if n[axis] > 0 else -1
                uv[l].uv = (side * v[e] + (2 if side > 0 else 4), v[f])
            else:
                uv[l].uv = (t * 0.3, v[axis] + (7 if r > 0.3 else 8 if n[e] * c[e] + n[f] * c[f] > 0 else 9))


def flat_on(o):
    """A layout for the hood's cloth: every face as seen from the side it looks to, so that nothing is drawn out at the corners."""
    me = o.data
    uv = me.uv_layers.active.data
    for p in me.polygons:
        n, left = p.normal, p.center.y > 0
        size = [abs(n.x), abs(n.y), abs(n.z)]
        k = size.index(max(size))
        at = 5 * (2 * k + (n[k] > 0)) + (20 * left + 40 if k == 1 else 0)
        for l in p.loop_indices:
            v = me.vertices[me.loops[l].vertex_index].co
            uv[l].uv = (at + v[1 if k == 0 else 0], v[1 if k == 2 else 2])


MIDDLE = -0.424                          # the steering wheel's rim on its column
LAYOUTS = {'WHEEL__lugs': open_lugs, 'WHEEL__rim': lambda o: round_about(o, 1), 'WHEEL__tire': lambda o: round_about(o, 1),
           'SWHEEL__rim': lambda o: round_about(o, 0, 0.211), 'Roof__top': flat_on, 'Roof__back': flat_on}


# ---- baking ------------------------------------------------------------------------------------------------

def maps(o, size):
    """For every texel used: place and direction (game's axes), and the number of the part."""
    me = o.data
    me.calc_loop_triangles()
    n = len(me.loop_triangles)
    loops = np.empty(n * 3, np.int32)
    me.loop_triangles.foreach_get('loops', loops)
    poly = np.empty(n, np.int32)
    me.loop_triangles.foreach_get('polygon_index', poly)
    vi = np.empty(len(me.loops), np.int32)
    me.loops.foreach_get('vertex_index', vi)
    co = np.empty(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get('co', co)
    uv = np.empty(len(me.loops) * 2, np.float32)
    me.uv_layers.active.data.foreach_get('uv', uv)
    nr = np.empty(len(me.loops) * 3, np.float32)
    me.corner_normals.foreach_get('vector', nr)
    part = np.empty(len(me.polygons), np.int32)
    me.attributes['part'].data.foreach_get('value', part)
    P = co.reshape(-1, 3)[vi[loops]].reshape(-1, 3, 3)
    U = uv.reshape(-1, 2)[loops].reshape(-1, 3, 2) * size - 0.5
    N = nr.reshape(-1, 3)[loops].reshape(-1, 3, 3)
    pos, nrm, ids = np.zeros((size, size, 3), np.float32), np.zeros((size, size, 3), np.float32), np.full((size, size), -1, np.int32)
    for t in range(n):
        u = U[t]
        lo, hi = np.floor(u.min(0)).astype(int) - 1, np.ceil(u.max(0)).astype(int) + 2
        lo, hi = np.maximum(lo, 0), np.minimum(hi, size)
        e1, e2 = u[1] - u[0], u[2] - u[0]
        det = e1[0] * e2[1] - e1[1] * e2[0]
        if abs(det) < 1e-9 or (hi <= lo).any():
            continue
        x, y = np.meshgrid(np.arange(lo[0], hi[0]), np.arange(lo[1], hi[1]))
        dx, dy = x - u[0, 0], y - u[0, 1]
        s, r = (dx * e2[1] - dy * e2[0]) / det, (dy * e1[0] - dx * e1[1]) / det
        # half a texel past the edges, so that no seam is left open
        g = 0.5 * np.array([np.hypot(*(e2 - e1)), np.hypot(*e2), np.hypot(*e1)]) / abs(det)
        ok = (1 - s - r > -g[0]) & (s > -g[1]) & (r > -g[2])
        x, y, s, r = x[ok], y[ok], s[ok, None], r[ok, None]
        pos[y, x] = P[t, 0] * (1 - s - r) + P[t, 1] * s + P[t, 2] * r
        nrm[y, x] = N[t, 0] * (1 - s - r) + N[t, 1] * s + N[t, 2] * r
        ids[y, x] = part[poly[t]]
    nrm /= np.maximum(np.linalg.norm(nrm, axis=2), 1e-6)[..., None]
    turn = lambda v: np.stack((-v[..., 1], v[..., 2], v[..., 0]), -1)      # noqa: E731
    return turn(pos), turn(nrm), ids


def plain_normals(o):
    """A copy of `o` that looks the same without normals of its own (cut open at the sharp edges): with them the baked shade has
    false dark places, such as on the lid of one wheel box."""
    c = o.copy()
    c.data = o.data.copy()
    bpy.context.collection.objects.link(c)
    n = [x.vector.copy() for x in c.data.corner_normals]
    bm = bmesh.new()
    bm.from_mesh(c.data)
    at = lambda l: {l.vert.index: n[l.index], l.link_loop_next.vert.index: n[l.link_loop_next.index]}      # noqa: E731
    cut = []
    for e in bm.edges:
        if len(e.link_loops) == 2:
            p, q = (at(l) for l in e.link_loops)
            if any(p[k].dot(q[k]) < 0.9999 for k in p):
                cut.append(e)
    bmesh.ops.split_edges(bm, edges=cut)
    bm.to_mesh(c.data)
    bm.free()
    for x in bpy.context.selected_objects:
        x.select_set(False)
    c.select_set(True)
    bpy.context.view_layer.objects.active = c
    bpy.ops.mesh.customdata_custom_splitnormals_clear()
    c.data.set_sharp_from_angle(angle=math.pi)
    return c


def shade_map(o, size, samples=32):
    """How open each place is, 0 to 1, within half a metre."""
    whole = o
    if MENDED:
        o = plain_normals(o)
        whole.hide_render = True
    S = bpy.context.scene
    S.render.engine = 'CYCLES'
    S.cycles.samples = samples
    S.cycles.use_denoising = False
    S.world = S.world or bpy.data.worlds.new('w')
    S.world.light_settings.distance = 0.5
    im = bpy.data.images.new('ao', size, size, float_buffer=True)
    m = bpy.data.materials.new('ao')
    m.use_nodes = True
    t = m.node_tree.nodes.new('ShaderNodeTexImage')
    t.image = im
    m.node_tree.nodes.active = t
    o.data.materials.clear()
    o.data.materials.append(m)
    o.data.polygons.foreach_set('material_index', [0] * len(o.data.polygons))
    for x in bpy.context.selected_objects:
        x.select_set(False)
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.bake(type='AO', margin=4)
    px = np.empty(size * size * 4, np.float32)
    im.pixels.foreach_get(px)
    px = px.reshape(size, size, 4)[..., 0]
    for ax in (0, 1):
        px = (np.roll(px, 1, ax) + 2 * px + np.roll(px, -1, ax)) / 4
    if o is not whole:
        bpy.data.objects.remove(o)
        whole.hide_render = False
    return np.clip(px, 0, 1)


def sharp_edges(o):
    """Convex edges of more than 25 degrees, as two arrays of points in the game's axes."""
    bm = bmesh.new()
    bm.from_mesh(o.data)
    A = [(tuple(e.verts[0].co), tuple(e.verts[1].co)) for e in bm.edges
         if len(e.link_faces) == 2 and e.is_convex and e.calc_face_angle(0) > math.radians(25) and e.calc_length() > 1e-4]
    bm.free()
    A = np.array(A)
    turn = lambda v: np.stack((-v[..., 1], v[..., 2], v[..., 0]), -1)      # noqa: E731
    return turn(A[:, 0]), turn(A[:, 1])


def letters(text, height=96):
    """`text` as a picture of 0 and 1, from Blender's own font."""
    c = bpy.data.curves.new('t', 'FONT')
    c.body = text
    c.space_character = 1.12
    o = bpy.data.objects.new('t', c)
    bpy.context.scene.collection.objects.link(o)
    me = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    P = np.array([v.co[:2] for v in me.vertices])
    lo, hi = P.min(0), P.max(0)
    k = height / (hi[1] - lo[1])
    P = (P - lo) * k
    im = np.zeros((height, int((hi[0] - lo[0]) * k) + 1), np.float32)
    me.calc_loop_triangles()
    for t in me.loop_triangles:
        u = P[list(t.vertices)]
        x, y = np.meshgrid(np.arange(int(u[:, 0].min()), min(int(u[:, 0].max()) + 2, im.shape[1])),
                           np.arange(int(u[:, 1].min()), min(int(u[:, 1].max()) + 2, height)))
        side = [(u[(i + 1) % 3, 0] - u[i, 0]) * (y - u[i, 1]) - (u[(i + 1) % 3, 1] - u[i, 1]) * (x - u[i, 0]) for i in range(3)]
        inside = ((side[0] >= 0) & (side[1] >= 0) & (side[2] >= 0)) | ((side[0] <= 0) & (side[1] <= 0) & (side[2] <= 0))
        im[y[inside], x[inside]] = 1
    bpy.data.objects.remove(o)
    return im


# ---- painting ----------------------------------------------------------------------------------------------
def finish(px, used, mask, name, mean):
    px = b.bled(px, used, 12)
    soft = px.copy()
    for ax in (0, 1):
        soft = (np.roll(soft, 1, ax) + 2 * soft + np.roll(soft, -1, ax)) / 4
    px = np.clip(px + 0.3 * (px - soft), 0, 1)
    w = (0.299, 0.587, 0.114)
    if mean:
        for _ in range(8):
            k = mean / (px @ w)[mask].mean()
            px = px * k / (1 + (k - 1) * px)
    lum = (px @ w)[mask]
    print('%s: mean %.2f p5 %.2f p95 %.2f (%.0f%% of the texture used)' % (name, lum.mean(), *np.percentile(lum, (5, 95)), 100 * mask.mean()))
    return px


def texture(o, names, name, a, how=painted):
    mean = a.jeep.bright[name]
    # the small textures are painted at twice their size: the number on the bonnet stays readable
    more = 2 if name in (FAR, BURNT) and SIZES[name] <= 1024 else 1
    size = SIZES[name] * more
    pos, nrm, ids = maps(o, size)
    used = ids >= 0
    ao = shade_map(o, size)
    p = pos[used].astype(float)
    # moving parts back to their own frames
    away = np.round(p[:, 2] / AWAY).astype(int)
    level = np.array([x[2] for x in names])
    lv = level[ids[used]]
    p[:, 2] -= away * AWAY
    p[:, 0] += lv * AWAY
    A, B = sharp_edges(o)
    k, e_lv = np.round(A[:, 2] / AWAY).astype(int), np.round(-A[:, 0] / AWAY).astype(int)
    d = np.full(len(p), 0.008, np.float32)
    for i, j in {(int(i), int(j)) for i, j in zip(away, lv)}:
        q, e = (away == i) & (lv == j), (k == i) & (e_lv == j)
        if e.any():
            back = np.array((-j * AWAY, 0, i * AWAY))
            d[q] = surf.near(p[q], A[e] - back, B[e] - back, 0.008)[0]
    keep = {} if a.jeep.surface and name in SURFACES else None
    colour = how(p, nrm[used].astype(float), ids[used], names, ao[used].astype(float), d.astype(float), surf.par(paint.noise), letters, a.jeep.look, *(() if keep is None else (keep,)))
    px = np.zeros((size, size, 3))
    px[used] = np.clip(colour / 255, 0, 1)
    if more > 1:
        n = size // more
        weight = used.reshape(n, more, n, more).sum((1, 3))
        px = px.reshape(n, more, n, more, 3).sum((1, 3)) / np.maximum(weight, 1)[..., None]
        used = weight > 0
    name = a.jeep.maps[name]
    px = finish(px, used, used, name, mean)
    b.save_bmp(px, os.path.join(a.out, 'Maps', name))
    if keep:
        surface(o, used, keep, os.path.join(a.out, 'Maps', name[:-4]))


def surface(o, used, keep, path, known=None):
    """PATH_normal.dds and PATH_specular.dds from what `painted` kept: relief in metres, the highlight's colour and its gloss (0 to 1).
    `known`: what surface_maps.frames gave for `o`."""
    size = used.shape[0]
    q = np.zeros((size, size, 5), 'f4')
    q[used] = np.concatenate((keep['relief'][:, None], keep['light'], keep['gloss'][:, None]), 1)
    q = b.bled(q, used, 4)                              # (a step at a piece's end would be a slope)
    known = known or surface_maps.frames(o, size)
    bent = surface_maps.bend(o, known[0][..., :3], q[..., 0], known) * used[..., None]
    every = b.bled(np.concatenate((bent, q[..., 1:]), 2), used, 12)
    surface_maps.save(path, every[..., :2], np.clip(every[..., 2:5], 0, 1), np.clip(every[..., 5], 0, 1), SMALLER)
    print('%s: highlight %.2f, gloss %.2f, bent %.0f%% of the texels by more than 5 degrees' % (
        os.path.basename(path), q[used][:, 1:4].mean(), q[used][:, 4].mean(), 100 * (np.hypot(*bent[used].T) > 0.087).mean()))


# ---- the model ---------------------------------------------------------------------------------------------

def arrays(o, names):
    """{(frame, level): (points, normals, uv, triangles)} in the game's axes, moving parts about their own frame."""
    me = o.data
    me.calc_loop_triangles()
    part = [v.value for v in me.attributes['part'].data]
    uv, nr = me.uv_layers.active.data, me.corner_normals
    out, tally = {}, []
    for t in me.loop_triangles:
        name, _, lv = names[part[t.polygon_index]]
        frame = name.split('__')[0]
        index, V, F = out.setdefault((frame, lv), ({}, [], []))
        shift = AWAY * (1 + MOVING.index(frame)) if frame in MOVING else 0.0
        tri = []
        for l in t.loops:
            v = me.loops[l].vertex_index
            n = nr[l].vector
            key = (v, round(n.x, 2), round(n.y, 2), round(n.z, 2), round(uv[l].uv.x, 5), round(uv[l].uv.y, 5))
            if key not in index:
                tally.append((part[t.polygon_index], key))
                index[key] = len(V)
                c = me.vertices[v].co
                V.append((AWAY * lv - c.y, c.z, c.x - shift, -n.y, n.z, n.x, uv[l].uv.x, 1 - uv[l].uv.y))
            tri.append(index[key])
        if len(set(tri)) == 3:
            F.append(tri[::-1])
    if os.environ.get('JEEP_COUNT'):
        n = {}
        for (part_no, _), in {((q, k),) for q, k in tally}:
            n[names[part_no][0]] = n.get(names[part_no][0], 0) + 1
        print('  by part', sorted(((c, x) for x, c in n.items()), reverse=True))
    return {k: (np.array(V), np.array(F)) for k, (_, V, F) in out.items()}


def packed(V, F, turn=None, place=None):
    """Vertices and faces as the file has them. `turn`: a 3x3 matrix (rows are the new axes); `place`: the frame's (axes, position)."""
    p, n = V[:, :3], V[:, 3:6]
    if turn is not None:
        p, n = p @ turn, n @ turn
    if place is not None:
        axes, at = np.array(place[0]), np.array(place[1])
        inv = np.linalg.inv(axes)
        p, n = (p - at) @ inv, n @ axes.T
    n = n / np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None]
    data = np.hstack((p, n, V[:, 6:])).astype('<f4').tobytes()
    return data, F.astype('<u2').tobytes()


def tiny(material):
    v = [(0, 0, 0), (0.0001, 0, 0), (0, 0.0001, 0)]
    return {'distance': 0.0, 'unk': 0, 'vertices': b''.join(struct.pack('<8f', *p, 0, 0, 1, 0, 0) for p in v),
            'groups': [{'faces': struct.pack('<3H', 0, 1, 2), 'material': material}]}


def half_turn(degrees):
    return np.diag((-1.0, 1.0, -1.0)) if degrees else np.eye(3)


def source_of(frame):
    """Where a frame's mesh comes from: (the source's frame, how it is turned, whether it stands in the vehicle)."""
    if frame in WHEELS:
        return 'WHEEL', half_turn(WHEELS[frame]), None
    if frame == 'kolo':                                    # its outside (the vehicle's left, -x) turned to the rear (-z)
        return 'WHEEL', np.array(((0.0, 0, 1), (0, 1, 0), (-1.0, 0, 0))), (0.334, 0.843, -1.703)
    if frame in ('AXIS00', 'AXIS01'):
        return 'AXLE', np.eye(3), None
    if frame in ('Diferak01', 'Diferak02'):
        return 'DIFF', np.eye(3), None
    if frame == 'SWHEEL':
        return 'SWHEEL', np.eye(3), None
    return frame, np.eye(3), 'vehicle'


def assembled(donor, sets, world, metres, kept, wheel):
    """The donor with new meshes, except for the frames `kept`. `sets`: [(arrays, material number)]."""
    model = copy.deepcopy(donor)
    new = {}
    for arr, material in sets:
        for (frame, lv), (V, F) in arr.items():
            new.setdefault(frame, {}).setdefault(lv, []).append((V, F, material))
    used = set()
    for i, f in enumerate(model['frames']):
        name = f['name']
        if not f.get('lods') or name in kept or name.startswith('BILLBOARD'):
            continue
        src, turn, where = source_of(name)
        turn = turn * wheel if src == 'WHEEL' else turn        # (packed() makes the normals 1 long again)
        levels = new[src]
        used.add(src)
        lods = []
        for lv in sorted(levels):
            verts, groups, n = b'', [], 0
            for V, F, material in levels[lv]:
                if where == 'vehicle':
                    v, q = packed(V, F, place=world[i])
                elif where:
                    W = V.copy()
                    W[:, :3] = V[:, :3] @ turn + where
                    W[:, 3:6] = V[:, 3:6] @ turn
                    v, q = packed(W, F, place=world[i])
                else:
                    v, q = packed(V, F, turn=turn)
                q = (np.frombuffer(q, '<u2') + n).astype('<u2').tobytes()
                verts, n = verts + v, n + len(V)
                groups.append({'faces': q, 'material': material})
            assert n < 65535
            lods.append({'distance': metres[lv] ** 2, 'unk': 0, 'vertices': verts, 'groups': groups})
        if lods[-1]['distance']:
            lods.append(tiny(groups[0]['material']))
        f['lods'] = lods
    print('  frames without a use:', sorted(set(new) - used) or 'none')
    return model


def report(model):
    total = [0] * max(len(f.get('lods') or []) for f in model['frames'])
    for f in model['frames']:
        for i, l in enumerate(f.get('lods') or []):
            total[i] += len(l['vertices']) // 32
    big = sorted(((len(f['lods'][0]['vertices']) // 32, f['name']) for f in model['frames'] if f.get('lods')), reverse=True)[:8]
    print('  vertices by level', total, 'largest', big)


SLUMPED = {'Vzpera01': (-1.172, math.radians(-46)), 'Vzpera02': (-1.208, math.radians(27))}       # the place each turns on, and how far


def dented(o):
    """What the bang and the fire leave of a panel: buckled sheets, the bonnet sprung, the windscreen frame bent back."""
    frame, part = o['part'].split('__')
    side = AWAY * o['level']
    for v in o.data.vertices:
        c = v.co
        q = np.array([[c.x, c.y - side, c.z]])
        w = [float(paint.noise(q, 7, 30 + i)[0]) - 0.5 for i in range(3)]
        much = {'Object03': 0.05, 'Line40': 0.05, 'Line43': 0.05, 'Box09': 0.025, 'Box02': 0.02, 'Mesh10': 0.02, 'Mesh12': 0.02,
                'Kondenz00': 0.03, 'kanyst13': 0.03, 'kanyst15': 0.03}.get(frame, 0.0)
        if part in ('tub', 'cowl', 'dash', 'rim', 'boxes', 'can', 'bows'):
            much = 0.045 * min(1.0, max(0.0, (c.z - 0.42) / 0.25))
        c.x, c.y, c.z = c.x + w[0] * much, c.y + w[1] * much, c.z + w[2] * much
        if frame == 'Object03':
            c.z += 0.10 * max(0.0, (c.x - 0.85) / 0.65) ** 2 + 0.03 * math.sin(3 * (c.y - side))
        if frame == 'Box09' and c.z > 0.93:
            c.x -= 0.28 * (c.z - 0.93)
        if frame in SLUMPED:                                       # the hood's bows, with nothing to hold them any more
            at, by = SLUMPED[frame]
            x, z = c.x - at, c.z - 0.846
            c.x, c.z = at + x * math.cos(by) - z * math.sin(by), 0.846 + x * math.sin(by) + z * math.cos(by)


def meshes_only(model, left_out=()):
    """Without the points and the lamps' glow: the game takes only the wreck's meshes, by their names."""
    frames = model['frames']
    keep = set()
    for i, f in enumerate(frames, 1):
        if f.get('lods') and not f['name'].startswith('BILLBOARD') and f['name'] not in left_out:
            while i:
                keep.add(i)
                i = frames[i - 1]['parent']
    new = {old: k for k, old in enumerate(sorted(keep), 1)}
    new[0] = 0
    model['frames'] = [dict(frames[i - 1], parent=new[frames[i - 1]['parent']]) for i in sorted(keep)]
    return model


SHEETS = ('telo__tub', 'telo__grille', 'Object03__bonnet')      # of a light wreck, from the second level


def thinned(o, share):
    """`o` with about that share of its faces, for small things that have no simpler level."""
    m = bmesh.new()
    m.from_mesh(o.data)
    bmesh.ops.remove_doubles(m, verts=m.verts, dist=0.0002)
    m.to_mesh(o.data)
    m.free()
    d = o.modifiers.new('thin', 'DECIMATE')
    d.ratio = share
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.modifier_apply(modifier=d.name)


def wreck(a, donor, world, material, work):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    parts = parts_of(a, 1, work, 'w')
    if a.jeep.light:                                       # the big sheets of the second level, the rest of the third; the far one is the fourth
        rest = [(o, lv) for lv in (2, 3) for o in parts_of(a, lv, work, 'w')]
        third = {o['part'].split('__')[0] for o, lv in rest if lv == 2}
        for o in [o for o in parts if o['part'] not in SHEETS and o['part'].split('__')[0] in third] + [o for o, lv in rest if lv == 2 and o['part'] in SHEETS]:
            (parts if o in parts else rest).remove(o if o in parts else (o, 2))
            bpy.data.objects.remove(o)
        for o, lv in rest:
            o['level'] = lv - 1
            o.data.transform(Matrix.Translation((0, -AWAY, 0)))
            parts.append(o)
    have = {o['part'].split('__')[0] for o in parts}
    extra = parts_of(a, 0, work, 'w')
    for o in extra:                                        # small things that have a near level only
        if o['part'].split('__')[0] in have or o['part'].split('__')[0] in MOVING:
            bpy.data.objects.remove(o)
        else:
            o['level'] = 1
            o.data.transform(Matrix.Translation((0, AWAY, 0)))
            parts.append(o)
    if not a.jeep.light:
        parts += parts_of(a, 2, work, 'w') + parts_of(a, 3, work, 'w')
    gone = ('cushion', 'pad', 'flap', 'mirrorglass', 'lampglass', 'lenses', 'wipers', 'canstrap', 'rearcushion', 'rearback', 'toolhandles', 'blocks',
            'bedroll', 'net', 'rollstraps', 'strap', 'compass', 'hose')
    if a.jeep.light:
        gone += ('gauges', 'knobs', 'brackets', 'horns', 'loops', 'straps', 'handles', 'grab', 'dashlamps', 'pintle', 'airfilter', 'battery', 'manifold', 'knob', 'lids', 'ribs', 'tailglass', 'canrack', 'glovebox', 'markers')
    left = []
    for o in parts:
        if o['part'].split('__')[1] in gone or o['part'].split('__')[0] in a.jeep.hood:
            bpy.data.objects.remove(o)
        else:
            left.append(o)
    for o in left:
        if a.jeep.light and o['part'].split('__')[1] in ('springs', 'shafts', 'engine', 'can', 'cantop', 'carrier', 'spokes', 'hub', 'lamprings', 'grillerim', 'tank', 'radiator', 'mirror', 'arms'):
            thinned(o, 0.35)
        if o['part'].split('__')[0] not in MOVING:
            dented(o)
    o, names = together(seen_only(left), 'wreck')
    layout(o, 0.0022)
    arr = arrays(o, names)
    texture(o, names, BURNT, a, burnt)
    model = assembled(donor, [(arr, material)], world, (0, 24.0, 0.0) if a.jeep.light else (0, 16.0, 34.0, 0.0), a.jeep.panes + a.jeep.gun + a.jeep.hood, a.jeep.wheel)
    for f in model['frames']:
        if f['name'] in a.jeep.panes:                              # the panes are gone
            # Each with a material of its own: a pane that cracks changes its material's texture, and with it all else that has that material.
            model['materials'].append(dict(model['materials'][material - 1]))
            f['lods'] = [tiny(len(model['materials']))]
        if f['name'] in a.jeep.hood:                               # and so is the cloth
            f['lods'] = [tiny(material)]
    model = meshes_only(h.without_unused_materials(model), a.jeep.gun)
    report(model)
    h.save(model, os.path.join(a.out, 'Models', 'c' + a.jeep.model + '.4ds'))


def main():
    global MENDED, SMALLER
    MENDED = True
    p = argparse.ArgumentParser()
    p.add_argument('--source', required=True)
    p.add_argument('--game', required=True)
    p.add_argument('--out', required=True)
    p.add_argument('--jeep', default='us', choices=sorted(JEEPS))
    p.add_argument('--stage', default='near,far,wreck,model', help='the first three can run at the same time')
    p.add_argument('--draft', action='store_true', help='textures of half the size')
    a = p.parse_args(sys.argv[sys.argv.index('--') + 1:])
    a.stage, a.jeep = a.stage.split(','), JEEPS[a.jeep]
    SMALLER = a.jeep.smaller
    if a.draft:
        SIZES.update({k: v // 2 for k, v in SIZES.items()})
    work = os.path.join(a.out, 'work')
    for d in (work, os.path.join(a.out, 'Models'), os.path.join(a.out, 'Maps')):
        os.makedirs(d, exist_ok=True)
    donor = h.load(os.path.join(a.game, a.jeep.model + '.4ds'))
    world = vehicle_check.VehicleChecker.matrices(donor['frames'])
    plain = donor['materials'][0]
    n = len(donor['materials'])
    donor['materials'] += [b.textured(plain, a.jeep.maps[x]) for x in (BODY, MECH, FAR, BURNT, HOOD)]
    SIZES[FAR] = a.jeep.far // (2 if a.draft else 1)
    paint_on_body = ('OliveDrab', 'Inside')
    mech_frames = ('WHEEL', 'SWHEEL', 'AXLE', 'DIFF')

    if 'near' in a.stage:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        parts = seen_only(parts_of(a, 0, work))

        def is_body(o):
            return o['paint'] in paint_on_body and o['part'].split('__')[0] not in mech_frames and \
                not o['part'].startswith(('telo__can', 'Line44', 'Loft12', 'telo__lamprings', 'telo__markers', 'telo__rearframe'))

        hood = [o for o in parts if o['part'].split('__')[0] in a.jeep.hood]
        parts = [o for o in parts if o not in hood]
        others = [o for o in parts if not is_body(o)]
        body, one = together([o for o in parts if is_body(o)], 'body')
        mech, two = together(others, 'mech')
        layout(body, 0.0016)
        layout(mech, 0.0016)
        near = [arrays(body, one), arrays(mech, two)]
        if hood:
            hood, three = together(hood, 'hood')
            layout(hood, 0.0016)
            near.append(arrays(hood, three))
        np.save(os.path.join(work, 'near.npy'), np.array(near, dtype=object), allow_pickle=True)
        texture(body, one, BODY, a)
        texture(mech, two, MECH, a)
        if hood:
            texture(hood, three, HOOD, a)
    if 'far' in a.stage:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        far, names = together(seen_only([o for lv in (1, 2, 3) for o in parts_of(a, lv, work)]), 'far')
        layout(far, 0.0022)
        np.save(os.path.join(work, 'far.npy'), [arrays(far, names)], allow_pickle=True)
        texture(far, names, FAR, a)
    if 'wreck' in a.stage:
        wreck(a, donor, world, n + 4, work)
    if 'model' in a.stage:
        near, far = (np.load(os.path.join(work, x + '.npy'), allow_pickle=True) for x in ('near', 'far'))
        sets = [(near[0], n + 1), (near[1], n + 2), (far[0], n + 3)] + [(x, n + 5) for x in near[2:]]
        model = h.without_unused_materials(assembled(donor, sets, world, METRES, a.jeep.panes + a.jeep.gun, a.jeep.wheel))
        report(model)
        h.save(model, os.path.join(a.out, 'Models', a.jeep.model + '.4ds'))


if __name__ == '__main__':
    main()
