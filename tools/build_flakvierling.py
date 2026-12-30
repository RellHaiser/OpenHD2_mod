"""Builds the game's 2 cm Flakvierling 38 (item 47) anew, with its shields, under the name of the stock file, and three more on their triangular carriage:

    la_flak4x38                  dark grey, on the round socket of a ship's deck: the game has its only one on the tower of the submarine in Arctic 4
    la_flak4x38E, D, W           dark grey for Europe, sand for the desert, whitewashed for the winter, on three feet
    ..._f00_00.5DS to _f00_03    a shot of each gun, which fire in turn: it jumps back in its sleigh, the gunner's eye shakes a little
    cla_flak4x38 and so on       the wrecks (the game has none)
    sla_flak4x38.6ds and so on   the shapes that throw the shadow

    blender -b --factory-startup -P tools/build_flakvierling.py -- --glb DIR --game DIR --out DIR [--size N] [--stage paint,gun] [--coats d,e,w] [--maps]

--glb   holds Flakvierling_0.glb to _3.glb: levels of detail from tools/flakvierling_source.py and Sculta
--game  the stock la_flak4x38.4ds (models.dta)
--out   gets Models/, Maps/la_flak4x38*.bmp, and the painted levels as paint_*.blend, which the stage "gun" reads
--maps  also writes the pictures' normal and specular maps for OpenHD2 (the far levels': the specular map only; the wreck's: none)

It is build_flak38.py's way, with its paint. The frames:

    Podstavec               the triangle on its three feet, or the socket: stands still
    HORT00                  turns
      Lafeta                housing, spring drum, box for the cases, platforms, seats, shields; below HORT00 also LWS and RWS, the handles of the two wheels
      Prava                 what is about the gunner's head: gears and wheels, battery, sight, his own plates. Its first level, for an eye nearer than NEAR,
                            is empty: the player's own eye, which tilts with the guns, passes through these places
      VERT00                the trunnions
        Kolebka             the cradle with its four sleighs
        VIEW00              the sight as the player sees it; the game shows it to nobody else
        BARREL00_00 to 03   the guns: upper left, lower right, upper right, lower left. One mesh and its mirror images; the magazines never lie on their backs
        cameraFPV           his eye, over the middle of the housing: so near the trunnions that it stays clear of the housing up to UP degrees
        Rameno              an arm over the trunnions, which holds camera3RD behind the gun (build_flak38.followed)
"""
import math
import os
import re
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_flak38 as flak      # noqa: E402
import build_mg34 as b           # noqa: E402
import build_pak40 as pak        # noqa: E402
import build_shadows             # noqa: E402
import flak38_paint as paint     # noqa: E402
import hd2_4ds as h              # noqa: E402
import hd2_5ds as h5             # noqa: E402

pak.AXLE = -0.627                            # where the stock gun turns, from the model's origin
GUNS = (('la_flak4x38', 'e', 'socket'), ('la_flak4x38E', 'e', 'base'), ('la_flak4x38D', 'd', 'base'), ('la_flak4x38W', 'w', 'base'))
LIMITS = 'itemid47,matid13,up75,down10,hs150,vs150'      # the stock gun's, which went up to 30 degrees only; the real one to 100
STOCK = 1.072                                # the stock gun's trunnions over the deck
TRUNNION = (0, 0, 0.996)                     # source metres
ACROSS, OVER = 0.337, 0.140                  # the bores, from the trunnions' middle
ORDER = ((1, 1), (-1, -1), (-1, 1), (1, -1))             # left or right, upper or lower: two opposite guns after each other
MUZZLE, EYE, MEET = 1.722, (-0.500, 0, 1.600), 100.0     # the shots meet the middle of the sight this far ahead
SEAT = (-1.230, -0.030, 0.770)
GRIPS = {'LWS': ((-0.961, 0.152, 1.086), (.5, -.5, -.5, .5)), 'RWS': ((-0.915, -0.250, 1.124), (0, math.sqrt(.5), 0, math.sqrt(.5)))}
CASES, FLY = (-0.170, 0.300, 0.058), (0.50, 0.80, -0.20)  # where they leave a gun (from its bore's height); outwards, up, ahead
ARM, BACK = (0.50, 1.25, 0), 3.50             # the view from behind passes the gunner's head on the right (build_flak38.followed)
NEAR = 0.80
FRAMES = 5                                   # the game fires every 200 ms
RUN = ((0, 0), (1, .045), (2, .030), (3, .012), (4, 0), (FRAMES, 0))
SHAKE = ((0, 0.0, 0.0), (1, 0.34, 0.12), (2, -0.20, -0.12), (3, 0.08, 0.05), (FRAMES, 0.0, 0.0))

