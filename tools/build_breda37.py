"""Builds the Breda M37, the Italian heavy machine gun, on its tripod, which the game does not have:

    w_BredaCrouch   as high as the crouching gunner needs it
    w_BredaLie      the tripod laid flat, the gunner lies
    w_BredaStand    on a mast, as against aircraft, the gunner stands
    *_f00_00.5DS    a shot of each: the strip moves on by a round, the gun jumps, the eye shakes a little

    blender -b --factory-startup -P tools/build_breda37.py -- --glb DIR --game DIR --out DIR [--size N] [--stage paint,gun,picture] [--levels 0,1,2,3] [--maps]

--glb   holds Breda37_0.glb to Breda37_3.glb: levels of detail from tools/breda37_source.py and Sculta
--game  the stock w_1919Crouch.4ds and its _f00_00.5DS (SabreSquadron.dta): the frames and the material are made after its
--out   gets Models/, Maps/w_breda*.bmp, the inventory's pictures Maps/wi_it-breda37.bmp and ii_it-breda37-m.bmp, and the painted levels as paint_*.blend, which the stages "gun" and "picture" read
--maps  also writes the pictures' normal and specular maps for OpenHD2 (the far levels': the specular map only)

The sources: millimetres, the muzzle along +x, y to the left, z up from the bore, x = 0 at the hinge. The game's frames:

    lafeta              the tripod, and the mast
    SEAT00              the gunner; its parameter names his pose
      HORT00            turns: the swivel on the tripod's head
        VERT00          tilts about the lower frame's pin: the cradle, both frames and the elevating arc, as on the real tripod
          BARREL00_00   the gun, with the muzzle, the eye, the hands, and the strip. The real gun puts the empty cases back into the strip: none fly
"""
import argparse
import math
import os
import re
import sys
import time

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import breda37_paint as paint    # noqa: E402
import build_m1919 as m          # noqa: E402
import build_mg34 as b           # noqa: E402
import build_mg34_lafette as l   # noqa: E402
import build_pak40 as k          # noqa: E402
import build_strips as strips    # noqa: E402
import hd2_4ds as h              # noqa: E402
import hd2_5ds as h5             # noqa: E402

ITEM = 363
SOURCE = 'Breda37'
DISTANCES = (6.0, 15.0, 32.0, 0.0)           # metres up to which each level is drawn
STRIP_LEVELS = 3
FAR = {3: 0.5}                               # shares of the source's triangles
PAGE_SIZES = {}                              # textures that are not as large as the others of their level, by name
SHAPES = {}                                  # how the islands of a level are packed, if the usual ways take forever
GUN, MOUNT = ('gun', 'strip'), ('mount', 'arc', 'swivel', 'tripod', 'low', 'column')
PAGES = {0: (GUN, MOUNT)}
SIZES = {0: 2048, 1: 1024, 2: 512, 3: 256}
NAMES = {0: ('w_bredagun.bmp', 'w_bredamnt.bmp'), 1: ('w_bredaloda.bmp',), 2: ('w_bredalodb.bmp',), 3: ('w_bredalodc.bmp',)}
ASIDE = {'tripod': 6.0, 'low': 3.0, 'column': -3.0}         # metres to the left, in the source
BODIES = (('gun', 'mount', 'arc'), ('strip',), ('swivel',), ('tripod',), ('low',), ('column',))        # what moves against each other

# ---- places in the source, millimetres ----
K = 0.761
PIN = -143.8                                 # the hinge under the bore
SIGHT = (90 - 8) * K                         # the front sight's tip over the bore
EYE = -622.0                                 # the first-person eye, behind the grips: nothing of the gun is nearer than the game draws
MUZZLE = 1012 * K
GRIP, PALM = (-490.0, 57.0, -8.4), (-20.0, 3.0, 5.0)         # a grip's middle; the hands' frames are behind it, farther out and higher
PITCH = 0.015                                # of the rounds on the strip
RECOIL, FRAMES = 0.005, 7
SHAKE = ((0, 0.0, 0.0), (1, 0.6, 0.15), (2, -0.3, -0.2), (3, 0.12, 0.1), (5, 0.0, 0.0), (FRAMES, 0.0, 0.0))
STEP = ((0, 0.0), (1, 0.45), (2, 1.0), (3, 0.0), (FRAMES, 0.0))      # the strip: at the third frame every round is where the next one was


