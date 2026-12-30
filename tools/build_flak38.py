"""Builds the game's 2 cm Flak 38 (item 46) anew, with its shield, under the names of the stock files, and a third one for the snow:

    la_flak, la_flakE, la_flakW     the gun in sand, in dark grey (the game's names for the desert and for Europe), and whitewashed, five levels each
    ..._f00_00.5DS                  a shot: the gun jumps back in its cradle, the gunner's eye shakes a little
    cla_flak, cla_flakE, cla_flakW  the wrecks (the game has none)
    sla_flak.6ds and so on          the shapes that throw the shadow

    blender -b --factory-startup -P tools/build_flak38.py -- --glb DIR --game DIR --out DIR [--size N] [--stage paint,gun] [--coats d,e,w] [--maps]

--glb   holds Flak38_0.glb to Flak38_3.glb: levels of detail from tools/flak38_source.py and Sculta
--game  the stock la_flak.4ds (models.dta)
--out   gets Models/, Maps/la_flak38*.bmp, and the painted levels as paint_*.blend, which the stage "gun" reads
--maps  also writes the pictures' normal and specular maps for OpenHD2 (the far levels': the specular map only; the wrecks': none)

The frames:

    Podstavec               the platform on its three feet: stands still
    HORT00                  turns
      Lafeta                turntable, side walls, shield, seat; below HORT00 also LWS and RWS, the handles of the two handwheels
      Prava                 what is about the gunner on the right: elevation gear, sight, his own plate, the basket for the cases. Its first level, for an
                            eye nearer than NEAR, is empty: the player's own eye, which tilts with the gun, passes through these places
      VERT00                the trunnions
        Kolebka             the cradle, and the shield's middle plate
        VIEW00              the sight as the player sees it; the game shows it to nobody else
        BARREL00_00         the gun with its magazine
        cameraFPV           his eye, right of the gun, where the shield is lower
        Rameno              an arm over the trunnions, which holds camera3RD behind the gun: see `followed`

The real sight sits on an arm that a rod raises with the gun. The game has nothing that would move it so: it stays level for others.
"""
import math
import os
import re
import shutil
import struct
import sys
import time

import bpy
import numpy as np
from mathutils import Matrix

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_m1919 as m          # noqa: E402
import build_mg34 as b           # noqa: E402
import build_pak40 as pak        # noqa: E402
import build_shadows             # noqa: E402
import flak38_paint as paint     # noqa: E402
import hd2_4ds as h              # noqa: E402
import hd2_5ds as h5             # noqa: E402

pak.AXLE = -0.125                            # where the stock gun turns, from the model's origin
GUNS = (('la_flak', 'd'), ('la_flakE', 'e'), ('la_flakW', 'w'))
LIMITS = 'itemid46,up75,down10matid12,hs180,vs180'       # the stock gun's, word for word
TRUNNION, BORE = (0.322, 0, 0.860), 0.895                # source metres
MUZZLE, EYE, MEET = 2.125, (0.155, -0.330, 1.172), 80.0  # the shots meet the middle of the sight this far ahead
SEAT, YAW = (-0.725, -0.465, 0.500), 10
GRIPS = {'LWS': ((-0.556, -0.140, 0.655), (.5, -.5, -.5, .5)), 'RWS': ((-0.455, -0.335, 0.870), (0, math.sqrt(.5), 0, math.sqrt(.5)))}
CASES, FLY = (0.330, -0.075, 0.930), (0.74, 0.62, 0.10)  # where they leave the gun; to the right, up, ahead
NEAR = 0.55
RETICLE = (0.300, 0.043)                                 # ahead of the eye, half its size
FRAME = {'base': 'Podstavec', 'mount': 'Lafeta', 'shield': 'Lafeta', 'right': 'Prava', 'cradle': 'Kolebka', 'gun': 'BARREL00_00', 'view': 'VIEW00'}
PAGES = {0: (('mount',), ('shield',), ('right', 'cradle'), ('base',), ('gun',), ('view',))}
SMALL = {'base': 1024, 'gun': 1024, 'view': 512}
SIZES = {0: 2048, 1: 1024, 2: 512, 3: 512, 4: 256}
FAR = {3: 0.38}
SHEET = re.compile('plate|shield|wing')                  # too thin to be thinned out: its two faces would cut through each other
SOURCE, TEXTURE = 'Flak38_%d.glb', 'la_flak38'
WITH = re.compile('shield_|wing_')                      # these parts of the mount are a group of their own, for their own page
UNSEEN = 'right'                                         # the group that the gunner does not see
COAT = {'view': 'e'}                                     # a page that is painted in one coat only
BOLTS = 42                                               # up to this angle their edges are shaded round
ALOFT = 3.0                                              # the sight for the player's eye is painted this far up, away from the rest
AWAY = {'view': (0, 0, ALOFT)}
ARM, BACK = (0, 1.05, 0), 3.40              # the view from behind: its arm, from the trunnions, and how far behind that the camera is
FRAMES = 6
RUN = ((0, 0), (1, .026), (2, .017), (3, .007), (4, 0), (FRAMES, 0))
SHAKE = ((0, 0.0, 0.0), (1, 0.42, 0.14), (2, -0.24, -0.15), (3, 0.09, 0.08), (5, 0.0, 0.0), (FRAMES, 0.0, 0.0))


