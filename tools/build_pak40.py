"""Builds the PaK 40, the game's 7.5 cm anti-tank gun (item 259), anew under the names of the stock files:

    la_Pak40              the gun, five levels
    la_Pak40_f00_00.5DS   a shot: the barrel runs back in its cradle and out again, the breech opens and throws the case out
    Cla_Pak40             the wreck

    blender -b --factory-startup -P tools/build_pak40.py -- --glb DIR --game DIR --out DIR [--size N] [--stage paint,gun] [--maps]

--glb   holds PaK40_0.glb, PaK40_1.glb, PaK40_2.glb, PaK40_3.glb: levels of detail from tools/pak40_source.py and Sculta
--game  the stock la_Pak40.4ds, la_Pak40_f00_00.5DS and .4ds, Cla_Pak40.4ds (SabreSquadron.dta)
--out   gets Models/, Maps/la_pak40n*.bmp, and the painted levels as paint_*.blend, which the stage "gun" reads
--maps  also writes the pictures' normal and specular maps for OpenHD2 (the far levels': the specular map only; the wreck's: none)

The sources stand on the ground, x ahead from the axle, y to the left, millimetres, the gun level. The game's frames:

    HORT00              turns the whole gun, wheels and trails too, as the stock one does
      Horizontal_00     shield, upper and lower carriage
      Kolo00, Kolo01    the wheels, left and right (one mesh, turned about)
      Vzpera00, 01      the trails; their SPECCOLL boxes keep vehicles off
      VERT00            the trunnions
        Vertical_00     the cradle: tilts, does not recoil
        BARREL00_00     barrel, breech and brake; below it pakzaver, the breech block, and paknaboj, the case
"""
import argparse
import math
import os
import re
import struct
import sys
import time

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_m1919 as m          # noqa: E402
import build_mg34 as b           # noqa: E402
import hd2_4ds as h              # noqa: E402
import hd2_5ds as h5             # noqa: E402
import pak40_paint as paint      # noqa: E402
import surface_maps              # noqa: E402
from recess import recess        # noqa: E402

AXLE = -0.289                                # where the stock gun's axle stands, ahead of the model's origin
TRUNNION = (-0.310, 0.930)                   # source x, z
HINGE = (-0.400, 0.452, 0.470)               # the left trail's
DISTANCES = (8.0, 20.0, 45.0, 110.0, 0.0)
FAR = {3: 0.36}                              # levels made from a source's: shares of its triangles
SOURCES = (0, 1, 2, 2, 3)                    # the sources of the five levels
BODIES = (('barrel',), ('cradle',), ('upper', 'shield', 'lower', 'wheel', 'trail_l', 'trail_r'))     # what moves against each other
PAGES = {0: (('barrel',), ('shield',), ('cradle', 'upper'), ('lower', 'wheel', 'trail_l', 'trail_r'))}
SIZES = {0: 2048, 1: 2048, 2: 1024, 3: 512, 4: 256}
BLOCK = ('breech_block', 'breech_face')
ALONE = ('block', 'case')                    # they show themselves in a shot
LOW = ('lower', 'wheel', 'trail_l', 'trail_r')
FRAME = {'barrel': 'BARREL00_00', 'cradle': 'Vertical_00', 'upper': 'Horizontal_00', 'shield': 'Horizontal_00', 'lower': 'Horizontal_00',
         'wheel': 'Kolo00', 'trail_l': 'Vzpera00', 'trail_r': 'Vzpera01', 'block': 'pakzaver', 'case': 'paknaboj'}


def options():
    p = argparse.ArgumentParser()
    p.add_argument('--glb', required=True)
    p.add_argument('--game', required=True)
    p.add_argument('--out', required=True)
    p.add_argument('--size', type=int, default=0, help='all textures this large, for a quick look')
    p.add_argument('--stage', default='paint,gun')
    p.add_argument('--maps', action='store_true', help='with the stage paint: also the normal and specular maps for OpenHD2')
    p.add_argument('--levels', default='0,1,2,3,4')
    p.add_argument('--pages', default='0,1,2,3', help='of level 0: each can be painted by a run of its own, side by side')
    a = p.parse_args(sys.argv[sys.argv.index('--') + 1:])
    a.levels, a.pages = ([int(v) for v in s.split(',')] for s in (a.levels, a.pages))
    for d in ('Models', 'Maps'):
        os.makedirs(os.path.join(a.out, d), exist_ok=True)
    return a


