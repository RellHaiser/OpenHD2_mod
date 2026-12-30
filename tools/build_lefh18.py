"""Builds the 10.5 cm leFH 18/40 in place of the game's "17mm kanon" (item 41), under the names of the stock files:

    la_kan17mm, la_kan17mmW                      the gun, green and in the snow, five levels each
    la_kan17mm_f00_00.5DS, la_kan17mmW_f00_00    a shot: the barrel runs back and out again, then the breech opens and the case slides out
    cla_kan17mm, cla_kan17mmW                    the wrecks (the game has none for the green one)
    sla_kan17mm.6ds, sla_kan17mmW.6ds            the shapes that throw the shadow

    blender -b --factory-startup -P tools/build_lefh18.py -- --glb DIR --game DIR --out DIR [--size N] [--stage paint,gun] [--coats g,w] [--maps]

--glb   holds LeFH18_0.glb to LeFH18_3.glb: levels of detail from tools/lefh18_source.py and Sculta
--game  the stock la_kan17mmW.4ds (the one of Patch.dta) and cla_kan17mmW.4ds (SabreSquadron.dta)
--out   gets Models/, Maps/la_lefh18*.bmp, and the painted levels as paint_*.blend, which the stage "gun" reads
--maps  also writes the pictures' normal and specular maps for OpenHD2 (the far levels': the specular map only; the wrecks': none)

The work is build_pak40.py's; here is what differs. Both guns get the frames of the stock la_kan17mmW:

    HORT00                  turns the whole gun, wheels and trails too, as the stock one does
      Static                shield, upper and lower carriage; below it LWS and RWS, the gunner's hands
      kolo00, kolo01        the wheels, left and right (one mesh, turned about)
      Vzpera00, 01          the trails
      VERT00                the trunnions
        Nehybsa01           the cradle, with CAMERAFPV
        BARREL00_00         barrel, breech and brake; below it zaver, the breech block, and nabojnice, the case
"""
import math
import os
import re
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
import hd2_4ds as h              # noqa: E402
import hd2_5ds as h5             # noqa: E402
import lefh18_paint as paint     # noqa: E402

pak.AXLE = AXLE = -0.033                     # where the stock gun's axle stands, ahead of the model's origin
BORE, RAIL = 1.240, 1.090                    # heights in the source: the bore, the top of the cradle
TRUNNION = (-0.420, BORE)                    # source x, z
HINGE = (-0.400, 0.452, 0.590)               # the left trail's
GROUPS = ('barrel', 'cradle', 'upper', 'shield', 'lower', 'wheel', 'trail_l', 'trail_r', 'block', 'case')
PAGES = {0: (('barrel',), ('shield',), ('cradle', 'upper'), ('lower', 'wheel', 'trail_l', 'trail_r'))}
PARTS = {'Static': ('upper', 'shield', 'lower'), 'kolo00': ('wheel',), 'kolo01': ('wheel',), 'Vzpera00': ('trail_l',), 'Vzpera01': ('trail_r',),
         'Nehybsa01': ('cradle',), 'BARREL00_00': ('barrel',), 'zaver': ('block',), 'nabojnice': ('case',)}
STANDING = ('upper', 'shield', 'lower', 'trail_l', 'trail_r', 'wheel')
TILTING = ('Nehybsa01', 'BARREL00_00', 'zaver', 'nabojnice')
# name, coat, degrees up at rest, the barrel's limits (the stock guns')
GUNS = (('la_kan17mm', 'g', 0, 'itemid41,up25,down0,left0,right0,matid15,hs30,vs10'),
        ('la_kan17mmW', 'w', 35, 'itemid41,up15,down25,left25,right25,matid15,hs25,vs35'))


# ---- the levels --------------------------------------------------------------------------------------------

def load(a, number):
    """[(group, part, object)] of a source level, in metres, places applied."""
    b.reset()
    bpy.ops.import_scene.gltf(filepath=os.path.join(a.glb, 'LeFH18_%d.glb' % number))
    parts = []
    for o in [o for o in bpy.context.scene.objects if o.type == 'MESH']:
        group, name = (re.sub(r'\.\d+$', '', n) for n in (o.parent.name, o.name))
        o.data = o.data.copy()
        o.data.transform(o.matrix_world)
        o.parent, o.matrix_world = None, Matrix()
        parts.append(['block' if name in pak.BLOCK else group, name, o])
    for o in [o for o in bpy.context.scene.objects if o.type != 'MESH']:
        bpy.data.objects.remove(o)
    return parts


