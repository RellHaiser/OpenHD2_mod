"""Builds the Panzerkampfwagen III Ausf. E: new meshes and textures on the frames of the game's Panzer III, in grey, for the desert and under whitewash, and their wrecks.

    SCULTA_EXE=.../sculta blender -b --factory-startup -P tools/build_panzer3.py -- --game MODELS --out DIR [--tank europe] [--stage body,turret,mech,far,wreck,model]
                                                                                    [--draft] [--shape] [--repaint]

--game    the unpacked game's models: la_Panzer III, la_Panzer IIIAf and what belongs to them. Names, seats and driving stay the game's
--tank    europe (la_Panzer III), desert (la_Panzer IIIAf) or winter (la_Panzer IIIW: the game has none, so that one is a new vehicle for new missions)
--out     gets Models/<model>.4ds, c<model>.4ds (wreck), s<model>.6ds (shadow), for the winter tank also its hit zones (DM) and shots (.5DS), and Maps/<name>.bmp (hull), ..t.bmp (turret),
          ..m.bmp (wheels, small things), ..l.bmp (levels 1 to 3), ..k.bmp and ..h.bmp (the tracks: solid, with holes), c<name>.bmp and cla_pz3ek/h.bmp
--shape   no textures, to look at the shape

The six road wheels move to the places they have on the real tank, and the machine gun beside the driver to its place in the plate, with its cameras.
The shape is in panzer3_source.py, panzer3_parts.py and panzer3_tracks.py, the paint in panzer3_paint.py; the steps are those of build_tiger.py. docs/Vehicle_Pipeline.md explains them.
"""
import argparse
import math
import os
import re

import sys

import bpy
import numpy as np
from mathutils import Matrix

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_tiger as t             # noqa: E402  (first: it sets up the same tables of build_jeep)
import build_jeep as j              # noqa: E402
import build_mg34 as b              # noqa: E402
import build_shadows                # noqa: E402
import hd2_4ds as h                 # noqa: E402
import hd2_5ds as h5                # noqa: E402
import paint                        # noqa: E402
import panzer3_paint as colours     # noqa: E402
import panzer3_parts as plan        # noqa: E402
import panzer3_source as shape      # noqa: E402
import panzer3_tracks as tracks     # noqa: E402
import vehicle_check                # noqa: E402

# model, the game's one it is made from, textures, paint, kind
TANKS = {'europe': ('la_Panzer III', 'la_Panzer III', 'pz3e', colours.EUROPE, ''),
         'desert': ('la_Panzer IIIAf', 'la_Panzer IIIAf', 'pz3eaf', colours.DESERT, 'desert'),
         'winter': ('la_Panzer IIIW', 'la_Panzer III', 'pz3ew', colours.WINTER, 'winter')}
t.shape, t.tracks = shape, tracks
t.KEPT = ('VIEW00', 'VIEW01', 'Zamerovac01', 'VIEW02', 'Zamerovac010', 'Zamerovac02', 'VIEW03', 'ChamferBox03')
t.FLAT = ('upper', 'tub', 'overhang', 'walls', 'door', 'airboxes', 'fender', 'deckhatches', 'escape', 'visor', 'plate', 'box', 'lid', 'case')
KEPT, STRIPS, TURRET = t.KEPT, t.STRIPS, t.TURRET
j.MOVING = ('ROA', 'SPR', 'IDL')
j.TEXELS = {'telo__tub': 0.62, 'telo__drives': 0.7, 'telo__bumps': 0.5, 'telo__dampers': 0.5, 'telo__cable': 0.5, 'ROA__inner': 0.4, 'ROA__drum': 0.45, 'ROA__tyres': 0.7, 'ROA__dish': 1.3,
            'SPR__drum': 0.45, 'SPR__ring': 0.6, 'SPR__hub': 1.2, 'SPR__disc': 1.0, 'IDL__spokes': 1.1, 'telo__intakes': 1.2, 'vez__walls': 1.1, 'vez__ring': 0.4, 'BARREL02_00__tube': 0.9,
            'Mesh03__muffler': 0.8, 'telo__noselinks': 0.8, **{'Cylinder%s__%s' % (n, p): 0.45 for n in ('46', '47', '48', '21', '22', '04') for p in ('tyres', 'drum', 'arm')}}
