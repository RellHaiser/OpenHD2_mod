"""Builds the Panzerkampfwagen VI Tiger: new meshes and textures on the game's own frames, for its three tanks and their wrecks.

    SCULTA_EXE=.../sculta blender -b --factory-startup -P tools/build_tiger.py -- --game MODELS --out DIR [--tank europe] [--stage body,turret,mech,far,wreck,model]
                                                                                  [--draft] [--shape] [--repaint]

--game    the unpacked game's models: La_tiger, La_tigerEv, la_tigerW and what belongs to them. Frames, names, seats and driving stay the game's
--tank    africa (La_tiger, Tunisia 1943), europe (La_tigerEv, late 1943) or winter (la_tigerW, the same under whitewash)
--out     gets Models/<model>.4ds, c<model>.4ds (wreck), DM<model>.4ds (hit zones), s<model>.4ds (shadow) and Maps/<name>.bmp (hull), ..t.bmp (turret),
          ..m.bmp (wheels, small things), ..l.bmp (levels 1 to 3), ..k.bmp and ..h.bmp (the tracks: solid, with holes), c<name>.bmp and cla_tigerk/h.bmp
--shape   no textures, to look at the shape

The game's tank carries its turret half a metre too far back. Here it stands where it belongs, and with it go its cameras, its hit zones and its shadow.
The shape is in tiger_source.py, tiger_parts.py and tiger_tracks.py, the paint in tiger_paint.py; the steps are those of build_jeep.py. docs/Vehicle_Pipeline.md explains them.
"""
import argparse
import json
import math
import os
import re
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_jeep as j              # noqa: E402
import build_mg34 as b              # noqa: E402
import hd2_4ds as h                 # noqa: E402
import paint                        # noqa: E402
import sculta                       # noqa: E402
import surf                         # noqa: E402
import tiger_paint as colours       # noqa: E402
import tiger_source as shape        # noqa: E402
import tiger_tracks as tracks       # noqa: E402
import vehicle_check                # noqa: E402

# model, wreck, hit zones, shadow, textures, paint, the tank of Tunisia?
TANKS = {'africa': ('La_tiger', 'cla_Tiger', 'DMLa_tiger', 'sla_tiger', 'tigeraf', colours.AFRICA, True),
         'europe': ('La_tigerEv', 'cLa_tigerEv', 'DMLa_tigerEv', 'sla_tigerEv', 'tigerev', colours.EUROPE, False),
         'winter': ('la_tigerW', 'cLa_tigerW', 'DMla_tigerW', 'sla_tigerW', 'tigerwi', colours.WINTER, False)}
METRES = (15.0, 31.0, 62.0, 0.0)                        # up to where each level is drawn
AHEAD = 0.5                                             # so far the turret moves
# What one sees from the seats, the driver's wheel: the game's own
KEPT = ('VIEW00', 'Torus01', 'ChamferBox01', 'VIEW01', 'Zamerovac01', 'VIEW02', 'Zamerovac02', 'VIEW03', 'ChamferBox03', 'SWHEEL')
STRIPS = {'STRIPR00': 1, 'STRIPL00': -1}
TURRET = 'turret'
M = 1e-3

j.SIZES[TURRET] = 2048
j.MOVING = ('WHO', 'WHI', 'SPR', 'IDL')
j.ROUND = ()
j.LAYOUTS = {}
j.TEXELS = {'telo__tub': 0.62, 'telo__drives': 0.7, 'telo__cheeks': 0.8, 'telo__noselinks': 0.8, 'telo__cables': 0.5, 'telo__lasttyres': 0.35, 'telo__lastdish': 0.5, 'telo__shackles': 0.5,
            'WHO__middle': 0.45, 'WHO__inner': 0.4, 'WHI__middle': 0.45, 'WHI__inner': 0.4, 'WHI__tyres': 0.7, 'SPR__drum': 0.4, 'IDL__drum': 0.45, 'WHO__dish': 1.3, 'WHI__dish': 1.0,
            'SPR__hub': 1.3, 'SPR__spokes': 1.2, 'SPR__rings': 0.8, 'IDL__disc': 1.2, 'telo__intakes': 1.2, 'telo__outlets': 1.2, 'vez__walls': 1.1, 'vez__ring': 0.4, 'vez__links': 0.8,
            'BARREL02_00__tube': 0.9, 'Mesh02__mufflers': 0.7, 'Mesh02__shields': 0.8}