# ---- the levels --------------------------------------------------------------------------------------------

def load(a, number):
    """[(group, part, object)] of a source level, in metres, places applied."""
    b.reset()
    bpy.ops.import_scene.gltf(filepath=os.path.join(a.glb, 'PaK40_%d.glb' % number))
    parts = []
    for o in [o for o in bpy.context.scene.objects if o.type == 'MESH']:
        group = re.sub(r'\.\d+$', '', o.parent.name)
        name = re.sub(r'\.\d+$', '', o.name)
        o.data = o.data.copy()
        o.data.transform(o.matrix_world)
        o.parent, o.matrix_world = None, Matrix()
        parts.append(['block' if name in BLOCK else group, name, o])
    for o in [o for o in bpy.context.scene.objects if o.type != 'MESH']:
        bpy.data.objects.remove(o)
    return parts


def dress(parts):
    """The materials' names by place: what the paint needs to know and the source does not say."""
    for group, name, o in parts:
        slot = o.data.materials[0].name.split('.')[0]
        if slot == 'PakPaint':
            slot = 'LowPaint' if group in LOW else 'Barrel' if group == 'barrel' else slot
        if name == 'sight_drum':
            slot = 'Dial'
        me = o.data
        me.materials.clear()
        for n in [slot] + (['Inside', 'Rails'] if name == 'cradle' else []):
            me.materials.append(bpy.data.materials.get('=' + n) or bpy.data.materials.new('=' + n))
        for p in me.polygons:
            x, y, z = p.center * 1000
            n = p.normal
            p.material_index = 0 if name != 'cradle' else 2 if z > 789 else 1 if abs(y) < 107 and 650 < z < 782 and (n.z > .1 or n.y * y < -.1) else 0


def weld(o):
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-5)
    bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=2e-5)
    bm.to_mesh(o.data)
    bm.free()


def drop_hidden(parts, wanted, rays=32, rims=False):
    """Removes the faces of the groups `wanted` that no one can see from outside the body they move with.
    `rims`: looks along the edges too. A face that shows only a narrow rim, as the end of a tube around a thinner one, is lost without it."""
    spiral = math.pi * (3 - math.sqrt(5))
    ways = []
    for i in range(rays):
        z = (i + .5) / rays
        r = math.sqrt(1 - z * z)
        ways.append((r * math.cos(spiral * i), r * math.sin(spiral * i), z))
    dropped = total = 0
    for body in BODIES:
        members = [(g, o) for g, _, o in parts if g in body or (g in ALONE and 'barrel' in body)]
        points, faces = [], []
        for _, o in members:
            k = len(points)
            points += [v.co.copy() for v in o.data.vertices]
            faces += [[k + i for i in p.vertices] for p in o.data.polygons]
        if 'wheel' in body:                                  # the right wheel
            for g, o in members:
                if g == 'wheel':
                    k = len(points)
                    points += [Vector((-v.co.x, -v.co.y, v.co.z)) for v in o.data.vertices]
                    faces += [[k + i for i in p.vertices] for p in o.data.polygons]
        tree = BVHTree.FromPolygons(points, faces)

        def seen(q, n):
            t = n.orthogonal().normalized()
            u = n.cross(t)
            return any(tree.ray_cast(q + n * 1e-4, t * x + u * y + n * z, 8.0)[0] is None for x, y, z in ways)
        for g, o in members:
            if g in ALONE or g not in wanted:
                continue
            me, gone = o.data, []
            def rim(p):
                corners = [me.vertices[i].co for i in p.vertices]
                for i, q in enumerate(corners):
                    along = q - corners[i - 1]
                    inwards = p.normal.cross(along).normalized()
                    for t in (.06, .28, .5, .72, .94):
                        yield corners[i - 1] + along * t + inwards * 3e-4

            for p in me.polygons:
                c, n = p.center, p.normal
                if (not seen(c, n) and not any(seen(c.lerp(me.vertices[i].co, .85), n) for i in p.vertices)
                        and not (rims and any(seen(q, n) for q in rim(p)))):
                    gone.append(p.index)
            total += len(me.polygons)
            dropped += len(gone)
            if gone:
                bm = bmesh.new()
                bm.from_mesh(me)
                bm.faces.ensure_lookup_table()
                bmesh.ops.delete(bm, geom=[bm.faces[i] for i in gone], context='FACES')
                bm.to_mesh(me)
                bm.free()
    print('  hidden: %d of %d triangles' % (dropped, total), flush=True)


