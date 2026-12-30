"""Builds the 8.8 cm Flak 36 twice: as the game places it, and as a gun that soldiers can use.

    la_flak88                             the scenery of Brest and Sicily 1, in dark yellow, without a shield, as the stock one: the same frames in the same places
    la_flak88D, la_flak88E, la_flak88W    the gun to fire (item 49) with its shield, in sand, in dark grey and whitewashed; five levels each
    ..._f00_00.5DS                        a shot: the barrel runs back and out, the breech opens and throws the case out, the gunner's eye shakes
    cla_flak88D and so on                 the wrecks
    sla_flak88D.6ds and so on             the shapes that throw the shadow

    blender -b --factory-startup -P tools/build_flak88.py -- --glb DIR --game DIR --out DIR [--size N] [--stage paint,gun] [--coats d,e,w,y] [--maps]

--glb   holds Flak88_0.glb to Flak88_3.glb: levels of detail from tools/flak88_source.py and Sculta
--game  the stock la_flak88.4ds (SabreSquadron.dta) and la_flak.4ds (models.dta), whose dummies and whose sight's material the new gun is made after
--out   gets Models/, Maps/la_flak88n*.bmp, and the painted levels as paint_*.blend, which the stage "gun" reads
--maps  also writes the pictures' normal and specular maps for OpenHD2 (the far levels': the specular map only; the wrecks': none)

The frames of the gun to fire:

    Podstavec               the platform: stands still
    HORT00                  turns
      Lafeta                pedestal's ring, top carriage, spring cylinders, fuze setter, shield
      Prava                 what is about the gunner on the right: dials, sight, handwheels, his seat
      Pas                   the strip of the shield over the opening for the sight
                            Both have an empty first level for an eye nearer than NEAR: the player's own, which tilts with the gun, passes through them
      VERT00                the trunnions
        Kolebka             the cradle with the recuperator and the toothed arc
        BARREL00_00         the gun; below it zaver88, the breech block, and naboj88, the case
        VIEW00              the sight as the player sees it
        cameraFPV           his eye, at the opening in the shield
        Rameno              an arm over the trunnions, which holds camera3RD behind the gun (build_flak38.followed)
      stupacka01 to 03      show nothing: they alone make the box that keeps soldiers out, about shield, breech and gunner (SOLID)

The scenery's collision is in the missions' own files, by these frames' names, and has the stock gun's shape: Podstavec_00, Horizontal_00, Vertical_00, Laufik_00.
The stock gun looks backwards (-z), so ours does there, too, and its side arms are drawn out as far as the stock ones.
"""
import os
import re
import struct
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_flak38 as flak      # noqa: E402
import build_mg34 as b           # noqa: E402
import build_pak40 as pak        # noqa: E402
import build_shadows             # noqa: E402
import flak88_paint as paint     # noqa: E402
import hd2_4ds as h              # noqa: E402
import hd2_5ds as h5             # noqa: E402

pak.AXLE = -0.090                            # the gun turns about the model's origin
GUNS = (('la_flak88D', 'd'), ('la_flak88E', 'e'), ('la_flak88W', 'w'))
SCENERY = 'la_flak88', 'y'
LIMITS = 'itemid49,up85,down3matid12,hs15,vs15'
TRUNNION, BORE = (-0.580, 0, 1.585), 1.540   # source metres
MUZZLE, EYE, MEET = 4.050, (0.545, -0.510, 1.480), 200.0
SEAT, YAW = (-0.430, -0.840, 0.720), -82
WHEELS = {'LWS': ((-0.330, -0.560, 1.000), -113, -28), 'RWS': ((0.100, -0.620, 0.970), -118, -22)}      # middle, where the axis looks, where a hand is on the rim
NEAR = {'Prava': 1.05, 'Pas': 0.55}
RETICLE = 0.250, 0.047                       # ahead of the eye, half its size
BLOCK, CASE = (-0.815, 0, BORE), (-0.460, 0, BORE)
SOLID = (((-.91, 0, .50), (.91, 2.09, 1.00)),          # what soldiers cannot walk through, in metres (left to right, up, ahead): shield,
         ((-.50, 0, -1.00), (.30, 1.70, .50)),         # breech and carriage,
         ((.30, 0, -.85), (1.08, 1.70, -.10)))         # the gunner: outside this box no bullet would find him
