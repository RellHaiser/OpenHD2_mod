"""Builds the Japanese Type 92 heavy machine gun ("Type 97" in the game's files) in place of the game's two models of it:

    w_97Crouch   on its tripod, the gunner crouches
    w_97Stand    in the opening of a bunker's wall, the gunner stands. The game's has nothing under its fork; here a pillar goes down to the ground inside the wall
    *_f00_00.5DS a shot of each: the strip moves on by a round, the empty case flies out to the right, the gun jumps, the eye shakes a little

    blender -b --factory-startup -P tools/build_type92.py -- --glb DIR --game DIR --out DIR [--size N] [--stage paint,gun,picture] [--levels 0,1,2,3] [--maps]

--glb   holds Type92_0.glb to Type92_3.glb: levels of detail from tools/type92_source.py and Sculta
--game  the stock w_97Crouch.4ds, w_97Stand.4ds and their _f00_00.5DS (models.dta), and w_1919Crouch.4ds (SabreSquadron.dta), whose material the new ones are made after
--out   gets Models/, Maps/w_type92*.bmp, the inventory's picture Maps/wi_jp-tp92.bmp, and the painted levels as paint_*.blend, which the stages "gun" and "picture" read
--maps  also writes the pictures' normal and specular maps for OpenHD2 (the far levels': the specular map only)

Names, item, limits of aim and the gunner's poses are the game's, so every mission that has the gun shows the new one. It is as large as the real one (the game's standing gun
was a fifth smaller), so its trunnion is farther ahead: the grips are where the poses have the hands. The sources are described in type92_source.py. The game's frames:

    lafeta              the tripod, or the pillar
    SEAT00              the gunner
      HORT00            turns
        rotace01        the fork and the elevating gear
        VERT00          tilts about the trunnion
          zdvih         the elevating arc
          BARREL00_00   the gun, with the muzzle, the eye, the hands, the strip (mag3) and the case that flies out (naboj06)
"""
import os
import sys

import bpy
import bmesh
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_breda37 as w        # noqa: E402
import build_m1919 as m          # noqa: E402
import build_mg34 as b           # noqa: E402
import build_mg34_lafette as l   # noqa: E402
import build_pak40 as k          # noqa: E402
import build_strips as strips    # noqa: E402
import hd2_4ds as h              # noqa: E402
import hd2_5ds as h5             # noqa: E402
import type92_paint              # noqa: E402

DISTANCES = w.DISTANCES
GUN, MOUNT = ('gun', 'strip', 'case'), ('swivel', 'arc', 'tripod', 'post')
ASIDE = {'tripod': 6.0, 'post': 3.0, 'case': -3.0}          # metres to the left, in the source
NAMES = {0: ('w_type92gun.bmp', 'w_type92mnt.bmp'), 1: ('w_type92loda.bmp',), 2: ('w_type92lodb.bmp',), 3: ('w_type92lodc.bmp',)}
w.SOURCE, w.paint = 'Type92', type92_paint
w.GUN, w.MOUNT, w.PAGES, w.NAMES, w.ASIDE = GUN, MOUNT, {0: (GUN, MOUNT)}, NAMES, ASIDE
k.AXLE, k.BODIES, k.ALONE = 0.0, (('gun',), ('strip',), ('case',), ('swivel',), ('arc',), ('tripod',), ('post',)), ()

# ---- places in the source, millimetres ----
K = .9686
PIN = (65.5 - 70) * K                        # the trunnion under the bore
SIGHT = (-46.0, 52.0)                        # the line of sight: to the left, up. Both sights stand on the gun's right
EYE = -612.0                                 # the first-person eye, behind the grips: nothing of the gun is nearer than the game draws
MUZZLE = (1197 - 563) * K
MEET = 40000.0                               # the shots meet the line of the sights this far ahead
GRIP, PALM = (-510.0, 62.6, -153.6), (-20.0, 3.0, 5.0)       # a grip's middle; the hands' frames are behind it, farther out and higher
CHAMBER = -159.0                             # the middle of the case before it is thrown out
PITCH = 0.0127                               # of the rounds on the strip
RECOIL, FRAMES = 0.006, 8
SHAKE = ((0, 0.0, 0.0), (1, 0.6, 0.15), (2, -0.3, -0.2), (3, 0.0, 0.0), (FRAMES, 0.0, 0.0))      # at rest when the next shot leaves
STEP = ((0, 0.0), (1, 0.45), (2, 1.0), (3, 0.0), (FRAMES, 0.0))      # the strip: at the third frame every round is where the next one was
# the case: frame, right, up, ahead. Out between the strip and its flap, then it falls
CASE = ((0, 0, 0, 0), (1, .085, -.0165, -.004), (2, .175, -.022, -.018), (3, .270, -.055, -.036), (4, .365, -.115, -.054), (5, .455, -.200, -.070))