class Stance:
    """`hands`: where the gunner's pose has the grips (height, ahead of the origin), as for the M2HB (build_m2hb.py)."""

    def __init__(self, model, legs, seat, params, hands, limits, camera):
        self.model, self.legs, self.seat, self.params, self.limits, self.camera = model, legs, seat, params, limits, camera
        self.bore = hands[0] - (GRIP[2] + PALM[2]) / 1000
        self.pin = (0.0, self.bore + PIN / 1000, hands[1] - GRIP[0] / 1000)


STANCES = (
    Stance('Crouch', ('tripod',), -0.635, 'SEAT38,name7101', (0.7566, -0.050), 'up20,down20,left45,right45', ((0.0, 1.305, -2.682), (-0.004, 0.0, 0.0, 0.99999))),
    Stance('Lie', ('low',), -1.205, 'SEAT68,name7101', (0.2416, -0.220), 'up7,down10,left45,right45', ((0.0, 1.257, -3.441), (-0.017, 0.0, 0.0, 0.99986))),
    Stance('Stand', ('tripod', 'column'), -0.962, 'SEAT28,name7101', (1.4166, -0.127), 'up18,down8,left35,right35', ((0.0, 1.792, -3.288), (0.0, 0.0, 0.0, 1.0))),
)
MAST = 0.660
k.AXLE, k.BODIES, k.ALONE = 0.0, BODIES, ()


def options():
    p = argparse.ArgumentParser()
    p.add_argument('--glb', required=True)
    p.add_argument('--game', required=True)
    p.add_argument('--out', required=True)
    p.add_argument('--size', type=int, default=0, help='all textures this large, for a quick look')
    p.add_argument('--stage', default='paint,gun')
    p.add_argument('--levels', default='0,1,2,3')
    p.add_argument('--pages', default='0,1', help='of level 0: each can be painted by a run of its own, side by side')
    p.add_argument('--maps', action='store_true', help='with the stage paint: also the normal and specular maps for OpenHD2')
    a = p.parse_args(sys.argv[sys.argv.index('--') + 1:])
    a.levels, a.pages = ([int(v) for v in s.split(',')] for s in (a.levels, a.pages))
    for d in ('Models', 'Maps'):
        os.makedirs(os.path.join(a.out, d), exist_ok=True)
    return a


# ---- the levels --------------------------------------------------------------------------------------------

def load(a, number):
    """[(group, part, object)] of a source level, in metres, places applied."""
    b.reset()
    bpy.ops.import_scene.gltf(filepath=os.path.join(a.glb, '%s_%d.glb' % (SOURCE, number)))
    parts = []
    for o in [o for o in bpy.context.scene.objects if o.type == 'MESH']:
        o.data = o.data.copy()
        o.data.transform(o.matrix_world)
        parts.append((re.sub(r'\.\d+$', '', o.parent.name), re.sub(r'\.\d+$', '', o.name), o))
    for _, _, o in parts:
        o.parent = None
        o.matrix_world.identity()
    for o in [o for o in bpy.context.scene.objects if o.type != 'MESH']:
        bpy.data.objects.remove(o)
    return sorted(parts, key=lambda p: p[1])