ARM, BACK = (0, 1.30, 0), 5.20               # as flak.ARM, flak.BACK
SHOT = 26                                    # frames, 25 a second
RUN = ((0, 0), (1, .50), (2, .82), (3, .88), (4, .84), (6, .66), (8, .43), (10, .21), (12, .05), (13, 0), (SHOT, 0))
KICK = ((0, 0, 0), (1, .75, .10), (2, 1.0, -.06), (3, .5, .05), (4, .0, 0), (5, -.28, 0), (6, -.15, 0), (8, .08, 0), (10, 0, 0), (SHOT, 0, 0))
OPEN = ((0, 0), (10, 0), (12, .24), (22, .24), (24, 0), (SHOT, 0))
THROWN = ((0, 0, 0, 0), (12, 0, 0, 0), (13, .50, 0, 0), (14, 1.05, .03, 3), (15, 1.45, .10, 14), (16, 1.72, .30, 38), (17, 1.92, .60, 70), (18, 2.08, .92, 92),
          (19, 2.20, 1.22, 96), (20, 2.29, 1.17, 91), (SHOT, 2.33, 1.22, 90))                # back, down, turned

flak.paint = paint
flak.SOURCE, flak.TEXTURE = 'Flak88_%d.glb', 'la_flak88n'
flak.WITH = re.compile('$^')
flak.UNSEEN = 'right'
flak.COAT = {'view': 'e', 'shield': 'dew'}
flak.FRAME = {'base': 'Podstavec', 'mount': 'Lafeta', 'shield': 'Lafeta', 'band': 'Pas', 'right': 'Prava', 'cradle': 'Kolebka', 'gun': 'BARREL00_00',
              'block': 'zaver88', 'case': 'naboj88', 'view': 'VIEW00'}
flak.PAGES = {0: (('mount',), ('right',), ('shield', 'band'), ('cradle', 'gun', 'block', 'case'), ('base',), ('view',))}
flak.SMALL = {'view': 512}
ASIDE = {'case': 6.0, 'gun': 9.0, 'block': 12.0}         # metres to the left while they are painted: what moves in a shot must not have the shade of what it leaves
flak.AWAY = dict(flak.AWAY, **{g: (0, y, 0) for g, y in ASIDE.items()})
flak.FAR = {3: 0.42}
flak.SHEET = re.compile('shield|band|wing|lid|rim')
FRAME = flak.FRAME
STILL = np.eye(3)
PIN, EYE_AT, AXIS = pak.to_game(TRUNNION), pak.to_game(EYE), np.array((0.0, 0.740, 0.0))
AHEAD = pak.to_game((TRUNNION[0] + MEET, 0, BORE)) - EYE_AT
LOOK = pak.onto((0, 0, 1), AHEAD / np.linalg.norm(AHEAD))
PLACES = {'Podstavec': np.zeros(3), 'Lafeta': AXIS, 'Prava': AXIS, 'Pas': AXIS, 'Kolebka': PIN, 'BARREL00_00': PIN, 'zaver88': pak.to_game(BLOCK),
          'naboj88': pak.to_game(CASE)}


def groups_of(frame, leave=()):
    return [g for g, f in FRAME.items() if f == frame and g not in leave]


def on_rim(n):
    """Where a hand holds its wheel, from above: the palm toward the wheel's middle, the fingers away from the man."""
    middle, looks, at = WHEELS[n]
    c, s, u, w = *(f(np.radians(looks)) for f in (np.cos, np.sin)), np.sin(np.radians(at)), np.cos(np.radians(at))
    out = np.array((-s * u, c * u, w))
    way = lambda v: np.array((-v[1], v[2], v[0]))                                              # noqa: E731
    fingers, back = way((-c, -s, 0)), way(out)
    x = -fingers if n == 'LWS' else fingers
    return np.array(middle) + .150 * out, np.array((x, back, np.cross(x, back)))


def solid(like, name, parent, lo, hi):
    """A visual that shows nothing, one face without a width from corner to corner. The game keeps soldiers out of one box about all meshes that lack the flag
    VISUAL_NOT_IN_BOX, along the model's axes. About the whole gun it would cover the platform's arms, over which one can step."""
    corners = b''.join(struct.pack('<8f', *(float(v) for v in q), 0, 1, 0, 0, 0) for q in (lo, hi, (lo + hi) / 2))
    return flak.visual(like, name, parent, (0, 0, 0), [{'distance': 0.0, 'unk': 0, 'vertices': corners, 'groups': [{'faces': struct.pack('<3H', 0, 1, 2), 'material': 1}]}])