def dress(parts):
    """The materials' names by place: what the paint needs to know and the source does not say."""
    for group, name, o in parts:
        slot = o.data.materials[0].name.split('.')[0]
        if slot == 'PakPaint':
            slot = 'LowPaint' if group in pak.LOW else 'Barrel' if group == 'barrel' else slot
        me = o.data
        me.materials.clear()
        for n in [slot] + (['Inside', 'Rails'] if name == 'cradle' else []):
            me.materials.append(bpy.data.materials.get('=' + n) or bpy.data.materials.new('=' + n))
        for p in me.polygons:
            (_, y, z), n = p.center, p.normal
            p.material_index = (0 if name != 'cradle' else 2 if z > RAIL - .001 else
                                1 if abs(y) < .1035 and RAIL - .165 < z < RAIL - .005 and (n.z > .1 or n.y * y < -.02) else 0)


def paint_level(a, number):
    """One level as a file of its own: an object for each page, laid out once and painted in every coat."""
    start = time.time()
    parts = load(a, pak.SOURCES[number])
    for _, _, o in parts:
        pak.weld(o)
    pages = PAGES.get(number, (tuple(g for g in GROUPS if g not in pak.ALONE),))
    pages = [(k, page) for k, page in enumerate(pages) if number or k in a.pages]
    # (A wreck has these levels and has lost a wheel: what the wheel hides must stay.)
    pak.BODIES = (('barrel',), ('cradle',)) + ((STANDING,) if number in (0, 3) else (STANDING[:-1], STANDING[-1:]))
    pak.drop_hidden(parts, {g for _, page in pages for g in page})
    dress(parts)
    size = a.size or pak.SIZES[number]
    done = []
    for k, page in pages:
        groups = list(page) + ([g for g in pak.ALONE if number < 2 or g == 'block'] if 'barrel' in page else [])
        groups = [g for g in groups if any(q == g for q, _, _ in parts)]
        made = []
        for g in groups:
            o = b.join([o for q, _, o in parts if q == g], g)
            if number in pak.FAR:
                b.decimate(o, pak.FAR[number])
            b.shade(o, 40 if number < 2 else 55)
            tag = o.data.attributes.new('group', 'INT', 'FACE')
            tag.data.foreach_set('value', [groups.index(g)] * len(o.data.polygons))
            made.append(o)
        o = b.join(made, 'page%d' % k)
        o['groups'] = ' '.join(groups)
        pak.lay_out(o, 0.0012 if size > 1000 else 0.004, 'CONVEX' if 'shield' in page else 'CONCAVE')
        name = 'la_lefh18?%s.bmp' % ('%d' % (k + 1) if number == 0 else 'abcd'[number - 1])
        o['texture'] = name
        plain = [s.material for s in o.material_slots]
        for coat in a.coats:
            for s, n in zip(o.material_slots, plain):
                s.material = n
            picture = os.path.join(a.out, 'Maps', name.replace('?', coat))
            b.save_bmp(paint.bake([o], size, make=paint.COATS[coat]), picture)
            if a.maps:
                for s, n in zip(o.material_slots, plain):
                    s.material = n
                pak.surface(o, size, picture[:-4], paint.COATS[coat], number == 0)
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
    print('level %d: %d triangles' % (number, sum(len(o.data.polygons) for o in done)), flush=True)