j.PACK = 'CONVEX'
TURNING = ('vez', 'Mesh01', 'Mesh04', 'Box04', 'Box19', 'poklop', 'Celo_veze01', 'BARREL02_00')
M = 1e-3
SURFACE = False                                          # normal and specular maps: a tank whose `painted` and `textures` take `keep` says True
WRECK = 'cla_pz3e'                                        # the burnt tracks' textures
SMALL = ('pins', 'rearpins', 'brackets', 'rearhooks', 'clamps', 'jackfeet', 'arms', 'bumps', 'dampers', 'candles')      # painted pieces that go to the texture of the small things
LOST = ('lampglass', 'glass', 'spadehandle', 'axehandle', 'aerial', 'trough', 'troughfar', 'log', 'straps', 'bottle', 'crowbar', 'cancaps')      # what the fire takes
ZONES = (0.0, 0.015, -0.020)                             # how far the winter tank's hit zones stand from the game's: its hull is a little higher and shorter in front


def idler():
    """The last axle's number: the Panzer III's is 7, a tank with more wheels says so in its shape (LAST)."""
    return getattr(shape, 'LAST', 7)


def frames_of(world):
    """j.source_of for this tank: X of a wheel is from the tank's middle, height and place along come from its frame."""
    def source_of(frame):
        m = re.match(r'WH([LR])(\d\d)$', frame)
        if not m:
            return frame, np.eye(3), 'vehicle'
        _, y, z = world[frame][1]
        return {0: 'SPR', idler(): 'IDL'}.get(int(m.group(2)), 'ROA'), j.half_turn(180 if m.group(1) == 'L' else 0), (0.0, y, z)
    return source_of


def rebuilt(model):
    """The road wheels' places, the bow machine gun's and the exhausts'."""
    for f in model['frames']:
        x, y, z = f['pos']
        m = re.match(r'DWH([LR])0([1-6])$', f['name'])
        if re.match(r'DWH[LR]00$', f['name']):
            f['pos'] = (x, 0.696, z)                         # (the desert tank's were 34 mm lower)
        if m:
            assert not f['parent'], f['name']
            f['pos'] = (math.copysign(1.220, x), shape.AXLE * M, (shape.FIRST + (shape.SHIFT if m.group(1) == 'R' else 0) - (int(m.group(2)) - 1) * shape.STEP) * M)
        if f['name'] in ('EXHAUST00', 'EXHAUST01'):          # (seen from BODY, which stands at 0, 0.573, 0.358)
            f['pos'] = (plan.PIPE[0] * M * (1 if f['name'] == 'EXHAUST00' else -1), plan.PIPE[1] * M - 0.573, plan.PIPE[2] * M - 0.358)
        if f['name'] == 'HORT01':
            f['pos'] = (x + shape.GUNNER * M - 0.446, y, z)


def beaten(o):
    """What the fire leaves: thin sheet that has warped, and the gun hanging down. Armour stays as it was."""
    frame, piece = o['part'].split('__')
    side = j.AWAY * o['level']
    if frame.startswith(('Loft', 'Krabice', 'Mesh03', 'Line04')) and piece not in ('spare', 'sparedisc', 'sparefar') or piece in ('airboxes', 'gridframes', 'intakes'):
        P = np.array([v.co for v in o.data.vertices])
        P[:, 1] -= side
        P += np.stack([paint.noise(P, 2.6, 30 + i) - 0.5 for i in range(3)], 1) * 0.09 + np.stack([paint.noise(P, 8, 40 + i) - 0.5 for i in range(3)], 1) * 0.03
        P[:, 1] += side
        o.data.vertices.foreach_set('co', P.ravel())
    if frame == 'BARREL02_00':
        _, y, z = (v * M for v in shape.GUN)
        o.data.transform(Matrix.Translation((z, side, y)) @ Matrix.Rotation(math.radians(6), 4, 'Y') @ Matrix.Translation((-z, -side, -y)))