FLAT = ('upper', 'tub', 'cheeks', 'block', 'plate', 'skirt', 'flap', 'guards', 'enginehatch')      # plates: every face is lit by itself


def frames_of(world):
    """j.source_of for this tank: X of a wheel is from the tank's middle, height and place along come from its frame."""
    def source_of(frame):
        m = re.match(r'WH([LR])(\d\d)$', frame)
        if not m:
            return frame, np.eye(3), 'vehicle'
        axle = int(m.group(2))
        _, y, z = world[frame][1]
        return {0: 'SPR', 8: 'IDL'}.get(axle, 'WHO' if axle % 2 else 'WHI'), j.half_turn(180 if m.group(1) == 'L' else 0), (0.0, y, z)
    return source_of


def turret_ahead(model, early):
    """The seats that carry the turret and the commander go ahead; exhausts go to the new mufflers.
    The early cupola is a drum with a thick lid, which the commander would see below his slit: his eye and slit are 90 mm higher."""
    for f in model['frames']:
        x, y, z = f['pos']
        if f['name'] in ('SEAT02', 'SEAT03'):
            f['pos'] = (x, y, z + AHEAD)
        if f['name'] in ('EXHAUST00', 'EXHAUST01'):
            f['pos'] = (math.copysign(0.380, x), y, z)
        if early and f['name'] in ('CAMERAFPVSed', 'VIEW03'):
            f['pos'] = (x, y + 0.09, z)


def parts_of(a, lv, folder, tag=''):
    """The parts of one level as Blender objects, x ahead, y left, z up, in metres; the moving ones beside the tank, the levels side by side."""
    glb = os.path.join(folder, '%s_%d.glb' % (tag or 'tank', lv))
    if os.path.exists(glb):
        os.remove(glb)
    code, said = sculta.run(shape.text(lv, a.early), glb)
    if code or not os.path.exists(glb):
        raise SystemExit(said)
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=glb)
    out = []
    for o in sorted((o for o in bpy.data.objects if o not in before and o.type == 'MESH'), key=lambda o: o.name):
        part = re.sub(r'_\d+$', '', o.name.split('.')[0])
        frame = part.split('__')[0]
        place = o.matrix_world.copy()
        o.data = o.data.copy()
        if frame in j.MOVING:
            place = Matrix.Translation((j.AWAY * (1 + j.MOVING.index(frame)), 0, 0)) @ place
        o.data.transform(place)
        o.matrix_world = Matrix()
        o.parent = None
        o['part'], o['paint'], o['level'] = part, o.data.materials[0].name.split('.')[0], lv
        o.data.transform(Matrix.Translation((0, j.AWAY * lv, 0)))
        out.append(o)
    return out


def flat_normals(o, names):
    me = o.data
    part = [v.value for v in me.attributes['part'].data]
    N = [Vector(c.vector) for c in me.corner_normals]
    for p in me.polygons:
        if names[part[p.index]][0].split('__')[1] in FLAT:
            for l in p.loop_indices:
                N[l] = p.normal.copy()
    me.normals_split_custom_set(N)


def specks(model, world, old):
    """A wheel's size in the game is the height of its mesh: where the new one is smaller, a speck above and below keeps the old height."""
    for f in model['frames']:
        if not re.match(r'WH[LR]\d\d$', f['name']):
            continue
        l = f['lods'][0]
        V = np.frombuffer(l['vertices'], '<f4').reshape(-1, 8)
        low, high = old[f['name']]
        axes, at = world[f['name']]
        inv = np.linalg.inv(np.array(axes))
        for y, short in ((low, V[:, 1].min() + at[1] - low), (high, high - V[:, 1].max() - at[1])):
            if short > 1e-4:
                n = len(l['vertices']) // 32
                p = (np.array((at[0], y, at[2])) - np.array(at)) @ inv
                l['vertices'] += np.array([(*p, 0, 1, 0, *V[0, 6:])] * 3, '<f4').tobytes()
                g = l['groups'][0]
                g['faces'] += np.array((n, n + 1, n + 2), '<u2').tobytes()