def overlaps(o, size=1024):
    """How many texels two faces share: packing islands into each other's holes sometimes fails."""
    me = o.data
    me.calc_loop_triangles()
    uv = np.empty(2 * len(me.loops))
    me.uv_layers.active.data.foreach_get('uv', uv)
    uv = uv.reshape(-1, 2) * size
    seen, shared = np.zeros((size, size), bool), 0
    for t in me.loop_triangles:
        q = uv[list(t.loops)]
        lo, hi = np.maximum(q.min(0).astype(int), 0), np.minimum(np.ceil(q.max(0)).astype(int) + 1, size)
        x, y = np.meshgrid(np.arange(lo[0], hi[0]) + .5, np.arange(lo[1], hi[1]) + .5)
        side = [(q[i - 2][0] - q[i][0]) * (y - q[i][1]) - (q[i - 2][1] - q[i][1]) * (x - q[i][0]) for i in range(3)]
        inside = np.all([s > 1e-3 for s in side], 0) | np.all([s < -1e-3 for s in side], 0)
        part = seen[lo[1]:hi[1], lo[0]:hi[0]]
        shared += int((part & inside).sum())
        part |= inside
    return shared


def paint_level(a, number):
    """One level as a file of its own: an object for each page, laid out and painted."""
    start = time.time()
    parts = load(a, number)
    for _, _, o in parts:
        k.weld(o)
        slot = o.data.materials[0].name.split('.')[0]
        o.data.materials.clear()
        o.data.materials.append(bpy.data.materials.get('=' + slot) or bpy.data.materials.new('=' + slot))
    pages = [(i, page) for i, page in enumerate(PAGES.get(number, (GUN + MOUNT,))) if number or i in a.pages]
    k.drop_hidden(parts, {g for _, page in pages for g in page}, rims=number < 2)
    size, done = a.size or SIZES[number], []
    for i, page in pages:
        made = []
        groups = [g for g in page if any(q == g for q, _, _ in parts)]
        for g in groups:
            o = b.join([o for q, _, o in parts if q == g], g)
            if number in FAR:
                b.decimate(o, FAR[number])
            b.shade(o, 40 if number < 2 else 55)
            tag = o.data.attributes.new('group', 'INT', 'FACE')
            tag.data.foreach_set('value', [groups.index(g)] * len(o.data.polygons))
            made.append(o)
        o = b.join(made, 'page%d' % i)
        o['groups'], o['texture'] = ' '.join(groups), NAMES[number][i]
        for shape in SHAPES.get(number, ('CONCAVE', 'CONVEX')):
            k.lay_out(o, 0.0012 if size > 1000 else 0.004, shape)
            shared = overlaps(o)
            print('  %s: %d texels shared' % (shape, shared), flush=True)
            if shared < 20:                              # (slivers)
                break
        print('  laid out %.0f s' % (time.time() - start), flush=True)
        wide, picture_, own = a.size or PAGE_SIZES.get(NAMES[number][i], size), os.path.join(a.out, 'Maps', NAMES[number][i]), [s.material for s in o.material_slots]
        b.save_bmp(paint.bake([o], wide), picture_)
        if a.maps:
            for s, n in zip(o.material_slots, own):
                s.material = n
            k.surface(o, wide, picture_[:-4], relief=number == 0, rounded=paint.ROUNDED)
        done.append(o)
    for o in list(bpy.data.objects):
        if o not in done:
            bpy.data.objects.remove(o)
    for o in done:
        for slot in o.material_slots:
            slot.material = None
    tail = '' if number or len(pages) == len(PAGES[0]) else '_' + '_'.join(str(i) for i, _ in pages)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(os.path.abspath(a.out), 'paint_%d%s.blend' % (number, tail)))
    print('level %d: %d triangles, %.2f m2, %.0f s' % (number, sum(len(o.data.polygons) for o in done), sum(p.area for o in done for p in o.data.polygons), time.time() - start), flush=True)


# ---- the models --------------------------------------------------------------------------------------------