# ---- the gun -----------------------------------------------------------------------------------------------
# About the trunnions, the gun level (x right, y up, z ahead): the eye looks through the slot of the shield, along the recuperator.
EYE, BEHIND = (0.0, 0.365, 0.200), {'la_kan17mm': ((0.0, 0.888, -3.599), 0), 'la_kan17mmW': ((0.0, -0.100, -3.700), 25)}
MUZZLE, SHELL = 2.720, 1.700
SEAT = (-0.520, 0.0, -1.214)                 # the item has no gunner's pose of its own: he crouches as in !drep1.5DS
GRIPS = {'LWS': (-0.434, 0.770, -0.680), 'RWS': (-0.306, 0.740, -0.759)}
SHOT = 110                                   # frames, 25 a second
# The barrel's way back; the hop of the whole gun about its spades (degrees, metres back); the eye's kick (degrees), on top of that.
RUN = ((0, 0), (1, .40), (2, .72), (3, .80), (5, .77), (8, .62), (12, .39), (16, .19), (20, .06), (23, 0), (SHOT, 0))
HOP = ((0, 0, 0), (1, .35, .014), (2, .75, .030), (3, .85, .036), (4, .66, .034), (6, .22, .026), (8, .0, .016), (11, 0, .005), (14, 0, 0), (SHOT, 0, 0))
KICK = ((0, 0), (1, .9), (2, 1.3), (3, .7), (4, .0), (5, -.35), (6, -.2), (8, .1), (10, 0), (SHOT, 0))
SPADES = -2.700
OPEN = ((0, 0), (44, 0), (49, .150), (92, .150), (97, 0), (SHOT, 0))                       # the block, to the right
CASE = ((0, 0, 0, 0), (47, 0, 0, 0), (49, .12, 0, 0), (51, .40, 0, 0), (53, .56, .06, -14), (55, .68, .20, -5), (57, .80, .247, 0),
        (61, 1.02, .247, 0), (64, 1.16, .26, -6), (67, 1.28, .42, -40), (70, 1.36, .72, -80), (SHOT, 1.36, .72, -80))      # back, down, turned
GONE = 70                                    # when the case has fallen out of sight


def lifted(degrees):
    """What moves the level gun's parts to `degrees` up, in the world."""
    return pak.about(pak.to_game((TRUNNION[0], 0, BORE)), pak.pitch(degrees))


def rig(a, name, up, limits):
    """The stock model with its frames moved to where the new gun has them."""
    model = h.load(os.path.join(a.game, 'la_kan17mmW.4ds'))
    frames = model['frames']
    grips = {n: pak.place_of(frames, f)[0] for n in GRIPS for f in frames if f['name'] == n}
    by = {f['name']: f for f in frames}
    static = frames.index(by['Static']) + 1
    for n in GRIPS:
        by[n]['parent'] = static
    gone = [frames.index(by[n]) for n in ('kolo02', 'kolo03')]                              # (the handwheels are in Static)
    frames = [f for i, f in enumerate(frames) if i not in gone]
    for f in frames:
        f['parent'] -= sum(i < f['parent'] for i in gone)
    model['frames'] = frames
    trunnion, still = pak.to_game((TRUNNION[0], 0, BORE)), np.eye(3)
    tilt = pak.pitch(up)
    move = lambda n, turn, pos: pak.move_to(frames, by[n], turn, pos)                       # noqa: E731
    move('Static', still, (0, .9, 0))
    move('VERT00', still, trunnion)
    move('Nehybsa01', tilt, trunnion)
    move('BARREL00_00', tilt, trunnion)
    move('CAMERAFPV', tilt, trunnion + np.array(EYE) @ tilt)
    at, look = BEHIND[name]
    move('CAMERA3RD', pak.pitch(look), trunnion + np.array(at))
    move('SHDUM00', tilt, trunnion + np.array((0, 0, MUZZLE)) @ tilt)
    move('projectile', tilt, trunnion + np.array((0, 0, SHELL)) @ tilt)
    for n, side in (('kolo00', 1), ('kolo01', -1)):
        move(n, still, pak.to_game((0, side * .9, .55)))
    for n, side in (('Vzpera00', 1), ('Vzpera01', -1)):
        move(n, still, pak.to_game((HINGE[0], side * HINGE[1], HINGE[2])))
    move('SEAT00', still, SEAT)
    for n, p in GRIPS.items():
        move(n, grips[n], p)
    by['BARREL00_00']['params'] = by['Nehybsa01']['params'] = by['projectile']['params'] = limits
    for n, x in (('zaver', -.82), ('nabojnice', -.65)):
        by[n] = pak.new_visual(frames, by['projectile'], n, by['BARREL00_00'])
        move(n, tilt, trunnion + (pak.to_game((x, 0, BORE)) - trunnion) @ tilt)
    return model, by


def materials(levels, donor, coat):
    """The levels' textures in a coat, and the number of each."""
    names = pak.textures(levels)
    return [b.textured(donor, n.replace('?', coat)) for n in names], {n: i + 1 for i, n in enumerate(names)}