def put_tracks(model, world, wheels, solid, keyed):
    for f in model['frames']:
        if f['name'] in STRIPS:
            data, groups, n = b'', [], 0
            for (V, F), material in zip(tracks.mesh(wheels, STRIPS[f['name']]), (solid, keyed)):
                v, q = j.packed(V, F + n, place=world[f['name']])
                data += v
                n += len(V)
                groups.append({'faces': q, 'material': material})
            f['lods'] = [{'distance': 0.0, 'unk': 0, 'vertices': data, 'groups': groups}]


def see_through(model, places, eye='CAMERAFPVDriver', wide=32, high=20, reach=1.5, lean=-0.5):
    """The driver looks through our armour: faces turned to his eye, straight ahead of it and no further than `reach`, go. (From outside they are not seen: they are the backs of the plate and of the
    visor. The game draws a face from its front only, so the outer plate is no hindrance.)"""
    at = {f['name']: q for f, q in zip(model['frames'], places)}
    eye = np.array(at[eye][1])
    rays = np.array([(np.tan(np.radians(x)), np.tan(np.radians(y)), 1.0) for x in np.linspace(-wide, wide, 65) for y in np.linspace(-high, high, 41)])
    gone = {}
    for i, f in enumerate(model['frames']):
        if not f.get('lods') or f['name'] in KEPT or f['name'] in STRIPS:
            continue
        q = np.array(list(vehicle_check.VehicleChecker.points(f, places[i])))
        for g in f['lods'][0]['groups']:
            t = np.frombuffer(g['faces'], '<u2').reshape(-1, 3)
            a, u, w = q[t[:, 0]], q[t[:, 1]] - q[t[:, 0]], q[t[:, 2]] - q[t[:, 0]]
            n = np.cross(u, w)
            back = n[:, 2] < lean * np.linalg.norm(n, axis=1)
            hit = np.zeros(len(t), bool)
            for k in np.flatnonzero(back & (q[t][:, :, 2].max(1) > eye[2])):
                d = rays @ n[k]
                far = ((a[k] - eye) @ n[k]) / np.where(d < 0, d, -1.0)
                p = eye + rays * far[:, None] - a[k]
                uu, uw, ww = u[k] @ u[k], u[k] @ w[k], w[k] @ w[k]
                pu, pw, m = p @ u[k], p @ w[k], uu * ww - uw * uw
                b, c = (ww * pu - uw * pw) / m, (uu * pw - uw * pu) / m
                hit[k] = ((d < 0) & (far > 0) & (far < reach) & (b >= 0) & (c >= 0) & (b + c <= 1)).any()
            if hit.any():
                gone[f['name']] = gone.get(f['name'], 0) + int(hit.sum())
                g['faces'] = t[~hit].astype('<u2').tobytes()
    print("  the driver's view: without %s" % ', '.join('%d faces of %s' % (n, x) for x, n in gone.items()))


def laid_out(a, work, tex, parts, margin, how):
    """The parts as one object with its layout and its texture; returns its arrays. The layout takes longest: --repaint takes that of the last run."""
    kept = os.path.join(work, tex + '.blend')
    if a.repaint:
        bpy.ops.wm.open_mainfile(filepath=kept)
        o = bpy.data.objects[tex]
        names = [tuple(x) for x in json.loads(o['names'])]
    else:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        o, names = j.together(j.seen_only(parts()), tex)
        flat_normals(o, names)
        o.name = tex
        j.layout(o, margin)
        o['names'] = json.dumps(names)
        np.save(os.path.join(work, tex + '.npy'), [j.arrays(o, names)], allow_pickle=True)
        bpy.ops.wm.save_as_mainfile(filepath=kept, compress=True)
    if not a.shape:
        j.texture(o, names, tex, a, how)
    return np.load(os.path.join(work, tex + '.npy'), allow_pickle=True)[0]