def build_gun(a, levels, stance):
    """The donor's frames of the same names, with new meshes and places."""
    rig = h.load(os.path.join(a.game, 'w_1919Crouch.4ds'))
    old = {f['name']: f for f in rig['frames']}
    names = k.textures(levels)
    donor = next(m for m in rig['materials'] if m['diffuse_map'].upper() == 'W_1919FPV.BMP')
    rig['materials'] = [b.textured(donor, n) for n in names]
    number = {n: i + 1 for i, n in enumerate(names)}
    like, pin = old['BARREL00_00'], stance.pin
    total = [0] * len(levels)

    def lods(groups, origin, count=len(levels)):
        made = []
        for i, level in enumerate(levels[:count]):
            meshes = []
            for g in groups:                             # moved from where they are in the source; the mast stands on the tripod
                up = pin[1] - PIN / 1000 - (MAST if 'column' in stance.legs and g in ('tripod', 'column') else 0)
                move = (np.eye(3), np.array((ASIDE.get(g, 0.0), up, pin[2])))
                meshes.append(level.mesh([g], (np.eye(3), np.array(origin)), DISTANCES[i], number, move))
            made.append(m.merged(meshes))
            total[i] += len(made[-1]['vertices']) // 32
        return made

    def at(x, y, z):                                     # a source place in the space of the gun's frame, which is at the pin
        return (-y / 1000, (z - PIN) / 1000, x / 1000)

    seat = (0.0, 0.0, stance.seat)
    turning = ('mount',) if stance.model != 'Crouch' else ('mount', 'arc')
    frames = [dict(l.visual(like, 'lafeta', 0, (0, 0, 0), lods(stance.legs, (0, 0, 0))), params=old['lafeta']['params']),
              dict(old['SEAT00'], pos=seat, params=stance.params),
              dict(old['HORT00'], parent=2, pos=l.minus(pin, seat)),
              l.visual(like, 'brcep', 3, (0, 0, 0), lods(('swivel',), pin)),
              dict(old['VERT00'], parent=3, pos=(0.0, 0.0, 0.0)),
              l.visual(like, 'brloze', 5, (0, 0, 0), lods(turning, pin)),
              dict(l.visual(like, 'BARREL00_00', 5, (0, 0, 0), lods(('gun',), pin)), params='matid12,itemid%d,%s,hs140,vs140' % (ITEM, stance.limits)),
              l.visual(like, 'brpas', 7, (0, 0, 0), lods(('strip',), pin, STRIP_LEVELS))]
    frames[-1]['lods'][-1]['distance'] = DISTANCES[-2] ** 2

    def dummy(name, pos, rot=(0.0, 0.0, 0.0, 1.0)):
        frames.append(dict(old[name], parent=7, pos=tuple(pos), rot=tuple(rot)))

    dummy('SHDUM00', at(MUZZLE, 0, 0))
    dummy('cameraFPV', at(EYE, 0, SIGHT))
    dummy('CAMERA3RD', l.minus(stance.camera[0], pin), stance.camera[1])
    for name, side in (('LWS', 1), ('RWS', -1)):         # the palms on the grips, thumbs up
        dummy(name, at(GRIP[0] + PALM[0], side * (GRIP[1] + PALM[1]), GRIP[2] + PALM[2]), (0.5, -0.5 * side, -0.5 * side, 0.5))
    if stance.model == 'Lie':
        # A soldier who lies can turn only over a low gun: the game's box about it leaves out what is not the tripod (docs/Weapon_Pipeline.md).
        for f in frames:
            if f.get('lods') and f['name'] != 'lafeta':
                f['rflags'] |= h.VISUAL_NOT_IN_BOX
    strips.mark(frames, strips.GUNS['breda37'])
    rig['frames'] = frames
    name = 'w_Breda' + stance.model
    h.save(rig, os.path.join(a.out, 'Models', name + '.4ds'))
    print('%s: %s vertices' % (name, total), flush=True)
    build_shot(a, name, {f['name']: f for f in frames})


