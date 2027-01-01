"""Builds the twin .50 of the PT boats in Arctic 3 and 4 (item 35) anew, under the names of the stock files
(run tools/build_belts.py after it: that adds the moving belts):

    la_BoatGun                  two aircraft Brownings in the US Navy's Mark 17 mount on the upper end of its tub, four levels
    la_BoatGun_f00_00.5DS, _01  a shot of the left gun and one of the right: the game fires them in turn
    sla_BoatGun.6ds             the shadow

    blender -b --factory-startup -P tools/build_mk17.py -- --glb DIR --game DIR --out DIR [--size N] [--stage paint,gun] [--maps]

--glb   holds Mk17_0.glb to Mk17_3.glb: levels of detail from tools/mk17_source.py and Sculta
--game  the stock la_BoatGun.4ds (models.dta)
--out   gets Models/, Maps/la_mk17*.bmp, and the painted levels as paint_*.blend, which the stage "gun" reads
--maps  also writes the pictures' normal and specular maps for OpenHD2 (the far levels': the specular map only; none for the round's
        picture, which the model does not use: the belts have the next level's)

The stock gun, a "Browning M1919 Twin", stands on the lid of a closed tub of the boat, and so does this one: it brings the tub's upper end with it.

    m_st12              the tub's upper end: stands still
    HORT00 > m_st05     the ring, its support, the ammunition boxes, back rest and seat: turn
             pas08, 09  the belts from the boxes up to the guides, a round on at each shot; pas14, 15 their turn over to the guns
      VERT00 > cradle   tilts, does not recoil
               pas10, 11 the belts from the guides into the guns
               BARREL00_00, _01  the guns, left and right. The first has the item and the limits; each has its own SHDUM and CARDUM

The gunner sits as a passenger does (SEAT18): his body keeps that pose and only the hands follow the grips. The real gunner stands in the tub, which the
game's boat has closed. So he sits low, his legs inside the ring, with his head where the real one's is.
"""
import argparse
import math
import os
import struct
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_m1919 as m          # noqa: E402
import build_mg34 as b           # noqa: E402
import build_mg34_lafette as l   # noqa: E402
import build_pak40 as pak        # noqa: E402
import build_shadows             # noqa: E402
import hd2_4ds as h              # noqa: E402
import hd2_5ds as h5             # noqa: E402
import mk17_paint as paint       # noqa: E402
import re                        # noqa: E402

RING = 0.360                                 # the ring's lower face over the model's origin, 32 cm over the lid of the boat's tub
BORE, TX, GUN = 0.677, 0.323, 0.0825         # source metres: the bores over that, the trunnions ahead of the ring's middle, the guns beside it
SIGHT, EYE = BORE + 0.150, -0.335            # the line over bead and ring, and the first-person eye on it
MUZZLE, MEET = 1.262, 150.0                  # the shots meet the line of the sights this far ahead
LIMITS = 'matid12,itemid35,up30,down30,hs180,vs180'      # (the stock gun's: 15 up)
SEAT = (0.0, 0.040, -0.292)                  # over the ring
GRIP = (-0.146, 0.154, BORE + 0.035)         # the middle of the left palm
PALM = (0.010, 0.005)                        # the hands' frames: farther out and higher than that
CASES = (0.255, 0.150, BORE - 0.040)         # where the cases are to be seen leaving, left of the left gun
DISTANCES = (8.0, 22.0, 55.0, 0.0)
BELT_DISTANCES = (6.0, 30.0)
SIZES = {0: 2048, 1: 1024, 2: 512, 3: 256}
PAGES = {0: (('gun',), ('cradle', 'cradle_s', 'swivel_s'), ('mount', 'mount_s'), ('tub_s',), ('round',))}
GROUPS = ('gun', 'cradle', 'cradle_s', 'swivel_s', 'mount', 'mount_s', 'tub_s', 'round')
BOTH = ('gun', 'cradle_s', 'swivel_s', 'mount_s', 'tub_s')           # one side's: mirrored for the other
BODIES = (('gun',), ('cradle', 'cradle_s'), ('swivel_s',), ('mount', 'mount_s'), ('tub_s',), ('round',))
ROUNDED = {'gun': 1.5, 'cradle': 2.5}                                # the edges' radius in the normal maps, millimetres, by the page's first group
FRAMES = 6
RECOIL = 0.011
SHAKE = ((0, 0.0, 0.0), (1, 0.45, 0.16), (2, -0.22, -0.16), (3, 0.08, 0.08), (5, 0.0, 0.0), (FRAMES, 0.0, 0.0))
PITCH = 0.0245                               # of the rounds in the belt
# The belt from the box, through the lower guide, into the upper one (source, metres), and where the bullets point there (degrees from ahead, outwards)
RISE = ((0.167, 0.436, 0.180), (0.327, 0.325, 0.640))
TWIST = (70.0, 0.0)
TURN = (0.250, BORE - 0.037, 0.075)           # its turn over to the gun: the middle's y and z, the radius
FED = (0.095, 7, 4)                          # the first round to be seen in the feedway (y), how many lie level, how many in the turn