def wreck(a, donor, world, wheels, old, numbers, work):
    def parts():
        left = []
        for o in [o for lv in (1, 2, 3) for o in t.parts_of(a, lv, work, 'w')]:
            if o['part'].split('__')[1] in LOST:
                bpy.data.objects.remove(o)
            else:
                left.append(o)
                beaten(o)
        return left
    arr = t.laid_out(a, work, j.BURNT, parts, 0.0022, colours.burnt)
    if not a.shape:
        t.track_maps(a, WRECK, None, 0.3, True)
    material, solid, keyed = numbers
    out = j.assembled(donor, [(arr, material)], [world[f['name']] for f in donor['frames']], (0, 20.0, 45.0, 0.0), KEPT + tuple(STRIPS), 1.0)
    t.put_tracks(out, world, wheels, solid, keyed)
    t.specks(out, world, old)
    out = j.meshes_only(h.without_unused_materials(out), KEPT)
    j.report(out)
    h.save(out, os.path.join(a.out, 'Models', 'c%s.4ds' % a.model))


def zones(a):
    """The winter tank's hit zones: the game's, moved a little to this tank's walls. It takes as many hits as the other two, which keep the game's file."""
    m = h.load(os.path.join(a.game, 'DM%s.4ds' % a.like))
    for f in m['frames']:
        if f['name'].startswith(('D_ZONE', 'EXPL')):
            f['pos'] = tuple(p + d for p, d in zip(f['pos'], ZONES))
    h.save(m, os.path.join(a.out, 'Models', 'DM%s.4ds' % a.model))


def shadow(a, model, world, wheels):
    """What casts the shadow: the far level's meshes, each under the name of the frame it follows, and a belt round the wheels."""
    parts = []
    for f in model['frames']:
        if f['name'] in STRIPS:
            side = STRIPS[f['name']]
            P, _ = tracks.path(wheels[side], side)
            V, F = tracks.t.ribbon(P, *tracks.t.rows(P), tracks.X0, tracks.OUT, tracks.X1, tracks.OUT, 0, 1, (0, 1))
            if side < 0:
                V, F = V * (-1, 1, 1, -1, 1, 1, 1, 1), F[:, ::-1]
            v, q = j.packed(V, F, place=world[f['name']])
            parts.append(dict(f, lods=[{'vertices': v, 'groups': [{'faces': q}]}]))
        elif f.get('lods') and f['name'] not in KEPT and not f['name'].startswith('BILLBOARD') and f['name'] != 'BARREL01_00':
            full = [l for l in f['lods'] if len(l['vertices']) > 32 * 4]
            parts.append(dict(f, lods=[full[-1]]))
    data = build_shadows.convert(dict(model, frames=parts))
    with open(os.path.join(a.out, 'Models', 's%s.6ds' % a.model), 'wb') as f:
        f.write(data)
    print('  shadow: %d parts, %d bytes' % (len(parts), len(data)))