flak.SOURCE, flak.TEXTURE = 'Flakvierling_%d.glb', 'la_flak4x38'
flak.WITH = re.compile('shield_|deck_|rack_|stored_|loader_|footrest_')
flak.UNSEEN = 'near'
flak.BOLTS = 180                             # there are so many of them, and round ones need less than half the corners
flak.COAT = {'view': 'e', 'socket': 'e'}
flak.AWAY = dict(flak.AWAY, socket=(0, 6.0, 0))        # a level has both bases in one place: each would be painted in the other's shade
flak.FRAME = {'base': 'Podstavec', 'socket': 'Podstavec', 'mount': 'Lafeta', 'shield': 'Lafeta', 'near': 'Prava', 'cradle': 'Kolebka', 'gun': 'BARREL00_00',
              'view': 'VIEW00'}
flak.PAGES = {0: (('mount',), ('shield',), ('near', 'cradle'), ('base',), ('socket',), ('gun',), ('view',))}
flak.SMALL = {'base': 1024, 'socket': 1024, 'gun': 1024, 'view': 512}
flak.FAR = {}                                # too many thin parts to be thinned out for the fourth level: barrels, magazines and handles come out torn
paint.COATS = paint.coats((1438, 1558))

PIN = pak.to_game(TRUNNION)
AXIS = np.array((0, 0.168, pak.AXLE))        # HORT00, as high as the stock one
EYE_AT = pak.to_game(EYE)
AIM = pak.to_game((MEET, 0, TRUNNION[2]))    # there the shots meet
LOOK = pak.onto((0, 0, 1), (AIM - EYE_AT) / np.linalg.norm(AIM - EYE_AT))
STILL = np.eye(3)
PLACES = {'Podstavec': np.zeros(3), 'Lafeta': AXIS, 'Prava': AXIS, 'Kolebka': PIN, **{'BARREL00_%02d' % k: PIN for k in range(4)}}
flak.EYE_AT = EYE_AT


class Level(pak.Level):
    """With the socket back in its place, the magazine by itself, and four guns made of the one."""

    def __init__(self, a, number):
        super().__init__(a, number)
        for _, faces in self.groups['socket']:
            faces[..., :3] -= flak.AWAY['socket']
        (texture, gun), = self.groups.pop('gun')
        middle = gun[..., :3].mean(1)
        held = self.magazine(gun, middle)
        for k, (side, up) in enumerate(ORDER):
            made = []
            for some, over in ((gun[~held], up), (gun[held], 1)):
                c = some.copy()
                c[..., (1, 4)] *= side
                c[..., 5] *= over
                c[..., 2] = c[..., 2] - (0 if up > 0 else 2 * OVER) if over > 0 else 2 * TRUNNION[2] - c[..., 2]
                made.append(c if side * over > 0 else c[:, ::-1])
            self.groups['gun%d' % k] = [(texture, np.concatenate(made))]

    @staticmethod
    def magazine(gun, middle):
        """Which triangles are its: those of all pieces that reach out farther than anything else of the gun."""
        keys = [tuple(q) for q in np.round(gun[..., :3].reshape(-1, 3), 4)]
        root = {}

        def find(q):
            while root.setdefault(q, q) != q:
                root[q] = root[root[q]]
                q = root[q]
            return q
        for i in range(0, len(keys), 3):
            for j in (1, 2):
                root[find(keys[i])] = find(keys[i + j])
        far = {find(q) for q in keys if q[1] > ACROSS + .20}
        return np.array([find(keys[3 * i]) in far for i in range(len(gun))])


def groups_of(frame, stand):
    if frame.startswith('BARREL'):
        return ['gun%d' % int(frame[-2:])]
    return [g for g, f in flak.FRAME.items() if f == frame and g != {'base': 'socket', 'socket': 'base'}[stand]]


def bore(k):
    side, up = ORDER[k]
    return np.array((0, side * ACROSS, TRUNNION[2] + up * OVER))


def lift(stand):
    return np.array((0, STOCK - TRUNNION[2] if stand == 'socket' else 0, 0))