class Stance:
    def __init__(self, model, mount, bore, ahead):
        """`bore`, `ahead`: metres over the ground, and from the model's origin to the trunnion."""
        self.model, self.mount, self.pin = model, mount, (0.0, bore + PIN / 1000, ahead)


STANCES = (Stance('w_97Crouch', 'tripod', 0.954, 0.325), Stance('w_97Stand', 'post', 1.442, 0.400))


def build_gun(a, levels, stance):
    """The game's frames of the same names, with new meshes and places."""
    rig = h.load(os.path.join(a.game, stance.model + '.4ds'))
    old = {f['name'].lower(): f for f in rig['frames']}
    names = k.textures(levels)
    donor = next(q for q in h.load(os.path.join(a.game, 'w_1919Crouch.4ds'))['materials'] if q['diffuse_map'].upper() == 'W_1919FPV.BMP')
    rig['materials'] = [b.textured(donor, n) for n in names]
    number = {n: i + 1 for i, n in enumerate(names)}
    like, pin, seat = old['barrel00_00'], stance.pin, old['seat00']['pos']
    total = [0] * len(levels)

    def lods(groups, origin, count=len(levels)):
        made = []
        for i, level in enumerate(levels[:count]):
            meshes = [level.mesh([g], (np.eye(3), np.array(origin)), DISTANCES[i], number, (np.eye(3), np.array((ASIDE.get(g, 0.0), pin[1] - PIN / 1000, pin[2])))) for g in groups]
            made.append(m.merged(meshes))
            total[i] += len(made[-1]['vertices']) // 32
        if count < len(levels):
            made[-1]['distance'] = DISTANCES[-2] ** 2
        return made

    def at(x, y, z):                                     # a source place in the space of the gun's frame, which is at the trunnion
        return (-y / 1000, (z - PIN) / 1000, x / 1000)

    frames = [l.visual(like, 'lafeta', 0, (0, 0, 0), lods((stance.mount,), (0, 0, 0))),
              dict(old['seat00']),
              dict(old['hort00'], parent=2, pos=l.minus(pin, seat)),
              l.visual(like, 'rotace01', 3, (0, 0, 0), lods(('swivel',), pin)),
              dict(old['vert00'], parent=3, pos=(0.0, 0.0, 0.0)),
              l.visual(like, 'zdvih', 5, (0, 0, 0), lods(('arc',), pin)),
              dict(l.visual(like, 'BARREL00_00', 5, (0, 0, 0), lods(('gun',), pin)), params=like['params']),
              l.visual(like, 'mag3', 7, (0, 0, 0), lods(('strip',), pin, 3)),
              l.visual(like, 'naboj06', 7, at(CHAMBER, 0, 0), lods(('case',), tuple(np.add(pin, at(CHAMBER, 0, 0))), 3))]   # turns about its middle
    if 'lafeta' in old:
        frames[0]['params'] = old['lafeta']['params']

    def dummy(name, pos, rot=(0.0, 0.0, 0.0, 1.0)):
        frames.append(dict(old[name], parent=7, pos=tuple(pos), rot=tuple(rot)))

    eye = at(EYE, *SIGHT)
    shot = np.subtract(at(EYE + MEET, *SIGHT), at(MUZZLE, 0, 0))
    dummy('shdum00', at(MUZZLE, 0, 0), k.quat(k.onto((0, 0, 1), shot / np.linalg.norm(shot))))
    dummy('camerafpv', eye)
    if stance.model == 'w_97Stand':                      # (the game shows no third person here: NO3RD)
        dummy('camera3rd', eye)
    else:                                                # where it was
        was = np.array(old['camera3rd']['pos']) + old['barrel00_00']['pos'] + old['hort00']['pos'] + seat
        dummy('camera3rd', was - pin, old['camera3rd']['rot'])
    for name, side in (('lws', 1), ('rws', -1)):         # the palms on the grips, thumbs up
        dummy(name, at(GRIP[0] + PALM[0], side * (GRIP[1] + PALM[1]), GRIP[2] + PALM[2]), old[name]['rot'])
    strips.mark(frames, strips.GUNS['type92'])
    rig['frames'] = frames
    h.save(rig, os.path.join(a.out, 'Models', stance.model + '.4ds'))
    print('%s: %s vertices' % (stance.model, total), flush=True)
    build_shot(a, stance.model, {f['name']: f for f in frames})


