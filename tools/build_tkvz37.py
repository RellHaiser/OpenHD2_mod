"""Builds the Czechoslovak heavy machine gun TK vz. 37 in a bunker's opening, in place of the game's la_m_Bunkr01, twice
(run tools/build_belts.py after it: that adds the moving belt):

    la_m_Bunkr01       with its telescope: the player looks through it
    la_m_Bunkr02       the same gun without it: the player aims over the iron sights. Missions know only the first name, so Iron_Sights/Models has it under that name too
    *_f00_00.5DS       a shot of each: the belt moves on by a round, the gun jumps, the eye shakes a little

    blender -b --factory-startup -P tools/build_tkvz37.py -- --glb DIR --game DIR --out DIR [--size N] [--stage paint,gun] [--levels 0,1,2,3] [--maps]

--glb   holds TKvz37_0.glb to TKvz37_3.glb: levels of detail from tools/tkvz37_source.py and Sculta
--game  the stock la_m_Bunkr01.4ds and la_m_Bunkr01_f00_00.5DS, and LA_flak.4ds, whose sight's material the telescope's picture is made after
--out   gets Models/, Iron_Sights/Models/, Maps/la_tk37*.bmp, and the painted levels as paint_*.blend, which the stage "gun" reads
--maps  also writes the pictures' normal and specular maps for OpenHD2 (the far levels': the specular map only)

Where the eye is. The telescope's is outside, before the wall, as in the game's own model: nothing of the opening is in its way. The gun and the sight's black mask are
in the room behind it, and the engine draws a room for an eye outside only if it is near the opening: OpenHD2 does (NearPortalDistance, 100 by default), the original
does not and shows the view without the mask and the lines. The iron sights' eye is in the room behind the gun and looks out through the opening: that works in both.
For that the bore is 3.6 cm lower than the game's was and the gun turns about a point 7 cm farther out: so the line of sight goes through the openings of
Czech6 at (nearly) every aim. The game's frames:

    SEAT00              the gunner; NO3RD: the player always looks from the eye's place
      HORT00            turns: the toothed arc and its shoe on the rail
        VERT00          tilts about the ball in the opening: the cradle with the belt's box, the hose, the wheel and the sketch of the terrain; the telescope; the eye and what it sees
          BARREL00_00   the gun, with the muzzle, the hands, the cases, and the belt in three parts
    Object02            on the wall: the ring, the rail, the bar with the pointer; and a box on the floor
    Stupacka            the game's: a tiny face on the ground
"""
import os
import struct
import sys

import bpy  # noqa: F401
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_breda37 as w        # noqa: E402
import build_m1919 as m          # noqa: E402
import build_mg34 as b           # noqa: E402
import build_mg34_lafette as l   # noqa: E402
import build_pak40 as k          # noqa: E402
import hd2_4ds as h              # noqa: E402
import hd2_5ds as h5             # noqa: E402
import tkvz37_paint              # noqa: E402

DISTANCES = w.DISTANCES
BELT = ('belt_in', 'belt_up', 'belt_out')
GUN, MOUNT, SHEET = ('gun', 'scope') + BELT, ('cradle', 'turn', 'fixed'), ('sheet',)
LAST_THIRD = {'turn', 'cradle', 'fixed'}     # their fourth level lacks the hose and the chart's rod: the third is the last
ASIDE = {'scope': 3.0, 'turn': -3.0, 'fixed': 6.0}          # metres to the left, in the source
NAMES = {0: ('la_tk37gun.bmp', 'la_tk37mnt.bmp', 'la_tk37map.bmp'), 1: ('la_tk37loda.bmp',), 2: ('la_tk37lodb.bmp',), 3: ('la_tk37lodc.bmp',)}
VIEW = ('la_tk37view.bmp', 'la_tk37viewo.bmp')
w.SOURCE, w.paint = 'TKvz37', tkvz37_paint
w.GUN, w.MOUNT, w.PAGES, w.NAMES, w.ASIDE = GUN, MOUNT + SHEET, {0: (GUN, MOUNT, SHEET)}, NAMES, ASIDE
w.PAGE_SIZES = {'la_tk37map.bmp': 1024}
w.FAR, w.SHAPES = {}, {3: ('AABB',)}         # (the plain shapes are few enough as they are)
k.AXLE, k.BODIES, k.ALONE = 0.0, tuple((g,) for g in GUN) + (('cradle', 'sheet'), ('turn',), ('fixed',)), ()