def options():
    p = argparse.ArgumentParser()
    p.add_argument('--glb', required=True)
    p.add_argument('--game', required=True)
    p.add_argument('--out', required=True)
    p.add_argument('--size', type=int, default=0, help='all textures this large, for a quick look')
    p.add_argument('--stage', default='paint,gun')
    p.add_argument('--levels', default='0,1,2,3')
    p.add_argument('--pages', default='0,1,2,3,4', help='of level 0: each can be painted by a run of its own, side by side')
    p.add_argument('--maps', action='store_true', help='with the stage paint: also the normal and specular maps for OpenHD2')
    a = p.parse_args(sys.argv[sys.argv.index('--') + 1:])
    a.levels, a.pages = ([int(v) for v in s.split(',')] for s in (a.levels, a.pages))
    for d in ('Models', 'Maps'):
        os.makedirs(os.path.join(a.out, d), exist_ok=True)
    return a


# ---- the levels --------------------------------------------------------------------------------------------

def mirrored(o):
    """The other side's copy of an object."""
    c = b.duplicate(o)
    n = len(c.data.vertices)
    p = np.empty(3 * n, 'f4')
    c.data.vertices.foreach_get('co', p)
    c.data.vertices.foreach_set('co', (p.reshape(-1, 3) * (1, -1, 1)).ravel())
    c.data.flip_normals()
    c.data.update()
    return c


def load(a, number):
    """[(group, part, object)] of a source level, in metres, the left gun in its place."""
    b.reset()
    bpy.ops.import_scene.gltf(filepath=os.path.join(a.glb, 'Mk17_%d.glb' % number))
    parts = []
    for o in [o for o in bpy.context.scene.objects if o.type == 'MESH']:
        group, name = (re.sub(r'\.\d+$', '', n) for n in (o.parent.name, o.name))
        o.data = o.data.copy()
        o.data.transform(o.matrix_world)
        o.parent, o.matrix_world = None, pak.Matrix()
        if group == 'gun':
            o.data.transform(pak.Matrix.Translation((0, GUN, 0)))
        parts.append([group, name, o])
    for o in [o for o in bpy.context.scene.objects if o.type != 'MESH']:
        bpy.data.objects.remove(o)
    return parts


def smooth(o, degrees):
    """Bevels rounded into the faces beside them: these keep their own normal, and corners are shared."""
    b.shade(o, degrees)
    w = o.modifiers.new('normals', 'WEIGHTED_NORMAL')
    w.mode, w.weight, w.keep_sharp = 'FACE_AREA', 90, True
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.modifier_apply(modifier='normals')