def build_gun(a, levels, name, coat, up, limits):
    model, by = rig(a, name, up, limits)
    frames = model['frames']
    shell = by['projectile']['lods'][0]['groups'][0]['material']
    used = model['materials'][shell - 1]
    model['materials'], number = materials(levels, model['materials'][0], coat)
    model['materials'].append(used)
    for l in by['projectile']['lods']:
        for g in l['groups']:
            g['material'] = len(model['materials'])
    total = [0] * 5
    for n, groups in PARTS.items():
        lods, place = [], pak.place_of(frames, by[n])
        for i, level in enumerate(levels):
            if any(g in level.groups for g in groups):
                lods.append(level.mesh(groups, place, pak.DISTANCES[i], number, lifted(up) if n in TILTING else None, n == 'kolo01'))
                total[i] += len(lods[-1]['vertices']) // 32
        if len(lods) == 5:
            lods[-1]['distance'] = 0.0
        by[n]['lods'] = lods
    h.save(model, os.path.join(a.out, 'Models', name + '.4ds'))
    print('%s: %s vertices' % (name, total), flush=True)
    build_shot(a, name, frames, by)
    build_shadow(a, levels[-1], name, frames, by)
    return model


def build_shot(a, name, frames, by):
    def keyed(places, parent, scale=None):
        rot, way = [], []
        for t, turn, pos in places:
            q = np.array(pak.quat(turn @ parent[0].T))
            rot.append((t, tuple(q if not rot or q @ np.array(rot[-1][1]) >= 0 else -q)))
            way.append((t, tuple((pos - parent[1]) @ parent[0].T)))
        keys = {'rot': rot, 'pos': way}
        if scale:
            keys['scale'] = [(t, (v, v, v)) for t, v in scale]
        return keys

    def moved(n, extra=None):
        """With the hop of the whole gun."""
        turn, pos = pak.place_of(frames, by[n])
        places, pivot = [], np.array((0, 0, SPADES))
        for t in range(SHOT + 1):
            degrees, back = pak.between(HOP, t)
            r = pak.pitch(degrees)
            q, p = extra(t, turn, pos) if extra else (turn, pos)
            places.append((t, q @ r, (p - pivot) @ r + pivot - (0, 0, back)))
        return n, keyed(places, pak.place_of(frames, frames[by[n]['parent'] - 1]))

    objects = [moved(n) for n in ('Static', 'kolo00', 'kolo01', 'Vzpera00', 'Vzpera01', 'Nehybsa01')]
    objects.append(moved('BARREL00_00', lambda t, q, p: (q, p - q[2] * pak.between(RUN, t)[0])))
    barrel = pak.place_of(frames, by['BARREL00_00'])
    # (The eye hangs below the cradle, which hops: only the kick is its own.)
    cradle = pak.place_of(frames, by['Nehybsa01'])
    turn, pos = pak.place_of(frames, by['CAMERAFPV'])
    objects.append(('CAMERAFPV', keyed([(t, pak.pitch(pak.between(KICK, t)[0]) @ turn, pos) for t in range(SHOT + 1)], cradle)))
    turn, pos = pak.place_of(frames, by['zaver'])
    objects.append(('zaver', keyed([(t, turn, pos + turn[0] * pak.between(OPEN, t)[0]) for t in range(SHOT + 1)], barrel)))
    turn, pos = pak.place_of(frames, by['nabojnice'])
    flight = []
    for t in range(SHOT + 1):
        back, down, degrees = pak.between(CASE, t)
        flight.append((t, pak.pitch(degrees) @ turn, pos - turn[1] * down - turn[2] * back))
    flight[-1] = (SHOT, turn, pos)
    objects.append(('nabojnice', keyed(flight, barrel, ((0, 1), (GONE - 1, 1), (GONE, .01), (SHOT - 1, .01), (SHOT, 1)))))
    with open(os.path.join(a.out, 'Models', name + '_f00_00.5DS'), 'wb') as f:
        f.write(h5.build(SHOT, objects))


def build_shadow(a, level, name, frames, by):
    """The game throws a shadow with these meshes, each at the gun's frame of the same name. (The stock gun has none: its shadow model never became a .6ds.)"""
    number = {t: 1 for t in pak.textures([level])}
    up = next(g[2] for g in GUNS if g[0] == name)
    parts = [(n, level.mesh(groups, pak.place_of(frames, by[n]), 0.0, number, lifted(up) if n in TILTING else None, n == 'kolo01'))
             for n, groups in PARTS.items() if n not in ('zaver', 'nabojnice')]
    with open(os.path.join(a.out, 'Models', 's%s.6ds' % name), 'wb') as f:
        f.write(build_shadows.convert({'stamp': bytes(8), 'frames': []}, parts))