def lay_out(o, margin, shape):
    """As build_mg34.unwrap. `shape`: how exactly the islands are packed; CONCAVE takes forever with the shield's large plates."""
    bpy.ops.object.select_all(action='DESELECT')
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(72), island_margin=0, area_weight=0.0, correct_aspect=False)
    bpy.ops.uv.select_all(action='SELECT')
    bpy.ops.uv.average_islands_scale()
    bpy.ops.uv.pack_islands(rotate=True, margin_method='FRACTION', margin=margin, shape_method=shape)
    bpy.ops.object.mode_set(mode='OBJECT')


def surface(o, size, path, make=None, relief=True, plain=(), rounded=paint.ROUNDED):
    """PATH_normal.dds and PATH_specular.dds of a page, by its picture's own materials; without `relief` the specular map alone. That one is half as large: what
    it shows is soft. `plain`: boxes of the layout, two corners (u, v) each, with one colour for things without a layout of their own. A relief there would tilt all of them."""
    q = paint.bake_surface([o], size, make, relief, rounded)
    used, bent, how = q['used'], None, 'no normal map'
    every = b.bled(np.concatenate((q['light'], q['gloss'][..., None]), 2), used, 12)
    if relief:
        height = b.bled(q['height'][..., None], used, 4)[..., 0]            # (a step at a piece's end would be a slope)
        bent = surface_maps.bend(o, q['normal'], height) * used[..., None]
        for lo, hi in plain:
            (u0, v0), (u1, v1) = np.maximum(np.floor(np.array(lo) * size).astype(int) - 3, 0), np.ceil(np.array(hi) * size).astype(int) + 3
            bent[v0:v1, u0:u1] = 0
        how = 'bent %.0f%% of the texels by more than 5 degrees' % (100 * (np.hypot(*bent[used].T) > .087).mean())
        bent = b.bled(bent, used, 12)
    surface_maps.save(path, bent, every[..., :3], every[..., 3], 1 if relief else 0)
    print('%s: highlight %.2f (p95 %.2f), gloss %.2f, %s' % (os.path.basename(path), q['light'][used].mean(), np.percentile(q['light'][used].mean(1), 95),
                                                             q['gloss'][used].mean(), how), flush=True)


def paint_level(a, number):
    """One level as a file of its own: an object for each frame and page, laid out and painted."""
    start = time.time()
    parts = load(a, SOURCES[number])
    for _, _, o in parts:
        weld(o)
    pages = PAGES.get(number, (tuple(g for g in FRAME if g not in ALONE),))
    pages = [(k, page) for k, page in enumerate(pages) if number or k in a.pages]
    drop_hidden(parts, {g for _, page in pages for g in page})
    dress(parts)
    size = a.size or SIZES[number]
    done = []
    for k, page in pages:
        groups = list(page) + ([g for g in ALONE if number < 2 or g == 'block'] if 'barrel' in page else [])
        made = []
        groups = [g for g in groups if any(q == g for q, _, _ in parts)]
        for g in groups:
            o = b.join([o for q, _, o in parts if q == g], g)
            if number in FAR:
                b.decimate(o, FAR[number])
            b.shade(o, 40 if number < 2 else 55)
            tag = o.data.attributes.new('group', 'INT', 'FACE')
            tag.data.foreach_set('value', [groups.index(g)] * len(o.data.polygons))
            made.append(o)
        o = b.join(made, 'page%d' % k)
        o['groups'] = ' '.join(groups)
        print('  joined %.0f s' % (time.time() - start), flush=True)
        lay_out(o, 0.0012 if size > 1000 else 0.004, 'CONVEX' if 'shield' in page else 'CONCAVE')
        print('  laid out %.0f s' % (time.time() - start), flush=True)
        name = 'la_pak40n%s.bmp' % ('%d' % (k + 1) if number == 0 else 'abcd'[number - 1])
        o['texture'] = name
        own = [s.material for s in o.material_slots]
        b.save_bmp(paint.bake([o], size), os.path.join(a.out, 'Maps', name))
        if a.maps:
            for s, n in zip(o.material_slots, own):
                s.material = n
            surface(o, size, os.path.join(a.out, 'Maps', name[:-4]), relief=number == 0)
        print('  painted %.0f s' % (time.time() - start), flush=True)
        done.append(o)
    for o in list(bpy.data.objects):
        if o not in done:
            bpy.data.objects.remove(o)
    for o in done:
        for slot in o.material_slots:
            slot.material = None
    tail = '' if number or len(pages) == len(PAGES[0]) else '_' + '_'.join(str(k) for k, _ in pages)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(os.path.abspath(a.out), 'paint_%d%s.blend' % (number, tail)))
    area = sum(p.area for o in done for p in o.data.polygons)
    print('level %d: %d triangles, %.1f m2' % (number, sum(len(o.data.polygons) for o in done), area), flush=True)