# ---- the levels --------------------------------------------------------------------------------------------

def load(a, number):
    """[(group, part, object)] of a source level, in metres, places applied."""
    b.reset()
    bpy.ops.import_scene.gltf(filepath=os.path.join(a.glb, SOURCE % number))
    parts = []
    for o in [o for o in bpy.context.scene.objects if o.type == 'MESH']:
        group, name = (re.sub(r'\.\d+$', '', n) for n in (o.parent.name, o.name))
        o.data = o.data.copy()
        o.data.transform(o.matrix_world)
        o.parent, o.matrix_world = None, Matrix()
        if group in AWAY:
            o.data.transform(Matrix.Translation(AWAY[group]))
        parts.append(['shield' if WITH.match(name) else group, name, o])
    for o in [o for o in bpy.context.scene.objects if o.type != 'MESH']:
        bpy.data.objects.remove(o)
    return parts


def tiny(name):
    """Threads and bolts: each has one colour, from a patch painted for its material. Laid out in pieces, they had three times the corners."""
    return name.startswith('net_') or name.endswith('_bolts')


def patch(material, number):
    """A plate of 5 cm in the open air."""
    me = bpy.data.meshes.new('patch')
    y, z = 2.0 + .2 * number, 2.0
    me.from_pydata([(x, y, z + w) for x, w in ((0, 0), (.05, 0), (.05, .05), (0, .05))], [], [(0, 1, 2, 3)])
    me.materials.append(material)
    o = bpy.data.objects.new('patch', me)
    bpy.context.scene.collection.objects.link(o)
    mark(o, 'patch', number + 1)
    return o


def mark(o, name, value):
    tag = o.data.attributes.new(name, 'INT', 'FACE')
    tag.data.foreach_set('value', [value] * len(o.data.polygons))


def plain(o):
    """The material's name alone."""
    slot = o.data.materials[0].name.split('.')[0].lstrip('=')
    o.data.materials.clear()
    o.data.materials.append(bpy.data.materials.get('=' + slot) or bpy.data.materials.new('=' + slot))
    return slot