def reticle(n=256, k=4):
    """A direct-fire telescope's marks: a tall point in the middle, smaller ones beside it for the lead, a scale of drops below. The picture, how solid it is."""
    v = (np.arange(n * k) + .5) / (n * k) * 2 - 1
    x, y = np.meshgrid(v, v)
    line = lambda d, w: d < w                                                                  # noqa: E731
    point = lambda at, tall, w: (abs(abs(x - at) - np.clip(-y, 0, None) * .55) < w) & (y <= 0) & (y > -tall)      # noqa: E731
    on = point(0, .20, .011)
    for at in (.20, .36, .52, .68):
        on |= point(at, .11, .009) | point(-at, .11, .009)
    for i in range(1, 6):
        on |= line(abs(y + .26 + .11 * i), .007) & (abs(x) < (.10 if i % 2 else .16))
    on |= line(abs(x), .006) & (y < -.33) & (y > -.86)
    on = on.reshape(n, k, n, k).mean((1, 3))[..., None]
    return np.broadcast_to(np.array((.010, .010, .011)), (n, n, 3)), np.broadcast_to(np.minimum(1, on * 1.15), (n, n, 3))


def painted(a, n):
    """A painted level, with what stood aside back in its place."""
    level = pak.Level(a, n)
    for g, y in ASIDE.items():
        for _, corners in level.groups.get(g, []):
            corners[..., 1] -= y
    return level


def view_mesh(level, glass, number, material):
    was, flak.RETICLE = flak.RETICLE, RETICLE
    eye, flak.EYE_AT = flak.EYE_AT, EYE_AT
    try:
        return flak.view_mesh(level, glass, number, material)
    finally:
        flak.RETICLE, flak.EYE_AT = was, eye


def named(names, coat):
    return [n.replace('?', coat) for n in names]