def build_gun(a, levels, name, coat, stand):
    model = h.load(os.path.join(a.game, 'la_flak4x38.4ds'))
    old = {f['name']: f for f in model['frames']}
    like, glass = old['exterier_64'], old['zamerovac']
    lines = dict(model['materials'][glass['lods'][0]['groups'][0]['material'] - 1], diffuse_map='LA_FLAK38R.BMP', alpha_map='LA_FLAK38RO.BMP',
                 ambient=(1.0, 1.0, 1.0, 0.0), diffuse=(1.0, 1.0, 1.0, 0.0), emission=(.55, .55, .55, 0.0))
    kept = [g for f in ('VIEW00', *PLACES) for g in groups_of(f, stand)]
    names = sorted({t for level in levels for g in kept for t, _ in level.groups.get(g, [])})
    donor = next(q for q in model['materials'] if q['diffuse_map'] == 'LA_OPAF 20.BMP')
    model['materials'] = [b.textured(donor, n.replace('?', flak.COAT['socket'] if n == socket_page(levels) else coat)) for n in names] + [lines]
    number = {n: i + 1 for i, n in enumerate(names)}
    total = [0] * 5

    def lods(frame):
        made = [level.mesh(groups_of(frame, stand), (STILL, PLACES[frame]), d, number) for level, d in zip(levels, pak.DISTANCES)]
        for i, q in enumerate(made):
            total[i] += len(q['vertices']) // 32
        return made

    near = lods('Prava')
    view = flak.view_mesh(levels[0], glass, number, len(names) + 1)
    dummy = lambda name, was, parent, pos, turn=STILL, **more: dict(old[was], name=name, parent=parent, pos=tuple(float(v) for v in pos),      # noqa: E731
                                                                    rot=pak.quat(turn), scale=(1.0, 1.0, 1.0), **more)
    hanging = lambda p: pak.to_game(p) - PIN                                                   # noqa: E731
    up = lift(stand)
    frames = [flak.visual(like, 'Podstavec', 0, up, lods('Podstavec')),
              dummy('HORT00', 'HORT00', 0, AXIS + up),
              flak.visual(like, 'Lafeta', 2, (0, 0, 0), lods('Lafeta')),
              flak.visual(like, 'Prava', 2, (0, 0, 0), [flak.nothing(near[0], NEAR)] + near),
              dummy('VERT00', 'VERT00', 2, PIN - AXIS),
              flak.visual(like, 'Kolebka', 5, (0, 0, 0), lods('Kolebka')),
              flak.visual(like, 'VIEW00', 5, EYE_AT - PIN, [view], '', LOOK),
              dummy('cameraFPV', 'cameraFPV', 5, EYE_AT - PIN, LOOK),
              dummy('SEAT00', 'SEAT00', 2, pak.to_game(SEAT) - AXIS)]
    frames += flak.followed(dummy, 5, len(frames) + 1, ARM, BACK)
    for n, (p, q) in GRIPS.items():
        frames.append(dummy(n, n, 2, pak.to_game(p) - AXIS, pak.turning(q)))
    for k, (side, _) in enumerate(ORDER):
        muzzle = bore(k) + (MUZZLE, 0, 0)
        ahead = AIM - pak.to_game(muzzle)
        fly = np.array((-side * FLY[0], *FLY[1:])) / np.linalg.norm(FLY)
        lie = np.array((0, 0, 1)) - fly * fly[2]
        lie /= np.linalg.norm(lie)
        case = np.array((CASES[0], side * CASES[1], bore(k)[2] + CASES[2]))
        frames.append(flak.visual(old['BARREL00_00'], 'BARREL00_%02d' % k, 5, (0, 0, 0), lods('BARREL00_%02d' % k), LIMITS if not k else 'matid13'))
        n = len(frames)
        frames.append(dummy('SHDUM%02d' % k, 'SHDUM00', n, hanging(muzzle), pak.onto((0, 0, 1), ahead / np.linalg.norm(ahead))))
        frames.append(dummy('CARDUM%02d' % k, 'CARDUM00', n, hanging(case), np.array((np.cross(fly, lie), fly, lie))))
    model['frames'] = frames
    h.save(model, os.path.join(a.out, 'Models', name + '.4ds'))
    print('%s: %s vertices, the sight %d' % (name, total, len(view['vertices']) // 32), flush=True)
    for k in range(4):
        build_shot(a, name, k)
    flat = {t: 1 for level in levels for g in level.groups.values() for t, _ in g}
    parts = [(f, levels[-1].mesh(groups_of(f, stand), (STILL, place), 0.0, flat)) for f, place in PLACES.items()]
    with open(os.path.join(a.out, 'Models', 's%s.6ds' % name), 'wb') as f:
        f.write(build_shadows.convert({'stamp': bytes(8), 'frames': []}, parts))
    return model


def socket_page(levels):
    """The nearest level's texture of the socket, which is grey only."""
    return levels[0].groups['socket'][0][0]


def build_shot(a, name, k):
    still, eye = pak.quat(STILL), tuple(float(v) for v in EYE_AT - PIN)
    side = ORDER[k][0]
    objects = [('BARREL00_%02d' % k, {'rot': [(0, still), (FRAMES, still)], 'pos': [(t, (0.0, 0.0, -d)) for t, d in RUN]}),
               ('cameraFPV', {'rot': [(t, tuple(pak.quat(pak.pitch(u) @ pak.yaw(side * s) @ LOOK))) for t, u, s in SHAKE], 'pos': [(0, eye), (FRAMES, eye)]})]
    with open(os.path.join(a.out, 'Models', name + '_f00_%02d.5DS' % k), 'wb') as f:
        f.write(h5.build(FRAMES, objects))


def build_wreck(a, levels, name, stand, intact):
    """The guns hang down, one side's run back, and on land a foot has given way. As build_flak38.build_wreck: what has moved is in the mesh."""
    kept = [g for f in PLACES for g in groups_of(f, stand)]
    names = sorted({t for level in levels for g in kept for t, _ in level.groups.get(g, [])})
    number = {n: i + 1 for i, n in enumerate(names)}
    sunk = pak.about((1.00, 0.02, 0.0), pak.roll(6.0) @ pak.pitch(-2.5), (0, -.012, 0)) if stand == 'base' else (STILL, np.zeros(3))
    drop = pak.then(pak.about(PIN, pak.pitch(-9.0)), sunk)
    parts = {'Podstavec': sunk, 'Lafeta': sunk, 'Prava': sunk, 'Kolebka': drop,
             **{'BARREL00_%02d' % k: pak.then((STILL, np.array((0, 0, -d))), drop) for k, d in enumerate((.075, 0, .075, .060))}}
    model = dict(intact, materials=[b.textured(intact['materials'][0], 'c' + n.replace('?', '')) for n in names], frames=[])
    total = [0] * 3
    for f in intact['frames']:
        if f['name'] not in parts:
            continue
        turn, pos = pak.place_of(intact['frames'], f)
        made = [level.mesh(groups_of(f['name'], stand), (turn, pos - lift(stand)), d, number, parts[f['name']]) for level, d in zip(levels, (14.0, 40.0, 0.0))]
        total = [t + len(q['vertices']) // 32 for t, q in zip(total, made)]
        model['frames'].append(dict(f, parent=0, pos=tuple(float(v) for v in pos), rot=pak.quat(turn), params='matid13', lods=made))
    h.save(model, os.path.join(a.out, 'Models', 'c%s.4ds' % name))
    print('c%s: %s vertices' % (name, total), flush=True)


def main():
    coats = 'd,e,w'
    if '--coats' in sys.argv:
        i = sys.argv.index('--coats')
        coats = sys.argv[i + 1]
        del sys.argv[i:i + 2]
    sys.argv += [] if '--pages' in sys.argv else ['--pages', '0,1,2,3,4,5,6']
    a = pak.options()
    a.coats = coats.split(',')
    if 'paint' in a.stage:
        for n in a.levels:
            flak.paint_level(a, n)
    if 'gun' in a.stage:
        colour, solid = flak.reticle()
        b.save_bmp(colour, os.path.join(a.out, 'Maps', 'la_flak38r.bmp'))
        b.save_bmp(solid, os.path.join(a.out, 'Maps', 'la_flak38ro.bmp'))
        levels = [Level(a, n) for n in range(5)]
        assert all(set(flak.FRAME) - {'view', 'gun'} <= set(level.groups) for level in levels), 'a level is not painted'
        ruined = [levels[n] for n in (1, 2, 4)]
        flak.burn(a, sorted({t for level in ruined for g, made in level.groups.items() for t, _ in made}))
        for name, coat, stand in GUNS:
            build_wreck(a, ruined, name, stand, build_gun(a, levels, name, coat, stand))


if __name__ == '__main__':
    main()