STOCK = 'la_m_Bunkr01'
PIN = (0.0, 1.385, 0.600)                    # the ball, in the model: metres right, up, ahead
# ---- places in the source, millimetres from the ball: ahead, to the left, up ----
SCOPE, SIGHT = (62.0, 64.0), 70.0            # the telescope's axis; the line over the iron sights
OUTSIDE, BEHIND = 740.0, -1050.0             # the eye: before the wall, or behind the gun, where nothing of it is nearer than the game draws
MUZZLE = 166.9
GRIP, FALL = (-860.1, 100.0, -92.4), 13.0    # a grip's middle; it hangs that many degrees lower than the game's
CASES, FLY, NARROW = (-722.0, -36.0, -6.0), (.93, .34, -.14), .76       # where the cases come out; the way: right, up, ahead. (The game draws them with a wider angle)
PITCH, PULL = 0.019, 0.018                   # of the rounds in the belt, and of the empty links
RECOIL, FRAMES = 0.005, 7
SHAKE = ((0, 0.0, 0.0), (1, 0.6, 0.15), (2, -0.3, -0.2), (3, 0.12, 0.1), (5, 0.0, 0.0), (FRAMES, 0.0, 0.0))
STEP = ((0, 0.0), (1, 0.45), (2, 1.0), (3, 0.0), (FRAMES, 0.0))         # the belt: at the third frame every round is where the next one was
# ---- the telescope's picture ----
GLASS, ROUND, WIDE = 0.150, 22.0, 0.46       # how far ahead of the eye; the picture's radius in degrees; half of the mask about it, in metres


def view_picture(a, n=1024, fine=2):
    """The round picture's black edge and the lines: a cross with marks, each a fifth of the large ones. As the colour and how solid it is."""
    half = np.tan(np.radians(ROUND + 1.5))
    v = ((np.arange(n * fine) + .5) / (n * fine) * 2 - 1) * half
    x, y = np.meshgrid(v, v)                             # rows from below, as tangents
    deg = np.degrees(np.arctan(np.hypot(x, y)))
    solid = np.clip((deg - (ROUND - .75)) / .75, 0, 1) ** 2
    wide = 2 * half / n                                  # a pixel
    near = lambda d, w: np.clip(w * wide / 2 + .5 * wide - d, 0, wide) / wide                  # noqa: E731
    one = np.tan(np.radians(1.0))
    lines = near(abs(x), 1.5) * ((y < -.28 * one) | (y > .28 * one)) * (y < 9 * one) + near(abs(y), 1.5) * (abs(x) > .28 * one) * (abs(x) < 13 * one)
    for i in range(1, 27):                               # half degrees to the sides, the full ones longer, every fifth with a tail below
        t = i * one / 2
        if i <= 26:
            long = .62 if i % 10 == 0 else .36 if i % 2 == 0 else .18
            lines += near(abs(abs(x) - t), 1.5) * (abs(y) < long * one)
        if i <= 18:
            long = .62 if i % 10 == 0 else .36 if i % 2 == 0 else .18
            lines += near(abs(y + t), 1.5) * (abs(x) < long * one)
    lines += near(np.hypot(x, y), 2.2)
    thick = (abs(x) > 13 * one) & (abs(y) < .10 * one) | (y < -9 * one) & (abs(x) < .10 * one)
    solid = np.maximum(solid, np.clip(np.maximum(lines, thick), 0, 1) * .92)
    solid = solid.reshape(n, fine, n, fine).mean((1, 3))[..., None]
    rim = np.exp(-((deg - (ROUND - .15)) / .22) ** 2).reshape(n, fine, n, fine).mean((1, 3))[..., None]
    colour = np.array((.006, .006, .007)) + rim * np.array((.050, .055, .070)) * .8            # a glint of the tube
    for name, picture in zip(VIEW, (colour, solid)):
        b.save_bmp(np.broadcast_to(picture, (n, n, 3)), os.path.join(a.out, 'Maps', name))