def build_gun(a, levels, name, coat):
    stock = h.load(os.path.join(a.game, 'la_flak.4ds'))
    old = {f['name']: f for f in stock['frames']}
    like, glass = old['Cylinder03'], old['zamerovac']
    lines = dict(stock['materials'][glass['lods'][0]['groups'][0]['material'] - 1], diffuse_map='LA_FLAK88R.BMP', alpha_map='LA_FLAK88RO.BMP',
                 ambient=(1.0, 1.0, 1.0, 0.0), diffuse=(1.0, 1.0, 1.0, 0.0), emission=(.55, .55, .55, 0.0))
    names = pak.textures(levels)
    donor = next(q for q in stock['materials'] if q['diffuse_map'] == 'LA_OPAF 20.BMP')
    model = dict(stock, materials=[b.textured(donor, n) for n in named(names, coat)] + [lines])
    number = {n: i + 1 for i, n in enumerate(names)}
    total = [0] * 5

    def lods(frame):
        made = [level.mesh(groups_of(frame), (STILL, PLACES[frame]), d, number) for level, d in zip(levels, pak.DISTANCES)
                if any(g in level.groups for g in groups_of(frame))]
        for i, q in enumerate(made):
            total[i] += len(q['vertices']) // 32
        if len(made) < 5:
            made[-1]['distance'] = pak.DISTANCES[len(made) - 1] ** 2
        return made

    def dummy(frame, was, parent, pos, turn=STILL, **more):
        return dict(old[was], name=frame, parent=parent, pos=tuple(float(v) for v in pos), rot=pak.quat(turn), scale=(1.0, 1.0, 1.0), **more)

    def hidden(frame):
        made = lods(frame)
        return [flak.nothing(made[0], NEAR[frame])] + made

    hanging = lambda p: pak.to_game(p) - PIN                                                   # noqa: E731
    view = view_mesh(levels[0], glass, number, len(names) + 1)
    frames = [flak.visual(like, 'Podstavec', 0, PLACES['Podstavec'], lods('Podstavec')),
              dummy('HORT00', 'HORT00', 0, AXIS),
              flak.visual(like, 'Lafeta', 2, (0, 0, 0), lods('Lafeta')),
              flak.visual(like, 'Prava', 2, (0, 0, 0), hidden('Prava')),
              flak.visual(like, 'Pas', 2, (0, 0, 0), hidden('Pas')),
              dummy('VERT00', 'VERT00', 2, PIN - AXIS),
              flak.visual(like, 'Kolebka', 6, (0, 0, 0), lods('Kolebka')),
              flak.visual(old['BARREL00_00'], 'BARREL00_00', 6, (0, 0, 0), lods('BARREL00_00'), LIMITS),
              flak.visual(like, 'zaver88', 8, PLACES['zaver88'] - PIN, lods('zaver88')),
              flak.visual(like, 'naboj88', 8, PLACES['naboj88'] - PIN, lods('naboj88')),
              dummy('SHDUM00', 'SHDUM00', 8, hanging((MUZZLE, 0, BORE))),
              flak.visual(like, 'VIEW00', 6, EYE_AT - PIN, [view], '', LOOK),
              dummy('cameraFPV', 'cameraFPV', 6, EYE_AT - PIN, LOOK),
              dict(dummy('SEAT00', 'SEAT00', 2, pak.to_game(SEAT) - AXIS, pak.yaw(YAW)), params='SEAT18,name7102')]
    frames += flak.followed(dummy, 6, len(frames) + 1, ARM, BACK)
    for n in WHEELS:
        p, turn = on_rim(n)
        frames.append(dummy(n, n, 2, pak.to_game(p) - AXIS, turn))
    for f in frames:
        if f.get('lods'):
            f['rflags'] |= h.VISUAL_NOT_IN_BOX
    frames += [solid(like, 'stupacka%02d' % (i + 1), 2, np.array(lo) - AXIS, np.array(hi) - AXIS) for i, (lo, hi) in enumerate(SOLID)]
    model['frames'] = frames
    h.save(model, os.path.join(a.out, 'Models', name + '.4ds'))
    print('%s: %s vertices, the sight %d' % (name, total, len(view['vertices']) // 32), flush=True)
    build_shot(a, name, frames)
    one = {n: 1 for n in names}
    parts = [(f, levels[-1].mesh(groups_of(f), (STILL, place), 0.0, one)) for f, place in PLACES.items() if any(g in levels[-1].groups for g in groups_of(f))]
    with open(os.path.join(a.out, 'Models', 's%s.6ds' % name), 'wb') as f:
        f.write(build_shadows.convert({'stamp': bytes(8), 'frames': []}, parts))
    return model


def build_shot(a, name, frames):
    by = {f['name']: f for f in frames}
    still = pak.quat(STILL)
    run = lambda n: np.array(by[n]['pos'])                                                     # noqa: E731
    steps = range(SHOT + 1)
    flight = []
    for t in steps:
        back, down, degrees = pak.between(THROWN, t)
        flight.append((t, pak.pitch(degrees) @ pak.yaw(0 if t < 17 else 22 * (t - 16) / 10), run('naboj88') - (0, down, back)))
    flight[-1] = (SHOT, STILL, run('naboj88'))
    objects = [('BARREL00_00', {'rot': [(0, still), (SHOT, still)], 'pos': [(t, tuple(run('BARREL00_00') - (0, 0, d))) for t, d in RUN]}),
               ('zaver88', {'rot': [(0, still), (SHOT, still)], 'pos': [(t, tuple(run('zaver88') - (d, 0, 0))) for t, d in OPEN]}),
               ('naboj88', {'rot': [(t, tuple(pak.quat(q))) for t, q, _ in flight], 'pos': [(t, tuple(p)) for t, _, p in flight],
                            'scale': [(t, (v, v, v)) for t, v in ((0, 1), (SHOT - 3, 1), (SHOT - 2, .01), (SHOT - 1, .01), (SHOT, 1))]}),
               ('cameraFPV', {'rot': [(t, tuple(pak.quat(pak.pitch(u) @ pak.yaw(s) @ LOOK))) for t, u, s in KICK], 'pos': [(0, run('cameraFPV')), (SHOT, run('cameraFPV'))]})]
    with open(os.path.join(a.out, 'Models', name + '_f00_00.5DS'), 'wb') as f:
        f.write(h5.build(SHOT, objects))


# ---- the wrecks --------------------------------------------------------------------------------------------

def build_wreck(a, levels, name, intact):
    """The left outrigger's end is torn from its jack and the gun has sunk to that side, run back, its barrel down.

    As flak.build_wreck: the frames stand where the gun has them, what has moved is in the mesh."""
    names = pak.textures(levels)
    donor = intact['materials'][0]
    number = {n: i + 1 for i, n in enumerate(names)}
    sunk = pak.about((1.2, 0.0, 0.0), pak.roll(3.2) @ pak.pitch(-1.6), (0, -.035, 0))
    turned = pak.then(pak.about((0, 0.74, 0), pak.roll(4.5) @ pak.pitch(-2.0), (0, -.02, 0)), sunk)
    drop = pak.about(PIN, pak.pitch(-3.0))
    run = STILL, np.array((0, 0, -.55))
    tilted = pak.then(drop, turned)
    parts = {'Podstavec': sunk, 'Lafeta': turned, 'Prava': turned, 'Pas': turned, 'Kolebka': tilted, 'BARREL00_00': pak.then(run, tilted), 'zaver88': pak.then(run, tilted)}
    model = dict(intact, materials=[b.textured(donor, 'c' + n.replace('?', '')) for n in names], frames=[])
    total = [0] * 3
    for f in intact['frames']:
        if f['name'] not in parts:
            continue
        place = pak.place_of(intact['frames'], f)
        made = [l.mesh(groups_of(f['name']), place, d, number, parts[f['name']]) for l, d in zip(levels, (14.0, 40.0, 0.0))]
        total = [t + len(q['vertices']) // 32 for t, q in zip(total, made)]
        model['frames'].append(dict(f, parent=0, pos=tuple(float(v) for v in place[1]), rot=pak.quat(place[0]), params='matid12', lods=made))
    h.save(model, os.path.join(a.out, 'Models', 'c%s.4ds' % name))
    print('c%s: %s vertices' % (name, total), flush=True)


# ---- the scenery -------------------------------------------------------------------------------------------
OLD = {'Podstavec_00': ('base',), 'Horizontal_00': ('mount', 'right'), 'Vertical_00': ('cradle',), 'Laufik_00': ('gun', 'block')}
ARMS = 1.30, 2.573, 3.030                    # the side arms from here on, their ends, and where the stock gun's end


def drawn_out(level):
    """The platform's side arms as long as the stock gun's."""
    start, end, wanted = ARMS
    made = pak.Level.__new__(pak.Level)
    made.groups = dict(level.groups)
    made.groups['base'] = []
    for texture, corners in level.groups['base']:
        c = corners.copy()
        out = np.abs(c[..., 1])
        jack = np.where(out > 1.97, wanted - end, np.clip(out - start, 0, None) * (wanted - end) / (1.97 - start))      # the beam is stretched, the jack only moved
        c[..., 1] += np.sign(c[..., 1]) * jack
        made.groups['base'].append((texture, c))
    return made


def build_scenery(a, levels):
    name, coat = SCENERY
    model = h.load(os.path.join(a.game, 'la_flak88.4ds'))
    frames = model['frames']
    levels = [drawn_out(q) for q in levels]
    names = sorted({t for l in levels for q in OLD.values() for g in q for t, _ in l.groups.get(g, [])})
    donor = model['materials'][0]
    model['materials'] = [b.textured(donor, n) for n in named(names, coat)]
    number = {n: i + 1 for i, n in enumerate(names)}
    about = np.diag((-1.0, 1.0, -1.0)), np.zeros(3)
    total = [0] * 5
    for f in frames:
        if f['name'] in OLD:
            place = pak.place_of(frames, f)
            f['lods'] = [l.mesh(OLD[f['name']], place, d, number, about) for l, d in zip(levels, pak.DISTANCES)]
            total = [t + len(q['vertices']) // 32 for t, q in zip(total, f['lods'])]
    h.save(model, os.path.join(a.out, 'Models', name + '.4ds'))
    print('%s: %s vertices' % (name, total), flush=True)


def main():
    coats = 'd,e,w,y'
    if '--coats' in sys.argv:
        i = sys.argv.index('--coats')
        coats = sys.argv[i + 1]
        del sys.argv[i:i + 2]
    sys.argv += [] if '--pages' in sys.argv else ['--pages', '0,1,2,3,4,5']
    a = pak.options()
    a.coats = coats.split(',')
    flak.COAT = {k: [c for c in v if c in a.coats or k == 'view'] for k, v in flak.COAT.items()}
    if 'paint' in a.stage:
        for n in a.levels:
            flak.paint_level(a, n)
    if 'gun' in a.stage:
        colour, solid = reticle()
        b.save_bmp(colour, os.path.join(a.out, 'Maps', 'la_flak88r.bmp'))
        b.save_bmp(solid, os.path.join(a.out, 'Maps', 'la_flak88ro.bmp'))
        levels = [painted(a, n) for n in range(5)]
        assert all({'base', 'mount', 'shield', 'band', 'right', 'cradle', 'gun', 'block'} <= set(q.groups) for q in levels), 'a level is not painted'
        ruined = [levels[n] for n in (1, 2, 4)]
        flak.burn(a, pak.textures(ruined))
        for name, coat in GUNS:
            build_wreck(a, ruined, name, build_gun(a, levels, name, coat))
        build_scenery(a, levels)


if __name__ == '__main__':
    main()