def wrap(o):
    """The round's layout: its two metals wound off to the left half, the link to the right. (Laid out in pieces it had twice the corners.)"""
    me = o.data
    uv = me.uv_layers.new()
    for p in me.polygons:
        link = o.material_slots[p.material_index].material.name.startswith('=Gun')
        middle = math.atan2(p.center.y, p.center.z - 2.0)
        for i in p.loop_indices:
            c = me.vertices[me.loops[i].vertex_index].co
            t = math.atan2(c.y, c.z - 2.0) if math.hypot(c.y, c.z - 2.0) > 1e-4 else middle
            t = middle + (t - middle + math.pi) % (2 * math.pi) - math.pi
            u = t / (2 * math.pi)
            uv.data[i].uv = ((.52 + u * .30 + .16, .05 + (c.x + .05) * 9) if link else (.02 + (u + .5) * .42, .03 + (c.x + .070) * 6.6))


def paint_level(a, number):
    """One level as a file of its own: an object for each page, laid out and painted. The other side's halves stand there meanwhile, for the shade."""
    parts = load(a, number)
    for _, _, o in parts:
        pak.weld(o)
    others = [(g + '~', n, mirrored(o)) for g, n, o in parts if g in BOTH]
    pages = PAGES.get(number, (tuple(g for g in GROUPS if any(q == g for q, _, _ in parts)),))
    pages = [(k, page) for k, page in enumerate(pages) if number or k in a.pages]
    pak.BODIES = tuple(body + tuple(g + '~' for g in body if g in BOTH and g != 'gun') for body in BODIES)
    pak.drop_hidden(parts + others, {g for _, page in pages for g in page}, rims=number == 0)
    for _, _, o in parts:
        slot = o.data.materials[0].name.split('.')[0]
        o.data.materials.clear()
        o.data.materials.append(bpy.data.materials.get('=' + slot) or bpy.data.materials.new('=' + slot))
    lid = bpy.data.meshes.new('lid')                         # of the boat's tub, below ours
    lid.from_pydata([(x, y, .04 - RING) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [], [(0, 1, 2, 3)])
    bpy.context.scene.collection.objects.link(bpy.data.objects.new('lid', lid))
    done = []
    for k, page in pages:
        made = []
        for g in page:
            o = b.join([o for q, _, o in parts if q == g], g)
            smooth(o, 50 if number < 2 else 55)
            tag = o.data.attributes.new('group', 'INT', 'FACE')
            tag.data.foreach_set('value', [page.index(g)] * len(o.data.polygons))
            made.append(o)
        o = b.join(made, 'page%d' % k)
        o['groups'] = ' '.join(page)
        size = min(a.size or SIZES[number], {'tub_s': 1024, 'round': 256}.get(page[0], 4096))
        if page == ('round',):
            wrap(o)
        else:
            pak.lay_out(o, 0.0014 if size > 1000 else 0.004, 'CONCAVE')
        o['texture'] = 'la_mk17%s.bmp' % ('%d' % (k + 1) if number == 0 else 'abc'[number - 1])
        picture, own = os.path.join(a.out, 'Maps', o['texture']), [s.material for s in o.material_slots]
        b.save_bmp(paint.bake([o], size), picture)
        if a.maps and page != ('round',):
            for s, n in zip(o.material_slots, own):
                s.material = n
            pak.surface(o, size, picture[:-4], paint.MAKE, number == 0, rounded=ROUNDED.get(page[0], pak.paint.ROUNDED))
        done.append(o)
    for o in list(bpy.data.objects):
        if o not in done:
            bpy.data.objects.remove(o)
    for o in done:
        for slot in o.material_slots:
            slot.material = None
    tail = '' if number or len(pages) == len(PAGES[0]) else '_' + '_'.join(str(k) for k, _ in pages)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(os.path.abspath(a.out), 'paint_%d%s.blend' % (number, tail)))
    print('level %d: %d triangles' % (number, sum(len(o.data.polygons) for o in done)), flush=True)


class Level(pak.Level):
    """With the other side's halves as groups of their own, `gun~` and so on."""

    def __init__(self, a, number):
        super().__init__(a, number)
        for g in BOTH:
            self.groups[g + '~'] = [(t, c[:, ::-1] * (1, -1, 1, 1, -1, 1, 1, 1)) for t, c in self.groups[g]]


# ---- the belts ---------------------------------------------------------------------------------------------