def build_shot(a, name, frames):
    still = (0.0, 0.0, 0.0, 1.0)

    def moved(f, right=0.0, ahead=0.0):
        x, y, z = frames[f]['pos']
        return (x + right, y, z + ahead)

    kick = ((0, 0.0), (1, RECOIL), (3, 0.0), (FRAMES, 0.0))
    turn = [(t, tuple(k.quat(k.pitch(up) @ k.yaw(side)))) for t, up, side in SHAKE]
    objects = [('BARREL00_00', {'rot': [(0, still), (FRAMES, still)], 'pos': [(t, moved('BARREL00_00', 0, -d)) for t, d in kick]}),
               ('cameraFPV', {'rot': turn, 'pos': [(t, moved('cameraFPV', 0, d)) for t, d in kick]}),
               ('brpas', {'pos': [(t, moved('brpas', PITCH * u)) for t, u in STEP]})]
    donor = h5.load(os.path.join(a.game, 'w_1919Crouch_f00_00.5DS'))
    with open(os.path.join(a.out, 'Models', name + '_f00_00.5DS'), 'wb') as f:
        f.write(h5.build(FRAMES, objects, donor['raw'][6:14]))


# ---- the inventory's pictures ------------------------------------------------------------------------------

def material(name, colour, metal=0.0, rough=0.6):
    """`colour`: an image, or a linear colour."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    shader = mat.node_tree.nodes['Principled BSDF']
    shader.inputs['Metallic'].default_value, shader.inputs['Roughness'].default_value = metal, rough
    if isinstance(colour, tuple):
        shader.inputs['Base Color'].default_value = (*colour, 1)
    else:
        image = mat.node_tree.nodes.new('ShaderNodeTexImage')
        image.image = colour
        mat.node_tree.links.new(image.outputs['Color'], shader.inputs['Base Color'])
    return mat


def picture(path, look, tilt, middle, width, seed, light=4.0):
    """All that is in the scene, seen along `look` (degrees: round the gun, down on it), on the menu's paper."""
    scene, size, fine = bpy.context.scene, (256, 128), 4
    scene.render.engine, scene.cycles.samples, scene.cycles.use_denoising = 'CYCLES', 24, False
    scene.world = bpy.data.worlds.new('world')
    scene.world.use_nodes = True
    scene.world.node_tree.nodes['Background'].inputs[0].default_value = (1, 1, 1, 1)
    scene.world.node_tree.nodes['Background'].inputs[1].default_value = 0.9
    turn = Matrix.Rotation(math.radians(look[0]), 3, 'Z') @ Matrix.Rotation(math.radians(90 - look[1]), 3, 'X') @ Matrix.Rotation(math.radians(tilt), 3, 'Z')
    cam = bpy.data.objects.new('camera', bpy.data.cameras.new('camera'))
    sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN'))
    sun.data.energy = light
    for o in (cam, sun):
        scene.collection.objects.link(o)
    cam.data.type, cam.data.ortho_scale, cam.data.clip_end = 'ORTHO', width, 50
    cam.matrix_world = Matrix.Translation(Vector(middle) + turn @ Vector((0, 0, 10))) @ turn.to_4x4()
    sun.matrix_world = (turn @ Matrix.Rotation(math.radians(-40), 3, 'X') @ Matrix.Rotation(math.radians(-25), 3, 'Y')).to_4x4()
    scene.camera = cam
    scene.render.film_transparent, scene.view_settings.view_transform = True, 'Standard'
    scene.render.resolution_x, scene.render.resolution_y = size[0] * fine, size[1] * fine
    scene.render.image_settings.color_mode = 'RGBA'
    scene.render.filepath = os.path.join(bpy.app.tempdir, 'picture.png')
    bpy.ops.render.render(write_still=True)
    px = np.array(bpy.data.images.load(scene.render.filepath).pixels[:]).reshape(size[1], fine, size[0], fine, 4)
    cover = px[..., 3:].mean((1, 3))
    seen = (px[..., :3] * px[..., 3:]).mean((1, 3))      # by its own cover, as the edges are averaged
    paper = np.array((196, 187, 166)) / 255 + np.random.RandomState(seed).normal(0, 0.022, (size[1], size[0], 1))
    shadow = np.roll(np.roll(cover, -2, 0), 2, 1) * 0.35
    b.save_bmp(paper * (1 - shadow) * (1 - cover) + seen, path)