# ---- places ------------------------------------------------------------------------------------------------
# Points and vectors are rows; a place is (3 x 3, position): point in the frame @ turn + position = point in the world.

def to_game(p):
    """Source metres (x ahead, y left, z up) -> the model's (x right, y up, z ahead)."""
    p = np.asarray(p, float)
    return np.stack([-p[..., 1], p[..., 2], p[..., 0] + AXLE], -1)


def turning(q):
    return np.array(h5.quat_matrix(q), float)


def pitch(degrees):
    """What is ahead goes up."""
    c, s = math.cos(math.radians(degrees)), math.sin(math.radians(degrees))
    return np.array(((1, 0, 0), (0, c, -s), (0, s, c)))


def roll(degrees):
    """The left side (-x) goes down."""
    c, s = math.cos(math.radians(degrees)), math.sin(math.radians(degrees))
    return np.array(((c, s, 0), (-s, c, 0), (0, 0, 1)))


def yaw(degrees):
    """What is ahead goes to the right."""
    c, s = math.cos(math.radians(degrees)), math.sin(math.radians(degrees))
    return np.array(((c, 0, -s), (0, 1, 0), (s, 0, c)))


def onto(a, c):
    """The smallest turn that brings direction `a` to `c`."""
    q = Vector(a).rotation_difference(Vector(c)).to_matrix()
    return np.array(q).T


def quat(turn):
    return tuple(float(v) for v in h5.matrix_quat([list(r) for r in turn]))


def place_of(frames, f):
    turn, pos = turning(f['rot']), np.array(f['pos'], float)
    if f['parent']:
        t, p = place_of(frames, frames[f['parent'] - 1])
        return turn @ t, pos @ t + p
    return turn, pos


def move_to(frames, f, turn, pos):
    """Sets the frame's own values so that it stands at a place in the world."""
    if f['parent']:
        t, p = place_of(frames, frames[f['parent'] - 1])
        turn, pos = turn @ t.T, (np.asarray(pos) - p) @ t.T
    f['rot'], f['pos'], f['scale'] = quat(turn), tuple(float(v) for v in pos), (1.0, 1.0, 1.0)


# ---- meshes ------------------------------------------------------------------------------------------------