def shots(a, model):
    """The guns jump back, as the game's do."""
    at = {f['name']: (f['pos'], tuple(f['rot'])) for f in model['frames']}
    stamp = h5.load(os.path.join(a.game, a.like + '_f02_00.5DS'))['raw'][6:14]
    for file, name, last, steps in (('_f02_00', 'BARREL02_00', 20, ((0, 0.0), (1, 0.16), (3, 0.13), (12, 0.02), (20, 0.0))), ('_f01_00', 'BARREL01_00', 5, ((0, 0.0), (1, 0.012), (3, 0.0), (5, 0.0)))):
        (x, y, z), still = at[name]                       # (the Panther's barrel is a frame that is itself turned: the shot must keep that)
        keys = {'rot': [(0, still), (last, still)], 'pos': [(k, (x, y, z - d)) for k, d in steps]}
        with open(os.path.join(a.out, 'Models', a.model + file + '.5DS'), 'wb') as f:
            f.write(h5.build(last, [(name, keys)], stamp))


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--game', required=True)
    p.add_argument('--out', required=True)
    p.add_argument('--tank', default='europe', choices=sorted(TANKS))
    p.add_argument('--stage', default='body,turret,mech,far,wreck,model', help="all but the last can run at the same time; mech makes the tracks' textures too, and tracks only these")
    p.add_argument('--draft', action='store_true', help='textures of half the size')
    p.add_argument('--shape', action='store_true', help='no textures')
    p.add_argument('--repaint', action='store_true', help='only the textures again, on the last layout')
    a = p.parse_args(sys.argv[sys.argv.index('--') + 1:])
    a.stage = a.stage.split(',')
    if a.shape:
        j.layout = lambda o, margin: None
    a.model, a.like, maps, look, a.early = TANKS[a.tank]     # (parts_of hands a.early on to shape.text)
    a.jeep = j.Jeep(a.model, maps, None, (), (), (), look, (None,) * 4, surface=SURFACE)
    a.jeep.maps[TURRET], a.jeep.bright[TURRET] = 'la_%st.bmp' % maps, None
    if a.draft:
        j.SIZES.update({k: v // 2 for k, v in j.SIZES.items()})
    work = os.path.join(a.out, 'work_' + a.tank)
    for d in (work, os.path.join(a.out, 'Models'), os.path.join(a.out, 'Maps')):
        os.makedirs(d, exist_ok=True)
    donor = h.load(os.path.join(a.game, a.like + '.4ds'))
    rebuilt(donor)
    check = vehicle_check.VehicleChecker
    places = check.matrices(donor['frames'])
    world = {f['name']: q for f, q in zip(donor['frames'], places)}
    old, wheels = {}, {1: {}, -1: {}}
    for f in donor['frames']:
        m = re.match(r'WH([LR])(\d\d)$', f['name'])
        if m:
            y = [q[1] for q in check.points(f, world[f['name']])]
            old[f['name']] = min(y), max(y)
            axle, at = int(m.group(2)), world[f['name']][1]
            r = {0: shape.SPROCKET * M, idler(): max(shape.IDLER * M, (max(y) - min(y)) / 2)}.get(axle, shape.WHEEL * M)
            wheels[1 if m.group(1) == 'R' else -1][axle] = (at[2], at[1], r)
    j.source_of = frames_of(world)
    plain = next(m for m in donor['materials'] if m['flags'] == 0x840001)
    holes = next(m for m in donor['materials'] if m['flags'] == 0x20048001)
    n = len(donor['materials'])
    names = [a.jeep.maps[k] for k in (j.BODY, TURRET, j.MECH, j.FAR, j.BURNT)] + ['la_%sk.bmp' % maps, WRECK + 'k.bmp']
    donor['materials'] += [b.textured(plain, x) for x in names] + [dict(b.textured(holes, x), flags=holes['flags'] | 0x10000000) for x in ('la_%sh.bmp' % maps, WRECK + 'h.bmp')]
    body, turret, mech, far_, burnt, solid, burnt_solid, keyed, burnt_keyed = range(n + 1, n + 10)

    def which(o):
        frame, piece = o['part'].split('__')
        if frame in TURNING:
            return TURRET
        return j.BODY if o['paint'] == 'Paint' and not frame.startswith('Cylinder') and piece not in SMALL else j.MECH
    for tex in (j.BODY, TURRET, j.MECH):
        if tex in a.stage:
            t.laid_out(a, work, tex, lambda: [o for o in t.parts_of(a, 0, work, tex) if which(o) == tex], 0.0014, colours.painted)      # noqa: B023
    if 'far' in a.stage:
        t.laid_out(a, work, j.FAR, lambda: [o for lv in (1, 2, 3) for o in t.parts_of(a, lv, work, 'f')], 0.0022, colours.painted)
    if (j.MECH in a.stage or 'tracks' in a.stage) and not a.shape:
        t.track_maps(a, 'la_' + maps, look.dust, look.dusty)
    if 'wreck' in a.stage:
        wreck(a, donor, world, wheels, old, (burnt, burnt_solid, burnt_keyed), work)
    if 'model' in a.stage:
        sets = [(np.load(os.path.join(work, x + '.npy'), allow_pickle=True)[0], m) for x, m in ((j.BODY, body), (TURRET, turret), (j.MECH, mech), (j.FAR, far_))]
        out = j.assembled(donor, sets, places, t.METRES, KEPT + tuple(STRIPS), 1.0)
        t.put_tracks(out, world, wheels, solid, keyed)
        t.specks(out, world, old)
        t.see_through(out, places, high=14, reach=0.55, lean=0.35)           # (the plate and its visor, not the lamps)
        out = h.without_unused_materials(out)
        j.report(out)
        h.save(out, os.path.join(a.out, 'Models', a.model + '.4ds'))
        shadow(a, out, world, wheels)
        if a.model != a.like:
            zones(a)
            shots(a, out)


if __name__ == '__main__':
    main()