def build_pictures(a):
    bpy.ops.wm.read_factory_settings(use_empty=True)     # the gun on its tripod, from the painted level
    for i, page in enumerate(PAGES[0]):
        with bpy.data.libraries.load(os.path.join(os.path.abspath(a.out), 'paint_0_%d.blend' % i)) as (_, target):
            target.objects = ['page%d' % i]
        o = target.objects[0]
        bpy.context.scene.collection.objects.link(o)
        o.data.materials.clear()
        o.data.materials.append(material('page%d' % i, bpy.data.images.load(os.path.join(os.path.abspath(a.out), 'Maps', NAMES[0][i]))))
        o.data.polygons.foreach_set('material_index', [0] * len(o.data.polygons))
        groups, mesh = o['groups'].split(), bmesh.new()
        mesh.from_mesh(o.data)
        tag = mesh.faces.layers.int['group']
        bmesh.ops.delete(mesh, geom=[f for f in mesh.faces if groups[f[tag]] in ('low', 'column')], context='FACES')
        for v in {v for f in mesh.faces if groups[f[tag]] == 'tripod' for v in f.verts}:
            v.co.y -= ASIDE['tripod']
        mesh.to_mesh(o.data)
    picture(os.path.join(a.out, 'Maps', 'wi_it-breda37.bmp'), (-28, 9), 0, (0.05, 0, -0.365), 2.02, 37)

    parts = load(a, 0)                                   # two full strips, the rounds up
    colours = {'StripSteel': ((.05, .05, .052), .5, .45), 'Brass': ((.50, .33, .11), .8, .35), 'Bullet': ((.42, .20, .09), .8, .35)}
    first = min(int(n[6:]) for g, n, _ in parts if n.startswith('round_'))
    keep = []
    for g, n, o in parts:
        if n == 'strip_plate' or n.startswith('clip_'):
            keep.append(o)
        elif n in ('round_%d' % first, 'bullet_%d' % first):
            for i in range(-6, 14):
                c = b.duplicate(o)
                c.data.transform(Matrix.Translation((0, (i - first) * PITCH, 0)))
                keep.append(c)
    for o in list(bpy.data.objects):
        if o not in keep:
            bpy.data.objects.remove(o)
    for o in keep:
        for slot in o.material_slots:
            name = slot.material.name.split('.')[0].lstrip('=')
            slot.material = bpy.data.materials.get('=' + name) or material('=' + name, *colours[name])
    o = b.join(keep, 'strip')
    corners = np.array([v.co for v in o.data.vertices])
    o.data.transform(Matrix.Translation(-Vector((corners.min(0) + corners.max(0)) / 2)))
    o.data.transform(Matrix.Rotation(math.pi, 4, 'Y'))
    other = b.duplicate(o)
    o.data.transform(Matrix.Translation((0.050, 0.030, 0)))
    other.data.transform(Matrix.Translation((-0.050, -0.030, 0)))
    picture(os.path.join(a.out, 'Maps', 'ii_it-breda37-m.bmp'), (90, 62), 7, (0, 0, 0), 0.46, 38)


def main():
    a = options()
    if 'paint' in a.stage:
        for number in a.levels:
            paint_level(a, number)
    if 'gun' in a.stage:
        levels = [k.Level(a, n) for n in range(len(DISTANCES))]
        for stance in STANCES:
            build_gun(a, levels, stance)
    if 'picture' in a.stage:
        build_pictures(a)


if __name__ == '__main__':
    main()