def paint_level(a, number):
    """One level as a file of its own: an object for each page, laid out once and painted in every coat."""
    start = time.time()
    parts = load(a, pak.SOURCES[number])
    for _, _, o in parts:
        pak.weld(o)
        plain(o)
    pages = PAGES.get(number, (tuple(g for g in FRAME if g != 'view'),))
    pages = [(k, page) for k, page in enumerate(pages) if number or k in a.pages]
    wanted = {g for _, page in pages for g in page}
    pak.BODIES = (('mount', 'shield', UNSEEN),)
    pak.drop_hidden(parts, wanted & {UNSEEN}, rims=number == 0)
    pak.BODIES = (('mount', 'shield'), *((g,) for g in FRAME if g not in ('mount', 'shield', UNSEEN)))
    pak.drop_hidden(parts, wanted - {UNSEEN}, rims=number == 0)
    parts = [p for p in parts if len(p[2].data.polygons)]
    done = []
    for k, page in pages:
        page = tuple(g for g in page if any(q == g for q, _, _ in parts))
        made, bits, kinds = [], [], []
        for g in page:
            solid = [o for q, n, o in parts if q == g and not tiny(n) and not (number in FAR and SHEET.search(n))]
            sheets = [o for q, n, o in parts if q == g and number in FAR and SHEET.search(n)]
            if solid and number in FAR:
                solid = [b.join(solid, g)]
                b.decimate(solid[0], FAR[number])
            solid = b.join(solid + sheets, g)
            b.shade(solid, 42 if number < 2 else 55)
            mark(solid, 'group', page.index(g))
            made.append(solid)
            for n, o in [(n, o) for q, n, o in parts if q == g and tiny(n)]:
                kind = o.data.materials[0].name
                if kind not in kinds:
                    kinds.append(kind)
                b.shade(o, 180 if n.startswith('net_') else BOLTS)
                mark(o, 'group', page.index(g))
                bits.append((o, kinds.index(kind)))
        o = b.join(made + [patch(bpy.data.materials[n], i) for i, n in enumerate(kinds)], 'page%d' % k)
        o['groups'] = ' '.join(page)
        size = min(a.size or SIZES[number], SMALL.get(page[0], 4096))
        pak.lay_out(o, 0.0012 if size > 1000 else 0.004, 'CONVEX' if 'shield' in page else 'CONCAVE')
        uv = o.data.uv_layers.active
        where, plain_ = {}, []
        if kinds:
            for f, p in enumerate(o.data.polygons):
                number_ = o.data.attributes['patch'].data[f].value
                if number_:
                    where[number_ - 1] = sum((uv.data[i].uv.copy() for i in p.loop_indices), uv.data[0].uv * 0) / 4
                    corners = np.array([uv.data[i].uv[:] for i in p.loop_indices])
                    plain_.append((corners.min(0), corners.max(0)))
        view = page == ('view',)
        o['texture'] = TEXTURE + '%s.bmp' % ('v' if view else '?%d' % (k + 1) if number == 0 else '?' + 'abcd'[number - 1])
        own, done_maps = [s.material for s in o.material_slots], {}
        for coat in COAT.get(page[0], a.coats):
            for s, n in zip(o.material_slots, own):
                s.material = n
            picture = os.path.join(a.out, 'Maps', o['texture'].replace('?', coat))
            b.save_bmp(paint.bake([o], size, make=paint.COATS[coat]), picture)
            if a.maps:                                      # the coats differ in colour alone, but for the snow's: the same files under each name
                path, like = picture[:-4], 'w' if coat == 'w' else 'all'
                for s, n in zip(o.material_slots, own):
                    s.material = n
                if like not in done_maps:
                    pak.surface(o, size, path, paint.COATS[coat], number == 0, plain_)
                    done_maps[like] = path
                else:
                    for ending in ('_normal.dds', '_specular.dds')[number > 0:]:
                        shutil.copyfile(done_maps[like] + ending, path + ending)
        for c, kind in bits:
            layer = c.data.uv_layers[0] if c.data.uv_layers else c.data.uv_layers.new()
            layer.name = uv.name
            layer.data.foreach_set('uv', list(where[kind]) * len(c.data.loops))
        if kinds:
            bm = pak.bmesh.new()
            bm.from_mesh(o.data)
            tag = bm.faces.layers.int['patch']
            pak.bmesh.ops.delete(bm, geom=[f for f in bm.faces if f[tag]], context='FACES')
            bm.to_mesh(o.data)
            bm.free()
            groups, texture = o['groups'], o['texture']
            o = b.join([o] + [c for c, _ in bits], 'page%d' % k)
            o['groups'], o['texture'] = groups, texture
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
    print('level %d: %d triangles, %s m2' % (number, sum(len(o.data.polygons) for o in done),
                                            ', '.join('%s %.1f' % (o['groups'], sum(p.area for p in o.data.polygons)) for o in done)), flush=True)