class Level:
    """A painted level: for each group its triangles' corners (place, normal, uv), by texture."""

    def __init__(self, a, number):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        names = [n for n in sorted(os.listdir(a.out)) if re.fullmatch(r'paint_%d(_\d+)*\.blend' % number, n)]
        self.groups = {}
        for n in names:
            with bpy.data.libraries.load(os.path.join(os.path.abspath(a.out), n)) as (source, target):
                target.objects = [o for o in source.objects if o.startswith('page')]
            for o in target.objects:
                self.read(o)

    def read(self, o):
        me = o.data
        me.calc_loop_triangles()
        n, t = len(me.loops), len(me.loop_triangles)
        co, corner, normal, uv = np.empty(3 * len(me.vertices)), np.empty(n, int), np.empty(3 * n), np.empty(2 * n)
        loops, face, tag = np.empty(3 * t, int), np.empty(t, int), np.empty(len(me.polygons), int)
        me.vertices.foreach_get('co', co)
        me.loops.foreach_get('vertex_index', corner)
        me.corner_normals.foreach_get('vector', normal)
        me.uv_layers.active.data.foreach_get('uv', uv)
        me.loop_triangles.foreach_get('loops', loops)
        me.loop_triangles.foreach_get('polygon_index', face)
        me.attributes['group'].data.foreach_get('value', tag)
        normal, uv = normal.reshape(-1, 3), uv.reshape(-1, 2) * (1, -1) + (0, 1)
        every = np.concatenate([co.reshape(-1, 3)[corner], normal, uv], 1)[loops].reshape(t, 3, 8)
        for i, g in enumerate(o['groups'].split()):
            self.groups.setdefault(g, []).append((o['texture'], every[tag[face] == i]))

    def mesh(self, groups, place, metres, material, change=None, about=False):
        """A 4ds mesh level of `groups` for a frame at `place`. `material`: {texture: number}; `change`: a move in the world first;
        `about`: the right wheel."""
        turn, pos = place
        index, points, sets = {}, [], []
        for texture in sorted({t for g in groups for t, _ in self.groups.get(g, [])}):
            faces = []
            for corners in [c for g in groups for t, c in self.groups.get(g, []) if t == texture]:
                p, n = corners[..., :3], corners[..., 3:6]
                if about:
                    p, n = p * (-1, -1, 1), n * (-1, -1, 1)
                p, n = to_game(p), to_game(n) - to_game((0, 0, 0))
                if change:
                    p, n = p @ change[0] + change[1], n @ change[0]
                p, n = (p - pos) @ turn.T, n @ turn.T
                for q, d, e in zip(np.round(p, 5), np.round(n, 2), np.round(corners[..., 6:], 5)):
                    tri = []
                    for v in range(3):
                        key = (*q[v], *d[v], *e[v])
                        if key not in index:
                            index[key] = len(points)
                            points.append(struct.pack('<8f', *key))
                        tri.append(index[key])
                    if len(set(tri)) == 3:
                        faces.append(struct.pack('<3H', *reversed(tri)))      # (the game's space is mirrored)
            sets.append({'faces': b''.join(faces), 'material': material[texture]})
        assert len(points) < 65535
        return {'distance': metres * metres, 'unk': 0, 'vertices': b''.join(points), 'groups': sets}


def textures(levels):
    return sorted({t for l in levels for g in l.groups.values() for t, _ in g})


# ---- the gun -----------------------------------------------------------------------------------------------

BORE = 0.930
CAMERA, CAMERA_BEHIND = (-0.038, 1.147, -0.250), (-0.038, 1.440, -3.810)
MUZZLE, SHELL = 2.420, 2.030                 # ahead of the model's origin
SEAT = (-0.470, 0.0, -1.360)                 # the item has no gunner's pose of its own: he crouches as in !drep1.5DS
GRIPS = {'LWS': (-0.434, 0.770, -0.826), 'RWS': (-0.306, 0.740, -0.905)}
LEFT_HAND = (0.5, -0.5, -0.5, 0.5)           # its turn: from the side on the wheel's rear, the fingers ahead about the rim
# Aimed down, the cradle goes 16 cm below the lower shield's upper edge: tools/recess.py's figures for the room it needs.
RECESS = (-0.130, 0.130, 0.480, 0.660, 0.015, 0.13, 0.03)
SHOT = 26                                    # frames, 25 a second
# The barrel's way back; the hop of the whole gun about its spades (degrees, metres back); the eye's kick (degrees), on top of that.
RUN = ((0, 0), (1, .36), (2, .67), (3, .70), (4, .67), (6, .52), (8, .34), (10, .17), (12, .04), (13, 0), (SHOT, 0))
HOP = ((0, 0, 0), (1, .35, .014), (2, .75, .030), (3, .80, .034), (4, .62, .032), (6, .20, .024), (8, .0, .014), (11, 0, .004), (14, 0, 0), (SHOT, 0, 0))
KICK = ((0, 0), (1, .9), (2, 1.3), (3, .7), (4, .0), (5, -.35), (6, -.2), (8, .1), (10, 0), (SHOT, 0))
SPADES = -2.750
OPEN = ((0, 0), (10, 0), (12, .098), (22, .098), (24, 0), (SHOT, 0))                                     # the block, to the right
CASE = ((0, 0, 0, 0), (12, 0, 0, 0), (13, .42, 0, 0), (14, .95, .02, 4), (15, 1.28, .10, 16), (16, 1.52, .30, 40), (17, 1.68, .58, 74), (18, 1.78, .87, 92),
        (19, 1.86, .84, 88), (20, 1.92, .88, 90), (SHOT, 1.95, .88, 90))                                 # back, down, turned