def track_maps(a, name, dust, dusty, burnt=False):
    solid, keyed, full = tracks.textures(surf.par(paint.noise), dust, dusty, burnt)
    b.save_bmp(solid[::-1] / 255, os.path.join(a.out, 'Maps', name + 'k.bmp'))
    tracks.save_keyed(keyed, full, os.path.join(a.out, 'Maps', name + 'h.bmp'))


def beaten(o):
    """What the fire leaves: thin sheet that has warped, and the gun hanging down. Armour stays as it was."""
    frame, piece = o['part'].split('__')
    side = j.AWAY * o['level']
    if frame.startswith(('blatnik', 'Object03', 'Mesh01')) or piece in ('shields', 'covers', 'guards', 'filters', 'bin', 'binlids', 'filterplates'):
        P = np.array([v.co for v in o.data.vertices])
        P[:, 1] -= side
        P += np.stack([paint.noise(P, 2.6, 30 + i) - 0.5 for i in range(3)], 1) * 0.10 + np.stack([paint.noise(P, 8, 40 + i) - 0.5 for i in range(3)], 1) * 0.03
        P[:, 1] += side
        o.data.vertices.foreach_set('co', P.ravel())
    if frame in ('Barr01', 'BARREL02_00'):
        _, y, z = (v * M for v in shape.GUN)
        o.data.transform(Matrix.Translation((z, side, y)) @ Matrix.Rotation(math.radians(6.5), 4, 'Y') @ Matrix.Translation((-z, -side, -y)))


def wreck(a, donor, world, wheels, old, numbers, work):
    lost = ('hoses', 'lampglass', 'shovelhandle', 'glasses', 'scopeglass')

    def parts():
        left = []
        for o in [o for lv in (1, 2, 3) for o in parts_of(a, lv, work, 'w')]:
            if o['part'].split('__')[1] in lost:
                bpy.data.objects.remove(o)
            else:
                left.append(o)
                beaten(o)
        return left
    arr = laid_out(a, work, j.BURNT, parts, 0.0022, colours.burnt)
    if not a.shape:
        track_maps(a, 'cla_tiger', None, 0.3, True)
    material, solid, keyed = numbers
    out = j.assembled(donor, [(arr, material)], [world[f['name']] for f in donor['frames']], (0, 20.0, 45.0, 0.0), KEPT + tuple(STRIPS), 1.0)
    put_tracks(out, world, wheels, solid, keyed)
    specks(out, world, old)
    out = j.meshes_only(h.without_unused_materials(out), KEPT)
    j.report(out)
    h.save(out, os.path.join(a.out, 'Models', a.names[1] + '.4ds'))