def view_mesh(material):
    """The picture as a square and the black about it, seen from behind."""
    half, black = GLASS * np.tan(np.radians(ROUND + 1.5)), (.004, .004)
    corners = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    points = [(x * half, y * half, .5 + x / 2, .5 - y / 2) for x, y in corners]
    points += [(x * r, y * r, *black) for r in (half, WIDE) for x, y in corners]             # 4 to 7 inside, 8 to 11 outside
    faces = [(0, 2, 1), (0, 3, 2)]
    for i in range(4):
        j = (i + 1) % 4
        faces += [(4 + i, 8 + j, 8 + i), (4 + i, 4 + j, 8 + j)]
    return {'distance': 0.0, 'unk': 0, 'vertices': b''.join(struct.pack('<8f', x, y, 0, 0, 0, -1, u, v) for x, y, u, v in points),
            'groups': [{'faces': b''.join(struct.pack('<3H', *f) for f in faces), 'material': material}]}


def build_gun(a, levels, model, optical, where='Models'):
    """The game's frames of the same names, with new meshes and places."""
    rig = h.load(os.path.join(a.game, STOCK + '.4ds'))
    old = {f['name']: f for f in rig['frames']}
    names = k.textures(levels)
    donor = next(q for q in rig['materials'] if q['diffuse_map'].upper() == 'LA_KM01.BMP')
    flak = h.load(os.path.join(a.game, 'LA_flak.4ds'))
    glass = flak['materials'][next(f for f in flak['frames'] if f['name'] == 'zamerovac')['lods'][0]['groups'][0]['material'] - 1]
    rig['materials'] = [b.textured(donor, n) for n in names]
    if optical:
        rig['materials'].append(dict(glass, diffuse_map=VIEW[0].upper(), alpha_map=VIEW[1].upper(), ambient=(1.0, 1.0, 1.0, 0.0), diffuse=(1.0, 1.0, 1.0, 0.0), emission=(.55, .55, .55, 0.0)))
    number = {n: i + 1 for i, n in enumerate(names)}
    like, seat = old['BARREL00_00'], old['SEAT00']['pos']
    total = [0] * len(levels)

    def lods(groups, origin=PIN, count=len(levels)):
        whole = set(groups) & LAST_THIRD
        count = min(count, 3) if whole else count
        made = []
        for i, level in enumerate(levels[:count]):
            meshes = [level.mesh([g], (np.eye(3), np.array(origin)), DISTANCES[i], number, (np.eye(3), np.array((ASIDE.get(g, 0.0), PIN[1], PIN[2])))) for g in groups]
            made.append(m.merged(meshes))
            total[i] += len(made[-1]['vertices']) // 32
        if count < len(levels):
            made[-1]['distance'] = 0.0 if whole else DISTANCES[-2] ** 2
        return made

    def at(x, y, z):                                     # a source place in the space of a frame at the ball
        return (-y / 1000, z / 1000, x / 1000)

    frames = [dict(old['SEAT00']),
              dict(old['HORT00'], parent=1, pos=l.minus(PIN, seat)),
              dict(old['VERT00'], parent=2, pos=(0.0, 0.0, 0.0)),
              dict(l.visual(like, 'BARREL00_00', 3, (0, 0, 0), lods(('gun',))), params=like['params'])]

    def dummy(name, parent, pos, turn=None):
        f = dict(old[name], parent=parent, pos=tuple(float(v) for v in pos), rot=(0.0, 0.0, 0.0, 1.0) if turn is None else tuple(k.quat(turn)))
        frames.append(dict(f, scale=(1.0, 1.0, 1.0)))

    for i, g in enumerate(BELT):
        frames.append(l.visual(like, 'ammo0%d' % (7 + i), 4, (0, 0, 0), lods((g,), PIN, 3)))
    dummy('SHDUM00', 4, at(MUZZLE, 0, 0))
    fly = np.array(FLY) / np.linalg.norm(FLY)
    lie = np.array((0, 0, 1)) - fly * fly[2]
    lie /= np.linalg.norm(lie)
    dummy('CARDUM00', 4, at(CASES[0], CASES[1] * NARROW, CASES[2]), np.array((np.cross(fly, lie), fly, lie)))
    for name, side in (('RWS', 1), ('LWS', -1)):         # as the game's hands hold the game's grips, and turned with ours
        r = np.radians(-side * FALL)
        roll = np.array(((np.cos(r), np.sin(r), 0), (-np.sin(r), np.cos(r), 0), (0, 0, 1)))
        dummy(name, 4, np.array(at(GRIP[0], -side * GRIP[1], GRIP[2])) + (0, -.006, .004), world_turn(rig['frames'], name) @ roll)
    frames.append(l.visual(like, 'Cylinder06', 2, (0, 0, 0), lods(('turn',))))
    frames.append(l.visual(like, 'Cylinder03', 3, (0, 0, 0), lods(('cradle', 'sheet'))))
    if optical:
        frames.append(l.visual(like, 'Dalekohled', 3, (0, 0, 0), lods(('scope',))))
    eye = at(OUTSIDE, *SCOPE) if optical else at(BEHIND, 0, SIGHT)
    dummy('CAMERAFPV', 3, eye)
    dummy('CAMERA3RD', 3, eye)
    if optical:
        frames.append(dict(l.visual(like, 'VIEW00', 3, np.add(eye, (0, 0, GLASS)), [view_mesh(len(names) + 1)]), params='matid15'))
    frames.append(dict(old['Stupacka'], lods=[dict(q, groups=[dict(g, material=1) for g in q['groups']]) for q in old['Stupacka']['lods']]))
    frames.append(l.visual(like, 'Object02', 0, PIN, lods(('fixed',))))
    rig['frames'] = frames
    os.makedirs(os.path.join(a.out, where), exist_ok=True)
    h.save(rig, os.path.join(a.out, where, model + '.4ds'))
    print('%s/%s: %s vertices' % (where, model, total), flush=True)
    build_shot(a, os.path.join(a.out, where, model + '_f00_00.5DS'), {f['name']: f for f in frames}, eye)