def between(keys, frame):
    """The values at `frame` of ((frame, value, ...), ...)."""
    return [np.interp(frame, [k[0] for k in keys], [k[i] for k in keys]) for i in range(1, len(keys[0]))]


def rig(a):
    """The stock model with its frames moved to where the new gun has them, and the number of each frame."""
    model = h.load(os.path.join(a.game, 'la_Pak40.4ds'))
    frames = model['frames']
    by = {f['name']: f for f in frames}
    lying = {n: place_of(frames, by[n]) for n in by}
    move_to(frames, by['VERT00'], np.eye(3), to_game((TRUNNION[0], 0, BORE)))
    for n, p in (('CAMERAFPV', CAMERA), ('CAMERA3RD', CAMERA_BEHIND)):
        move_to(frames, by[n], np.eye(3), p)
    move_to(frames, by['BARREL00_00'], turning((0, math.sqrt(.5), math.sqrt(.5), 0)), (0, BORE, 0))
    for n, z in (('SHDUM00', MUZZLE), ('projectile', SHELL)):
        move_to(frames, by[n], lying[n][0], (0, BORE, z))
    move_to(frames, by['Vertical_00'], lying['Vertical_00'][0], (0, .720, -.640))
    move_to(frames, by['Horizontal_00'], np.eye(3), lying['Horizontal_00'][1])
    for n, side in (('Kolo00', 1), ('Kolo01', -1)):
        move_to(frames, by[n], lying[n][0], to_game((0, side * .875, .430)))
    move_to(frames, by['SEAT00'], np.eye(3), SEAT)
    for n, p in GRIPS.items():
        move_to(frames, by[n], turning(LEFT_HAND) if n == 'LWS' else lying[n][0], p)
    level = Level(a, 0)
    for n, coll, side in (('Vzpera00', 'SPECCOLL00', 1), ('Vzpera01', 'SPECCOLL01', -1)):
        hinge = to_game((HINGE[0], side * HINGE[1], HINGE[2]))
        points = to_game(np.concatenate([c[..., :3].reshape(-1, 3) for _, c in level.groups[FRAME_OF[n]]]))
        far = points[np.linalg.norm(points - hinge, axis=1) > 2.2].mean(0) - hinge
        was = np.array(by[coll]['pos']) @ lying[n][0]
        move_to(frames, by[n], lying[n][0] @ onto(was / np.linalg.norm(was), far / np.linalg.norm(far)), hinge)
        by[coll]['pos'] = tuple(v * 1.30 / np.linalg.norm(was) for v in by[coll]['pos'])
        by[coll]['scale'] = (*by[coll]['scale'][:2], 4.6)
    return model, by, level


FRAME_OF = {f: g for g, f in FRAME.items()}


def new_visual(frames, like, name, parent):
    f = dict(like)
    f.update(name=name, parent=frames.index(parent) + 1, params='' if isinstance(like.get('params'), str) else like.get('params'), lods=[])
    frames.append(f)
    return f


def build_gun(a):
    model, by, first = rig(a)
    frames = model['frames']
    levels = [first] + [Level(a, n) for n in range(1, 5)]
    names = textures(levels)
    shell = by['projectile']['lods'][0]['groups'][0]['material']
    donor = model['materials'][0]
    used = model['materials'][shell - 1]
    model['materials'] = [b.textured(donor, n) for n in names] + [used]
    number = {n: i + 1 for i, n in enumerate(names)}
    for l in by['projectile']['lods']:
        for g in l['groups']:
            g['material'] = len(names) + 1
    barrel = by['BARREL00_00']
    for n, at in (('pakzaver', to_game((-.803, 0, BORE))), ('paknaboj', to_game((-.460, 0, BORE)))):
        by[n] = new_visual(frames, by['projectile'], n, barrel)
        move_to(frames, by[n], place_of(frames, barrel)[0], at)
    members = {}
    for g, f in FRAME.items():
        members.setdefault(f, []).append(g)
    members['Kolo01'] = ['wheel']
    total = [0] * 5
    for n, groups in members.items():
        lods, place = [], place_of(frames, by[n])
        for i, level in enumerate(levels):
            if any(g in level.groups for g in groups):
                lods.append(level.mesh(groups, place, DISTANCES[i], number, about=n == 'Kolo01'))
                if n == 'Horizontal_00':
                    lods[-1] = recess(lods[-1], place[1], *RECESS)
                total[i] += len(lods[-1]['vertices']) // 32
        if len(lods) == 5:
            lods[-1]['distance'] = 0.0
        by[n]['lods'] = lods
    h.save(model, os.path.join(a.out, 'Models', 'la_Pak40.4ds'))
    print('la_Pak40: %s vertices' % total, flush=True)
    build_shot(a, frames, by)