def build_shot(a, name, frames):
    still = (0.0, 0.0, 0.0, 1.0)

    def moved(f, right=0.0, up=0.0, ahead=0.0):
        x, y, z = frames[f]['pos']
        return (x + right, y + up, z + ahead)

    eye = next(f for f in frames if f.lower() == 'camerafpv')
    kick = ((0, 0.0), (1, RECOIL), (3, 0.0), (FRAMES, 0.0))
    turn = [(t, tuple(k.quat(k.pitch(up) @ k.yaw(side)))) for t, up, side in SHAKE]
    fly = [(t, moved('naboj06', *v)) for t, *v in CASE]
    spin = [(0, still), (1, tuple(k.quat(k.yaw(5))))] + [(t, tuple(k.quat(k.pitch(-22 * (t - 1)) @ k.yaw(5 + 9 * (t - 1))))) for t in (2, 5)]
    objects = [('BARREL00_00', {'rot': [(0, still), (FRAMES, still)], 'pos': [(t, moved('BARREL00_00', ahead=-d)) for t, d in kick]}),
               (eye, {'rot': turn, 'pos': [(t, moved(eye, ahead=d)) for t, d in kick]}),
               ('mag3', {'pos': [(t, moved('mag3', right=PITCH * u)) for t, u in STEP]}),
               ('naboj06', {'rot': spin, 'pos': fly, 'scale': [(0, (1, 1, 1)), (4, (1, 1, 1)), (5, (.01, .01, .01)), (FRAMES, (.01, .01, .01))]})]
    donor = h5.load(os.path.join(a.game, name + '_f00_00.5DS'))
    with open(os.path.join(a.out, 'Models', name + '_f00_00.5DS'), 'wb') as f:
        f.write(h5.build(FRAMES, objects, donor['raw'][6:14]))


def build_picture(a):
    """The gun on its tripod for the inventory, from the painted level."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for i, page in enumerate(w.PAGES[0]):
        with bpy.data.libraries.load(os.path.join(os.path.abspath(a.out), 'paint_0_%d.blend' % i)) as (_, target):
            target.objects = ['page%d' % i]
        o = target.objects[0]
        bpy.context.scene.collection.objects.link(o)
        o.data.materials.clear()
        o.data.materials.append(w.material('page%d' % i, bpy.data.images.load(os.path.join(os.path.abspath(a.out), 'Maps', NAMES[0][i]))))
        o.data.polygons.foreach_set('material_index', [0] * len(o.data.polygons))
        groups, mesh = o['groups'].split(), bmesh.new()
        mesh.from_mesh(o.data)
        tag = mesh.faces.layers.int['group']
        bmesh.ops.delete(mesh, geom=[f for f in mesh.faces if groups[f[tag]] in ('post', 'case')], context='FACES')
        for v in {v for f in mesh.faces if groups[f[tag]] == 'tripod' for v in f.verts}:
            v.co.y -= ASIDE['tripod']
        mesh.to_mesh(o.data)
    w.picture(os.path.join(a.out, 'Maps', 'wi_jp-tp92.bmp'), (-28, 9), 0, (0.02, 0, -0.47), 2.52, 92)


def main():
    a = w.options()
    if 'paint' in a.stage:
        for number in a.levels:
            w.paint_level(a, number)
    if 'gun' in a.stage:
        levels = [k.Level(a, n) for n in range(len(DISTANCES))]
        for stance in STANCES:
            build_gun(a, levels, stance)
    if 'picture' in a.stage:
        build_picture(a)


if __name__ == '__main__':
    main()