# ---- the wrecks --------------------------------------------------------------------------------------------

def burn(a, names):
    """The green gun's textures after a fire: both wrecks have them."""
    for n in names:
        image = bpy.data.images.load(os.path.join(os.path.abspath(a.out), 'Maps', n.replace('?', 'g')))
        px = np.empty(4 * image.size[0] * image.size[1], 'f4')
        image.pixels.foreach_get(px)
        b.save_bmp(m.burnt(1.9 * px.reshape(image.size[1], image.size[0], 4)[..., :3].astype(float), 2 if image.size[0] > 256 else 1),
                   os.path.join(a.out, 'Maps', 'c' + n.replace('?', '')))


def build_wreck(a, levels, name, up, intact):
    """The left wheel is off, the gun lies on its drum, the barrel, run back, has sunk.

    The game takes only a part's mesh and rotation from this file and leaves it where the intact gun has it (C_StaticWeapon::CopyPart), below frames that
    keep the aim. So every frame stands here as in the gun, and what has moved is in the mesh. A part that the wreck lacks stays as it was, unburnt."""
    model = h.load(os.path.join(a.game, 'cla_kan17mmW.4ds'))
    intact = intact['frames']
    live = {f['name']: f for f in intact}
    donor, names = model['materials'][0], pak.textures(levels)
    model['materials'] = [b.textured(donor, 'c' + n.replace('?', '')) for n in names]
    number = {n: i + 1 for i, n in enumerate(names)}
    body = pak.about((.9, 0, AXLE), pak.roll(9.5))
    left, right = pak.to_game(HINGE), pak.to_game((HINGE[0], -HINGE[1], HINGE[2]))
    sunk = lifted(up - 10 if up else -3)
    run = np.eye(3), np.array((0, 0, -.55))
    parts = {
        'Static': (('upper', 'shield', 'lower'), body), 'Nehybsa01': (('cradle',), pak.then(sunk, body)),
        'BARREL00_00': (('barrel', 'block'), pak.then(pak.then(run, sunk), body)),
        'Vzpera00': (('trail_l',), pak.then(pak.about(left, pak.pitch(-9.5)), body)),
        'Vzpera01': (('trail_r',), pak.then(pak.about(right, pak.pitch(5.0)), body)),
        'kolo01': (('wheel',), pak.about((.9, 0, AXLE), pak.roll(5.0) @ pak.yaw(4), (.03, -.01, 0))),
        'kolo00': (('wheel',), pak.about((-.9, .55, AXLE), pak.roll(87.0) @ pak.yaw(30), (-.80, -.445, .50))),
    }
    model['frames'] = [f for f in model['frames'] if f['name'] in parts]
    total = [0] * 3
    for f in model['frames']:
        groups, change = parts[f['name']]
        place = pak.place_of(intact, live[f['name']])
        pak.move_to(model['frames'], f, *place)
        f['lods'] = [l.mesh(groups, place, d, number, change, f['name'] == 'kolo01') for l, d in zip(levels, (14.0, 40.0, 0.0))]
        total = [t + len(l['vertices']) // 32 for t, l in zip(total, f['lods'])]
    for n in ('zaver', 'nabojnice', 'projectile'):           # the block is in the barrel's mesh, case and shell are gone
        f = m.burnt_away(live[n], n, 1)
        pak.move_to(model['frames'], f, *pak.place_of(intact, live[n]))
        model['frames'].append(f)
    h.save(model, os.path.join(a.out, 'Models', 'c%s.4ds' % name))
    print('c%s: %s vertices' % (name, total), flush=True)


def main():
    coats = 'g,w'
    if '--coats' in sys.argv:
        i = sys.argv.index('--coats')
        coats = sys.argv[i + 1]
        del sys.argv[i:i + 2]
    a = pak.options()
    a.coats = coats.split(',')
    if 'paint' in a.stage:
        for n in a.levels:
            paint_level(a, n)
    if 'gun' in a.stage:
        levels = [pak.Level(a, n) for n in range(5)]
        ruined = [levels[n] for n in (1, 2, 4)]
        burn(a, pak.textures(ruined))
        for name, coat, up, limits in GUNS:
            build_wreck(a, ruined, name, up, build_gun(a, levels, name, coat, up, limits))


if __name__ == '__main__':
    main()