def build_shot(a, frames, by):
    """Every frame's keys are its own values, as the model has them: the stock file has the wheels', trails' and shield's as if they hung
    below the root, so that its gun jumps 31 cm back while the shot is shown."""
    def moved(name, extra=None, scales=None):
        turn, pos = place_of(frames, by[name])
        parent = place_of(frames, frames[by[name]['parent'] - 1])
        rot, way = [], []
        for t in range(SHOT + 1):
            degrees, back = between(HOP, t)
            r = pitch(degrees)
            q, p = turn, pos
            if extra:
                q, p = extra(t, q, p)
            pivot = np.array((0, 0, SPADES))
            q, p = q @ r, (p - pivot) @ r + pivot - (0, 0, back)
            q, p = q @ parent[0].T, (p - parent[1]) @ parent[0].T
            q = np.array(quat(q))
            rot.append((t, tuple(q if not rot or q @ np.array(rot[-1][1]) >= 0 else -q)))
            way.append((t, tuple(p)))
        keys = {'rot': rot, 'pos': way}
        return (name, keys)

    def own(name, places, scale=None):
        """Keys below the barrel, from places in its unmoved world."""
        parent = place_of(frames, by['BARREL00_00'])
        rot, way = [], []
        for t, turn, pos in places:
            q = np.array(quat(turn @ parent[0].T))
            rot.append((t, tuple(q if not rot or q @ np.array(rot[-1][1]) >= 0 else -q)))
            way.append((t, tuple((pos - parent[1]) @ parent[0].T)))
        keys = {'rot': rot, 'pos': way}
        if scale:
            keys['scale'] = [(t, (v, v, v)) for t, v in scale]
        return (name, keys)

    objects = [moved(n) for n in ('Horizontal_00', 'Kolo00', 'Kolo01', 'Vzpera00', 'Vzpera01', 'Vertical_00')]
    objects.append(moved('BARREL00_00', lambda t, q, p: (q, p - (0, 0, between(RUN, t)[0]))))
    objects.append(moved('CAMERAFPV', lambda t, q, p: (q @ pitch(between(KICK, t)[0]), p)))
    turn, pos = place_of(frames, by['pakzaver'])
    objects.append(own('pakzaver', [(t, turn, pos + (between(OPEN, t)[0], 0, 0)) for t in range(SHOT + 1)]))
    turn, pos = place_of(frames, by['paknaboj'])
    flight = []
    for t in range(SHOT + 1):
        back, down, degrees = between(CASE, t)
        flight.append((t, turn @ pitch(degrees) @ yaw(0 if t < 17 else 25 * (t - 16) / 10), pos - (0, down, back)))
    flight[-1] = (SHOT, turn, pos)
    objects.append(own('paknaboj', flight, ((0, 1), (SHOT - 3, 1), (SHOT - 2, .01), (SHOT - 1, .01), (SHOT, 1))))
    with open(os.path.join(a.out, 'Models', 'la_Pak40_f00_00.5DS'), 'wb') as f:
        f.write(h5.build(SHOT, objects))


# ---- the wreck ---------------------------------------------------------------------------------------------

def about(pivot, turn, move=(0, 0, 0)):
    """A move in the world: turned about `pivot`, then moved."""
    pivot = np.asarray(pivot, float)
    return turn, pivot - pivot @ turn + np.asarray(move)


def then(p, q):
    return p[0] @ q[0], p[1] @ q[0] + q[1]