def round_shape(level):
    """A round in its link about its middle: its texture and (n x 3 x 8 corners) in the game's space, the bullet to z, the belt to the guns to x."""
    (texture, corners), = level.groups['round']
    c = corners.copy()
    c[..., :3] = pak.to_game(c[..., :3] - (0, 0, 2.0))
    c[..., 3:6] = pak.to_game(c[..., 3:6])
    return texture, c[:, ::-1]                               # (the game's space is mirrored)


def along(start, end, first, last):
    """[(turn, place)] of the rounds on a straight piece of belt, source metres in, the game's space out. `first`, `last`: where the bullets point."""
    p, q = (pak.to_game(np.array(v)) for v in (start, end))
    way = (q - p) / np.linalg.norm(q - p)
    count = int(np.linalg.norm(q - p) / PITCH) + 1
    p = q - way * PITCH * (count - 1)
    places = []
    for i in range(count):
        t = math.radians(first + (last - first) * i / max(1, count - 1))
        bullet = np.array((-math.sin(t), 0, math.cos(t)))
        bullet = bullet - way * (bullet @ way)
        bullet /= np.linalg.norm(bullet)
        places.append((np.array((way, np.cross(bullet, way), bullet)), p + way * PITCH * i))
    return places, way


def feed():
    """The rounds between the rising belt and the left gun: those level in the feedway, and those in the turn over to it."""
    y0, z0, radius = TURN
    first, level, turning = FED
    places = []
    for i in range(level + turning):
        s = first + PITCH * i
        t = max(0.0, (s - y0) / radius)
        way = np.array((math.cos(t), math.sin(t), 0))        # to the gun: right, and up where it still rises
        places.append((np.array((way, np.cross((0, 0, 1), way), (0, 0, 1))),
                       pak.to_game(np.array((RISE[1][0], min(s, y0) + radius * math.sin(t), z0 + radius * math.cos(t))))))
    return places[:level], places[level:]


def belt_mesh(shape, places, origin, metres, material, mirror):
    index, points, faces = {}, [], []
    for turn, pos in places:
        c = shape.copy()
        c[..., :3] = c[..., :3] @ turn + pos
        c[..., 3:6] = c[..., 3:6] @ turn
        if mirror:
            c = c[:, ::-1] * (-1, 1, 1, -1, 1, 1, 1, 1)
        c[..., :3] -= origin
        for tri in np.concatenate([np.round(c[..., :3], 5), np.round(c[..., 3:6], 2), np.round(c[..., 6:], 5)], -1):
            numbers = []
            for v in tri:
                key = tuple(float(x) for x in v)
                if key not in index:
                    index[key] = len(points)
                    points.append(struct.pack('<8f', *key))
                numbers.append(index[key])
            if len(set(numbers)) == 3:
                faces.append(struct.pack('<3H', *numbers))
    return {'distance': metres * metres, 'unk': 0, 'vertices': b''.join(points), 'groups': [{'faces': b''.join(faces), 'material': material}]}


# ---- the gun -----------------------------------------------------------------------------------------------