def world_turn(frames, name):
    """A frame's axes in the model, as rows."""
    i, turn = next(i for i, f in enumerate(frames) if f['name'] == name) + 1, np.eye(3)
    while i:
        f = frames[i - 1]
        turn, i = turn @ np.diag(f['scale']) @ np.array(h5.quat_matrix(f['rot']), float), f['parent']
    return turn / np.linalg.norm(turn, axis=1)[:, None]


def build_shot(a, path, frames, eye):
    still = (0.0, 0.0, 0.0, 1.0)

    def moved(f, right=0.0, up=0.0, ahead=0.0):
        x, y, z = frames[f]['pos']
        return (x + right, y + up, z + ahead)

    kick = ((0, 0.0), (1, RECOIL), (3, 0.0), (FRAMES, 0.0))
    turns = [(t, k.pitch(up) @ k.yaw(side)) for t, up, side in SHAKE]
    objects = [('BARREL00_00', {'rot': [(0, still), (FRAMES, still)], 'pos': [(t, moved('BARREL00_00', ahead=-d)) for t, d in kick]}),
               ('CAMERAFPV', {'rot': [(t, tuple(k.quat(q))) for t, q in turns]}),
               ('ammo07', {'pos': [(t, moved('ammo07', right=-PITCH * u)) for t, u in STEP]}),
               ('ammo08', {'pos': [(t, moved('ammo08', up=PITCH * u)) for t, u in STEP]}),
               ('ammo09', {'pos': [(t, moved('ammo09', up=-PULL * u)) for t, u in STEP]})]
    if 'VIEW00' in frames:                               # stays before the eye
        objects.append(('VIEW00', {'rot': [(t, tuple(k.quat(q))) for t, q in turns], 'pos': [(t, tuple(np.array(eye) + np.array((0, 0, GLASS)) @ q)) for t, q in turns]}))
    donor = h5.load(os.path.join(a.game, STOCK + '_f00_00.5DS'))
    with open(path, 'wb') as f:
        f.write(h5.build(FRAMES, objects, donor['raw'][6:14]))


def main():
    a = w.options()
    if 'paint' in a.stage:
        for number in a.levels:
            w.paint_level(a, number)
    if 'gun' in a.stage:
        view_picture(a)
        levels = [k.Level(a, n) for n in range(len(DISTANCES))]
        build_gun(a, levels, STOCK, True)
        build_gun(a, levels, 'la_m_Bunkr02', False)
        build_gun(a, levels, STOCK, False, os.path.join('Iron_Sights', 'Models'))


if __name__ == '__main__':
    main()