def moved_mesh(level, at, change):
    """A mesh level of an unturned frame at `at` after a move in the world."""
    v = np.frombuffer(level['vertices'], '<f4').reshape(-1, 8).astype(float)
    v[:, :3] = (v[:, :3] + at) @ change[0] + change[1] - at
    v[:, 3:6] = v[:, 3:6] @ change[0]
    return dict(level, vertices=v.astype('<f4').tobytes())


def build_wreck(a):
    """The left wheel is off, the gun lies on its drum, the barrel, run back, hangs down.

    The game takes only a part's mesh and rotation from this file and leaves it where the intact gun has it (C_StaticWeapon::CopyPart), below frames that
    keep the aim. So every frame stands here as in la_Pak40, and what has moved is in the mesh. A part that the wreck lacks stays as it was, unburnt."""
    model = h.load(os.path.join(a.game, 'Cla_Pak40.4ds'))
    intact = h.load(os.path.join(a.out, 'Models', 'la_Pak40.4ds'))['frames']
    live = {f['name']: f for f in intact}
    levels = [Level(a, n) for n in (1, 2, 4)]
    names = textures(levels)
    burnt = {}
    for n in names:
        image = bpy.data.images.load(os.path.join(os.path.abspath(a.out), 'Maps', n))
        px = np.empty(4 * image.size[0] * image.size[1], 'f4')
        image.pixels.foreach_get(px)
        burnt[n] = n.replace('la_', 'cla_')
        b.save_bmp(m.burnt(1.15 * px.reshape(image.size[1], image.size[0], 4)[..., :3].astype(float), 2 if image.size[0] > 256 else 1),
                   os.path.join(a.out, 'Maps', burnt[n]))
    donor = model['materials'][0]
    model['materials'] = [b.textured(donor, burnt[n]) for n in names]
    number = {n: i + 1 for i, n in enumerate(names)}
    body = about((.875, 0, AXLE), roll(8.2))
    trunnion, left, right = to_game((TRUNNION[0], 0, BORE)), to_game(HINGE), to_game((HINGE[0], -HINGE[1], HINGE[2]))
    droop = then(about(trunnion, pitch(-7.5)), body)
    parts = {
        'Horizontal_00': (('upper', 'shield', 'lower'), body), 'Vertical_00': (('cradle',), droop),
        'BARREL00_00': (('barrel', 'block'), then(then(((np.eye(3)), np.array((0, 0, -.46))), about(trunnion, pitch(-7.5))), body)),
        'Vzpera00': (('trail_l',), then(about(left, pitch(-4.3)), body)), 'Vzpera01': (('trail_r',), then(about(right, pitch(-1.2)), body)),
        'Kolo01': (('wheel',), about((.875, 0, AXLE), roll(5.0) @ yaw(4), (.03, -.005, 0))),
        'Kolo00': (('wheel',), about((-.875, .430, AXLE), roll(88.0) @ yaw(30), (-.62, -.342, .42))),
    }
    model['frames'] = [f for f in model['frames'] if f['name'] in parts]
    total = [0] * 3
    for f in model['frames']:
        groups, change = parts[f['name']]
        place = place_of(intact, live[f['name']])
        move_to(model['frames'], f, *place)
        shield = f['name'] == 'Horizontal_00'
        f['lods'] = [l.mesh(groups, place, d, number, None if shield else change, f['name'] == 'Kolo01') for l, d in zip(levels, (14.0, 40.0, 0.0))]
        if shield:
            f['lods'] = [moved_mesh(recess(l, place[1], *RECESS), place[1], change) for l in f['lods']]
        total = [t + len(l['vertices']) // 32 for t, l in zip(total, f['lods'])]
    for n in ('pakzaver', 'paknaboj', 'projectile'):         # the block is in the barrel's mesh, case and shell are gone
        f = m.burnt_away(live[n], n, 1)
        move_to(model['frames'], f, *place_of(intact, live[n]))
        model['frames'].append(f)
    h.save(model, os.path.join(a.out, 'Models', 'Cla_Pak40.4ds'))
    print('Cla_Pak40: %s vertices' % total, flush=True)


def main():
    a = options()
    if 'paint' in a.stage:
        for n in a.levels:
            paint_level(a, n)
    if 'gun' in a.stage:
        build_gun(a)
        build_wreck(a)


if __name__ == '__main__':
    main()