def build_gun(a):
    pak.AXLE = 0.0                                           # (the ring's middle is the model's)
    levels = [Level(a, n) for n in range(4)]
    model = h.load(os.path.join(a.game, 'la_BoatGun.4ds'))
    old = {f['name']: f for f in model['frames']}
    names, shapes = pak.textures(levels), [round_shape(level) for level in levels[:3]]
    donor = next(q for q in model['materials'] if q['diffuse_map'].upper() == 'W_1919FPV.BMP')
    model['materials'] = [b.textured(donor, n) for n in names]
    number = {n: i + 1 for i, n in enumerate(names)}
    like, up = old['BARREL00_00'], (np.eye(3), np.array((0, RING, 0)))
    ring, pin = np.array((0, RING, 0)), pak.to_game(np.array((TX, 0, BORE))) + (0, RING, 0)
    total = [0] * 4

    def lods(groups, origin):
        made = [level.mesh(groups, (np.eye(3), origin), d, number, up) for level, d in zip(levels, DISTANCES)]
        for i, q in enumerate(made):
            total[i] += len(q['vertices']) // 32
        return made

    def belts(places, origin, mirror):
        """Two levels near by, none far off."""
        made = []
        for i, ((texture, shape), d) in enumerate(zip(shapes[1:], BELT_DISTANCES)):
            made.append(belt_mesh(shape, places, origin - ring, d, number[texture], mirror))
            total[i] += len(made[-1]['vertices']) // 32
        return made

    rise, way = along(*RISE, *TWIST)
    fed, turning = feed()
    turn = pak.to_game(np.array((RISE[1][0], *TURN[:2])))
    lying = []                                               # in the box: their bullets to the outside
    for i in range(9):
        t = math.radians(50 + 3.15 * i)
        out = np.array((-math.sin(t), 0, math.cos(t)))
        on = np.array((-math.cos(t), 0, -math.sin(t)))
        lying.append((np.array((on, np.cross(out, on), out)), pak.to_game(np.array((.440 * math.cos(t), .440 * math.sin(t), .098)))))
    middle = rise[len(rise) // 2][1]
    at = lambda x, y, z: pak.to_game(np.array((x, y, z))) + ring - pin                       # noqa: E731
    zero = np.zeros(3)
    frames = [l.visual(like, 'm_st12', 0, ring, lods(('tub_s', 'tub_s~'), ring)),
              dict(old['HORT00'], pos=tuple(ring)),
              l.visual(like, 'm_st05', 2, zero, lods(('mount', 'mount_s', 'mount_s~', 'swivel_s', 'swivel_s~'), ring)),
              dict(old['VERT00'], parent=2, pos=tuple(pin - ring)),
              l.visual(like, 'cradle', 4, zero, lods(('cradle', 'cradle_s', 'cradle_s~'), pin)),
              dict(l.visual(like, 'BARREL00_00', 4, zero, lods(('gun',), pin)), params=LIMITS),
              dict(l.visual(like, 'BARREL00_01', 4, zero, lods(('gun~',), pin)), params='matid12'),
              dict(old['SEAT00'], parent=2, pos=SEAT)]
    for k, name in enumerate(('pas08', 'pas09')):
        o = middle * ((-1, 1, 1) if k else 1)
        frames.append(l.visual(like, name, 2, o, belts(rise, o + ring, k)))
        frames.append(l.visual(like, 'pas%d' % (10 + k), 4, zero, belts(fed, pin, k)))
        o = turn * ((-1, 1, 1) if k else 1)
        frames.append(l.visual(like, 'pas%d' % (14 + k), 2, o, belts(turning, o + ring, k)))
        frames.append(l.visual(like, 'pas%d' % (12 + k), 2, zero, [belt_mesh(shapes[2][1], lying, zero, BELT_DISTANCES[1], number[shapes[2][0]], k)]))
        total[0] += len(frames[-1]['lods'][0]['vertices']) // 32
    def dummy(name, like_name, parent, pos, rot=(0.0, 0.0, 0.0, 1.0)):
        frames.append(dict(old[like_name], name=name, parent=parent, pos=tuple(float(v) for v in pos), rot=tuple(float(v) for v in rot)))

    for k, side in enumerate((1, -1)):
        muzzle, target = at(MUZZLE, side * GUN, BORE), at(MEET, 0, SIGHT)
        dummy('SHDUM%02d' % k, 'SHDUM00', 6 + k, muzzle, pak.quat(pak.onto((0, 0, 1), (target - muzzle) / np.linalg.norm(target - muzzle))))
        x, y, z = CASES
        fly = np.array((-side * .55, -.80, -.10))
        fly /= np.linalg.norm(fly)
        lie = np.array((0, 0, 1)) - fly * fly[2]
        lie /= np.linalg.norm(lie)
        dummy('CARDUM%02d' % k, 'SHDUM00', 6 + k, at(x, side * y * l.LENS, SIGHT + (z - SIGHT) * l.LENS), pak.quat(np.array((np.cross(fly, lie), fly, lie))))
        x, y, z = GRIP
        dummy('LWS' if side > 0 else 'RWS', 'LWS', 4, at(x, side * (y + PALM[0]), z + PALM[1]), (0.5, -0.5 * side, -0.5 * side, 0.5))
    dummy('cameraFPV', 'cameraFPV', 4, at(EYE, 0, SIGHT))
    dummy('CAMERA3RD', 'CAMERA3RD', 4, np.array(old['CAMERA3RD']['pos']) + (0, 0, .157), old['CAMERA3RD']['rot'])
    model['frames'] = frames
    h.save(model, os.path.join(a.out, 'Models', 'la_BoatGun.4ds'))
    print('la_BoatGun: %s vertices' % total, flush=True)
    by = {f['name']: f for f in frames}
    for k in range(2):
        build_shot(a, k, by, way * (np.array((-1, 1, 1)) if k else 1), rise[0][0].T @ rise[1][0])
    parts = [(f['name'], f['lods'][-1]) for f in frames if f['name'] in ('m_st12', 'm_st05', 'cradle', 'BARREL00_00', 'BARREL00_01')]
    with open(os.path.join(a.out, 'Models', 'sla_BoatGun.6ds'), 'wb') as f:
        f.write(build_shadows.convert({'stamp': bytes(8), 'frames': []}, parts))


def build_shot(a, k, by, way, step):                         # `step`: the turn between the left belt's rounds
    """A shot of the gun `k`: it jumps back, its belt moves on by a round, winding as it does, the gunner's eye shakes."""
    barrel, belt, fed, over = 'BARREL00_%02d' % k, 'pas%02d' % (8 + k), 'pas%d' % (10 + k), 'pas%d' % (14 + k)
    still = (0.0, 0.0, 0.0, 1.0)

    def moved(name, by_):
        return tuple(float(v) for v in np.array(by[name]['pos']) + by_)

    if k:
        step = step * np.outer((-1, 1, 1), (-1, 1, 1))
    *axis, w = pak.quat(step)                                # from a round's place to the next one's
    axis, angle = np.array(axis) / np.linalg.norm(axis), 2 * math.acos(w)

    def wound(share):
        return (*(float(v) for v in axis * math.sin(angle * share / 2)), math.cos(angle * share / 2))

    def rolled(share):                                       # over the turn, to the gun
        half = (-1 if k else 1) * PITCH / TURN[2] * share / 2
        return 0.0, 0.0, math.sin(half), math.cos(half)

    on = ((0, 0.0), (1, 0.45), (2, 1.0), (3, 0.0), (FRAMES, 0.0))        # (at the third frame every round is where the next one was)
    objects = [(barrel, {'rot': [(0, still), (FRAMES, still)], 'pos': [(t, moved(barrel, (0, 0, -d))) for t, d in ((0, 0.0), (1, RECOIL), (3, 0.0), (FRAMES, 0.0))]}),
               ('cameraFPV', {'rot': [(t, tuple(pak.quat(pak.pitch(u) @ pak.yaw(-s if k else s)))) for t, u, s in SHAKE], 'pos': [(0, moved('cameraFPV', 0)), (FRAMES, moved('cameraFPV', 0))]}),
               (belt, {'rot': [(t, wound(s)) for t, s in on], 'pos': [(t, moved(belt, way * PITCH * s)) for t, s in on]}),
               (over, {'rot': [(t, rolled(s)) for t, s in on], 'pos': [(0, moved(over, 0)), (FRAMES, moved(over, 0))]}),
               (fed, {'pos': [(t, moved(fed, np.array(((-1 if k else 1) * PITCH * s, 0, 0)))) for t, s in on]})]
    with open(os.path.join(a.out, 'Models', 'la_BoatGun_f00_%02d.5DS' % k), 'wb') as f:
        f.write(h5.build(FRAMES, objects))


def main():
    a = options()
    if 'paint' in a.stage:
        for n in a.levels:
            paint_level(a, n)
    if 'gun' in a.stage:
        build_gun(a)


if __name__ == '__main__':
    main()