# ---- the gun -----------------------------------------------------------------------------------------------
PIN = pak.to_game(TRUNNION)
AXIS = np.array((0, 0.168, pak.AXLE))        # HORT00, as high as the stock one
EYE_AT = pak.to_game(EYE)
AHEAD = pak.to_game((TRUNNION[0] + MEET, 0, BORE)) - EYE_AT
LOOK = pak.onto((0, 0, 1), AHEAD / np.linalg.norm(AHEAD))
PLACES = {'Podstavec': np.zeros(3), 'Lafeta': AXIS, 'Prava': AXIS, 'Kolebka': PIN, 'BARREL00_00': PIN}
STILL = np.eye(3)


def reticle():
    """Two rings and a cross that is open in the middle, with a dot, in amber: the picture and how solid it is."""
    n, k = 256, 4
    v = (np.arange(n * k) + .5) / (n * k) * 2 - 1
    x, y = np.meshgrid(v, v)
    r = np.hypot(x, y)
    line = lambda d, w: d < w                                                                  # noqa: E731
    on = line(abs(r - .94), .014) | line(abs(r - .47), .012) | line(r, .030)
    on |= (np.minimum(abs(x), abs(y)) < .010) & (np.maximum(abs(x), abs(y)) > .12) & (r < .94)
    on = on.reshape(n, k, n, k).mean((1, 3))[..., None]
    return np.broadcast_to(np.array((1.0, .60, .20)), (n, n, 3)), np.broadcast_to(np.minimum(1, on * 1.1), (n, n, 3))


def visual(like, name, parent, pos, lods, params='matid12', turn=STILL):
    return dict(like, name=name, parent=parent, pos=tuple(float(v) for v in pos), rot=pak.quat(turn), scale=(1.0, 1.0, 1.0), params=params, lods=lods)


def nothing(lod, metres):
    """A level that shows nothing: one face without a width, across the box of the next one, by whose middle the game measures how far away it is."""
    p = np.frombuffer(lod['vertices'], '<f4').reshape(-1, 8)[:, :3]
    lo, hi = p.min(0), p.max(0)
    corners = b''.join(struct.pack('<8f', *(float(v) for v in q), 0, 1, 0, 0, 0) for q in (lo, hi, (lo + hi) / 2))
    return {'distance': metres * metres, 'unk': 0, 'vertices': corners, 'groups': [{'faces': struct.pack('<3H', 0, 1, 2), 'material': lod['groups'][0]['material']}]}


def view_mesh(level, glass, number, material):
    """The sight about the player's eye, and the lines on its glass, made of the stock gun's."""
    lod = level.mesh(('view',), (STILL, EYE_AT + (0, ALOFT, 0)), 0.0, number)
    old = glass['lods'][0]
    p = np.frombuffer(old['vertices'], '<f4').reshape(-1, 8).copy()
    ahead, half = RETICLE
    p[:, :3] = p[:, :3] * half / abs(p[:, 0]).max() + (0, 0, ahead)
    count = len(lod['vertices']) // 32
    faces = np.frombuffer(old['groups'][0]['faces'], '<u2') + count
    lod['vertices'] += p.astype('<f4').tobytes()
    lod['groups'].append({'faces': faces.astype('<u2').tobytes(), 'material': material})
    return lod


def followed(dummy, vert, number, arm, back):
    """The arm, as frame `number`, and the camera of the third person below the gun's VERT00, frame `vert`.

    There the player's shots go to what this camera looks at, so it has to tilt with the gun and look along it. Raised, it would be in the ground: the game
    then slides it towards the frame it hangs on. That one is therefore not the trunnions, or he would look through the gun and the gunner."""
    return [dummy('Rameno', 'camera3RD', vert, arm), dummy('camera3RD', 'camera3RD', number, (0, 0, -back))]