def companions(a):
    """Hit zones and shadow are the game's, with the turret's share moved."""
    for name, moved in ((a.names[2], ('SEAT02', 'SEAT03')), (a.names[3], ('vez', 'Cylinder05', 'Prism01', 'BARREL00_00'))):
        m = h.load(os.path.join(a.game, name + '.4ds'))
        done = []
        for f in m['frames']:
            if f['name'] in moved and not (f['parent'] and m['frames'][f['parent'] - 1]['name'] in moved):
                f['pos'] = (f['pos'][0], f['pos'][1], f['pos'][2] + AHEAD)
                done.append(f['name'])
        print('  %s: moved %s' % (name, ', '.join(done)))
        h.save(m, os.path.join(a.out, 'Models', name + '.4ds'))


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--game', required=True)
    p.add_argument('--out', required=True)
    p.add_argument('--tank', default='africa', choices=sorted(TANKS))
    p.add_argument('--stage', default='body,turret,mech,far,wreck,model', help='all but the last can run at the same time')
    p.add_argument('--draft', action='store_true', help='textures of half the size')
    p.add_argument('--shape', action='store_true', help='no textures')
    p.add_argument('--repaint', action='store_true', help='only the textures again, on the last layout')
    a = p.parse_args(sys.argv[sys.argv.index('--') + 1:])
    a.stage = a.stage.split(',')
    if a.shape:
        j.layout = lambda o, margin: None
    a.names = TANKS[a.tank]
    model, _, _, _, maps, look, a.early = a.names
    a.jeep = j.Jeep(model, maps, None, (), (), (), look, (None,) * 4)
    a.jeep.maps[TURRET], a.jeep.bright[TURRET] = 'la_%st.bmp' % maps, None
    if a.draft:
        j.SIZES.update({k: v // 2 for k, v in j.SIZES.items()})
    work = os.path.join(a.out, 'work_' + a.tank)
    for d in (work, os.path.join(a.out, 'Models'), os.path.join(a.out, 'Maps')):
        os.makedirs(d, exist_ok=True)
    donor = h.load(os.path.join(a.game, model + '.4ds'))
    turret_ahead(donor, a.early)
    check = vehicle_check.VehicleChecker
    places = check.matrices(donor['frames'])
    world = {f['name']: q for f, q in zip(donor['frames'], places)}
    old, wheels = {}, {}
    for f in donor['frames']:
        m = re.match(r'WH([LR])(\d\d)$', f['name'])
        if m:
            y = [q[1] for q in check.points(f, world[f['name']])]
            old[f['name']] = min(y), max(y)
            if m.group(1) == 'R':
                wheels[int(m.group(2))] = (world[f['name']][1][2], (min(y) + max(y)) / 2, (max(y) - min(y)) / 2)
    j.source_of = frames_of(world)
    plain = next(m for m in donor['materials'] if m['flags'] == 0x840001)
    holes = next(m for m in donor['materials'] if m['flags'] == 0x20048001)
    n = len(donor['materials'])
    names = [a.jeep.maps[k] for k in (j.BODY, TURRET, j.MECH, j.FAR, j.BURNT)] + ['la_%sk.bmp' % maps, 'cla_tigerk.bmp']
    donor['materials'] += [b.textured(plain, x) for x in names] + [dict(b.textured(holes, x), flags=holes['flags'] | 0x10000000) for x in ('la_%sh.bmp' % maps, 'cla_tigerh.bmp')]      # (seen from both sides)
    body, turret, mech, far_, burnt, solid, burnt_solid, keyed, burnt_keyed = range(n + 1, n + 10)

    def which(o):
        frame, piece = o['part'].split('__')
        if frame in ('vez', 'Cylinder05', 'Barr01', 'BARREL02_00'):
            return TURRET
        return j.BODY if o['paint'] == 'Paint' and piece not in ('pins', 'shackles', 'clamps', 'toolclamps', 'jackfeet', 'filterplates') else j.MECH
    for tex in (j.BODY, TURRET, j.MECH):
        if tex in a.stage:
            laid_out(a, work, tex, lambda: [o for o in parts_of(a, 0, work, tex) if which(o) == tex], 0.0014, colours.painted)
    if 'far' in a.stage:
        laid_out(a, work, j.FAR, lambda: [o for lv in (1, 2, 3) for o in parts_of(a, lv, work, 'f')], 0.0022, colours.painted)
    if j.MECH in a.stage and not a.shape:
        track_maps(a, 'la_' + maps, look.dust, look.dusty)
    if 'wreck' in a.stage:
        wreck(a, donor, world, wheels, old, (burnt, burnt_solid, burnt_keyed), work)
    if 'model' in a.stage:
        sets = [(np.load(os.path.join(work, x + '.npy'), allow_pickle=True)[0], m) for x, m in ((j.BODY, body), (TURRET, turret), (j.MECH, mech), (j.FAR, far_))]
        out = j.assembled(donor, sets, places, METRES, KEPT + tuple(STRIPS), 1.0)
        put_tracks(out, world, wheels, solid, keyed)
        specks(out, world, old)
        see_through(out, places)
        out = h.without_unused_materials(out)
        j.report(out)
        h.save(out, os.path.join(a.out, 'Models', model + '.4ds'))
        companions(a)


if __name__ == '__main__':
    main()