def build_gun(a, levels, name, coat):
    model = h.load(os.path.join(a.game, 'la_flak.4ds'))
    old = {f['name']: f for f in model['frames']}
    like, glass = old['Cylinder03'], old['zamerovac']
    lines = dict(model['materials'][glass['lods'][0]['groups'][0]['material'] - 1], diffuse_map='LA_FLAK38R.BMP', alpha_map='LA_FLAK38RO.BMP',
                 ambient=(1.0, 1.0, 1.0, 0.0), diffuse=(1.0, 1.0, 1.0, 0.0), emission=(.55, .55, .55, 0.0))
    names = pak.textures(levels)
    donor = next(q for q in model['materials'] if q['diffuse_map'] == 'LA_OPAF 20.BMP')
    model['materials'] = [b.textured(donor, n.replace('?', coat)) for n in names] + [lines]
    number = {n: i + 1 for i, n in enumerate(names)}
    total = [0] * 5

    def lods(frame):
        groups = [g for g, f in FRAME.items() if f == frame]
        made = [level.mesh(groups, (STILL, PLACES[frame]), d, number) for level, d in zip(levels, pak.DISTANCES)]
        for i, q in enumerate(made):
            total[i] += len(q['vertices']) // 32
        return made

    right = lods('Prava')
    view = view_mesh(levels[0], glass, number, len(names) + 1)
    dummy = lambda name, was, parent, pos, turn=STILL, **more: dict(old[was], name=name, parent=parent, pos=tuple(float(v) for v in pos),      # noqa: E731
                                                                    rot=pak.quat(turn), scale=(1.0, 1.0, 1.0), **more)
    fly = np.array(FLY) / np.linalg.norm(FLY)
    lie = np.array((0, 0, 1)) - fly * fly[2]
    lie /= np.linalg.norm(lie)
    hanging = lambda p: pak.to_game(p) - PIN                                                   # noqa: E731
    frames = [visual(like, 'Podstavec', 0, PLACES['Podstavec'], lods('Podstavec')),
              dummy('HORT00', 'HORT00', 0, AXIS),
              visual(like, 'Lafeta', 2, (0, 0, 0), lods('Lafeta')),
              visual(like, 'Prava', 2, (0, 0, 0), [nothing(right[0], NEAR)] + right),
              dummy('VERT00', 'VERT00', 2, PIN - AXIS),
              visual(like, 'Kolebka', 5, (0, 0, 0), lods('Kolebka')),
              visual(old['BARREL00_00'], 'BARREL00_00', 5, (0, 0, 0), lods('BARREL00_00'), LIMITS),
              dummy('SHDUM00', 'SHDUM00', 7, hanging((MUZZLE, 0, BORE))),
              dummy('CARDUM00', 'CARDUM00', 7, hanging(CASES), np.array((np.cross(fly, lie), fly, lie))),
              visual(like, 'VIEW00', 5, EYE_AT - PIN, [view], '', LOOK),
              dummy('cameraFPV', 'cameraFPV', 5, EYE_AT - PIN, LOOK),
              dummy('SEAT00', 'SEAT00', 2, pak.to_game(SEAT) - AXIS, pak.yaw(YAW))]
    frames += followed(dummy, 5, len(frames) + 1, ARM, BACK)
    for n, (p, q) in GRIPS.items():
        frames.append(dummy(n, n, 2, pak.to_game(p) - AXIS, pak.turning(q)))
    model['frames'] = frames
    h.save(model, os.path.join(a.out, 'Models', name + '.4ds'))
    print('%s: %s vertices, the sight %d' % (name, total, len(view['vertices']) // 32), flush=True)
    build_shot(a, name)
    parts = [(f, levels[-1].mesh([g for g, q in FRAME.items() if q == f], (STILL, place), 0.0, {n: 1 for n in names})) for f, place in PLACES.items()]
    with open(os.path.join(a.out, 'Models', 's%s.6ds' % name), 'wb') as f:
        f.write(build_shadows.convert({'stamp': bytes(8), 'frames': []}, parts))
    return model


def build_shot(a, name):
    still, eye = pak.quat(STILL), tuple(float(v) for v in EYE_AT - PIN)
    objects = [('BARREL00_00', {'rot': [(0, still), (FRAMES, still)], 'pos': [(t, (0.0, 0.0, -d)) for t, d in RUN]}),
               ('cameraFPV', {'rot': [(t, tuple(pak.quat(pak.pitch(u) @ pak.yaw(s) @ LOOK))) for t, u, s in SHAKE], 'pos': [(0, eye), (FRAMES, eye)]})]
    with open(os.path.join(a.out, 'Models', name + '_f00_00.5DS'), 'wb') as f:
        f.write(h5.build(FRAMES, objects))


# ---- the wrecks --------------------------------------------------------------------------------------------

def burn(a, names):
    """The grey gun's textures after a fire: all three wrecks have them."""
    for n in names:
        image = bpy.data.images.load(os.path.join(os.path.abspath(a.out), 'Maps', n.replace('?', 'e')))
        px = np.empty(4 * image.size[0] * image.size[1], 'f4')
        image.pixels.foreach_get(px)
        b.save_bmp(m.burnt(2.6 * px.reshape(image.size[1], image.size[0], 4)[..., :3].astype(float), 2 if image.size[0] > 256 else 1),
                   os.path.join(a.out, 'Maps', 'c' + n.replace('?', '')))


def build_wreck(a, levels, name, intact):
    """A foot has given way, and the gun hangs down in its rings, run back.

    The game takes only a part's mesh and rotation from this file and leaves it where the intact gun has it (C_StaticWeapon::CopyPart), below frames that
    keep the aim. So every frame stands here as in the gun, and what has moved is in the mesh."""
    names = pak.textures(levels)
    donor = intact['materials'][0]
    number = {n: i + 1 for i, n in enumerate(names)}
    sunk = pak.about((0.62, 0.02, 0.0), pak.roll(7.0) @ pak.pitch(-3.0), (0, -.012, 0))
    drop = pak.about(PIN, pak.pitch(-13.0), (0, -.004, 0))
    run = STILL, np.array((0, 0, -.075))
    parts = {'Podstavec': sunk, 'Lafeta': sunk, 'Prava': sunk, 'Kolebka': pak.then(drop, sunk), 'BARREL00_00': pak.then(pak.then(run, drop), sunk)}
    model = dict(intact, materials=[b.textured(donor, 'c' + n.replace('?', '')) for n in names], frames=[])
    total = [0] * 3
    for f in intact['frames']:
        if f['name'] not in parts:
            continue
        place = pak.place_of(intact['frames'], f)
        used = levels if f['name'] != 'Prava' else [levels[1], levels[1], levels[2]]             # (without its net)
        made = [l.mesh([g for g, q in FRAME.items() if q == f['name']], place, d, number, parts[f['name']]) for l, d in zip(used, (14.0, 40.0, 0.0))]
        total = [t + len(q['vertices']) // 32 for t, q in zip(total, made)]
        model['frames'].append(dict(f, parent=0, pos=tuple(float(v) for v in place[1]), rot=pak.quat(place[0]), params='matid12', lods=made))
    h.save(model, os.path.join(a.out, 'Models', 'c%s.4ds' % name))
    print('c%s: %s vertices' % (name, total), flush=True)


def main():
    coats = 'd,e,w'
    if '--coats' in sys.argv:
        i = sys.argv.index('--coats')
        coats = sys.argv[i + 1]
        del sys.argv[i:i + 2]
    sys.argv += [] if '--pages' in sys.argv else ['--pages', '0,1,2,3,4,5']
    a = pak.options()
    a.coats = coats.split(',')
    if 'paint' in a.stage:
        for n in a.levels:
            paint_level(a, n)
    if 'gun' in a.stage:
        colour, solid = reticle()
        b.save_bmp(colour, os.path.join(a.out, 'Maps', 'la_flak38r.bmp'))
        b.save_bmp(solid, os.path.join(a.out, 'Maps', 'la_flak38ro.bmp'))
        levels = [pak.Level(a, n) for n in range(5)]
        assert all(set(FRAME) - {'view'} <= set(level.groups) for level in levels), 'a level is not painted'
        ruined = [levels[n] for n in (1, 2, 4)]
        burn(a, pak.textures(ruined))
        for name, coat in GUNS:
            build_wreck(a, ruined, name, build_gun(a, levels, name, coat))


if __name__ == '__main__':
    main()
