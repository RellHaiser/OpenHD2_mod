"""The ammunition belts that OpenHD2 hangs between the mounted machine guns and their boxes (OpenHD2_game, src/game/weapon_belt.h). It takes the meshes from
the finished models, so their textures stay as they are. GUNS, below, has all the guns.

    blender -b --factory-startup -P tools/build_belts.py -- --mods mods [gun ...]         all of them, or these models only

For each kind of belt it writes belt_*.4ds, a round in its link in up to three levels, beside the guns that have it. Each gun's model gets
    BELTNN_NN and beltway1 ...   where the belt runs in the gun (on what the feed moves with)
    beltwayN_NN_NN               where it runs on from there, over a guide that does not tilt with the gun: the twin .50's
    BELTSTANDNN_NN               the middle of the bottom of a box on the ground, which the game sets down on what is there
    BELTBOXNN_NN                 where it comes up from the rounds in the box
    beltleg                      what it goes around: the mount's leg, the gun's side, the box's edge
    truhlik or kasten            the box, where the gun had none: on the ground to its left, or on the M1919A4's tray
    BELTDRUMNN_NN, beltway1 ...  on the Gurttrommel of the carried guns (first person), the BMW and the lying MG 42: the belt from the gun through its opening and
                                 inside it
    mgdrum                       the lying MG 42's Gurttrommel, the carried one's, in place of its fixed belt
    naboj_bedna                  a layer of rounds in it, which goes down with the shots and is gone when the belt's end has left the box ("beltstore")
and the property "fixedbelt" on the fixed pieces of belt, which OpenHD2 hides then. The original game knows none of these properties: it shows the fixed belt as
before, and the box beside it. All of it can be done again on a model that has it already. The guns' own build scripts make them without it: run this after them."""
import math
import os
import struct
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hd2_4ds as h              # noqa: E402
import hd2_5ds as h5             # noqa: E402

STRAIGHT = (0.0, 0.0, 0.0, 1.0)
DISTANCES = (3.0, 8.0, 20.0)                 # metres up to which each level of a round is drawn: up to 40 of them hang at the gun
COARSE = 0.30                                # the third level's share of the second's triangles


def points(level):
    return np.frombuffer(level['vertices'], '<f4').reshape(-1, 8)


def triangles(group):
    return np.frombuffer(group['faces'], '<u2').reshape(-1, 3)


def taken(level, faces, material, move, metres=None):
    """A level of some of another's faces, moved."""
    used, faces = np.unique(faces, return_inverse=True)
    v = points(level)[used].copy()
    v[:, :3] += np.array(move, '<f4')
    return dict(level, vertices=v.astype('<f4').tobytes(), groups=[{'faces': faces.reshape(-1, 3).astype('<u2').tobytes(), 'material': material}],
                distance=level['distance'] if metres is None else metres * metres)


def pieces(level, group):
    """The faces of each connected piece of a group."""
    v, faces = points(level), triangles(group)
    _, same = np.unique((v[:, :3] * 1e5).round().astype(int), axis=0, return_inverse=True)
    same = same.reshape(-1)
    root = np.arange(same.max() + 1)
    while True:
        least = root[same[faces]].min(1)
        before = root.copy()
        for k in range(3):
            np.minimum.at(root, same[faces[:, k]], least)
        root = root[root]
        if (root == before).all():
            break
    which = root[same[faces[:, 0]]]
    return [faces[which == r] for r in np.unique(which)]


def along_z(direction):
    """The rotation that turns z to `direction`, as the file has it."""
    x, y, z = np.array(direction) / np.linalg.norm(direction)
    q = np.array((y, -x, 0.0, 1.0 + z))                                      # (the file's are the other way around: tools/render4ds.py)
    return tuple(float(c) for c in q / np.linalg.norm(q))


def coarser(level, share):
    """A level with fewer triangles, by Blender."""
    import bpy
    import build_mg34 as b
    b.reset()
    v, faces = points(level), triangles(level['groups'][0])
    places, same = np.unique((v[:, :3] * 1e6).round().astype(int), axis=0, return_inverse=True)
    same = same.reshape(-1)
    me = bpy.data.meshes.new('round')
    me.from_pydata([(p[2] / 1e6, -p[0] / 1e6, p[1] / 1e6) for p in places], [], [tuple(int(same[i]) for i in reversed(f)) for f in faces])
    uv = me.uv_layers.new()
    for polygon, f in zip(me.polygons, faces):
        for loop, i in zip(polygon.loop_indices, reversed(f)):
            uv.data[loop].uv = (float(v[i, 6]), 1.0 - float(v[i, 7]))
    o = bpy.data.objects.new('round', me)
    bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.objects.active = o
    b.decimate(o, share)
    b.shade(o, 70)
    return b.level(o, b.placer(0, 0), 1)

# ---- what a model gets -------------------------------------------------------------------------------------

class Rig:
    """A gun's model, with what an earlier run added taken out again."""

    def __init__(self, path):
        self.path = path
        self.model = h.load(path)
        self.frames = self.model['frames']
        first = next((i for i, f in enumerate(self.frames) if f['name'].startswith('BELT')), len(self.frames))
        self.added = {f['name']: f for f in self.frames[first:]}             # (they are behind all others)
        behind = [f for f in self.frames[first:] if f['name'].startswith('VIEW')]                            # (tools/near_piece.py's: it stays)
        del self.frames[first:]
        self.frames += behind
        self.dummy = next(f for f in self.frames if f['name'].upper().startswith('SHDUM'))
        self.visual = next(f for f in self.frames if f.get('lods'))

    def find(self, name):
        return next(f for f in self.frames if f['name'] == name)

    def names(self):
        return {f['name'] for f in self.frames}

    def number(self, name):
        return 1 + self.frames.index(self.find(name)) if name else 0

    def material(self, texture):
        """The number of the material with this texture, a new one if need be."""
        names = [m['diffuse_map'].upper() for m in self.model['materials']]
        if texture.upper() not in names:
            self.model['materials'].append(dict(self.model['materials'][0], diffuse_map=texture.upper()))
            return len(self.model['materials'])
        return 1 + names.index(texture.upper())

    def origin(self, name):
        """A frame's place in the model, all aims at 0."""
        place, i = np.zeros(3), self.number(name)
        while i:
            place, i = place + np.array(self.frames[i - 1]['pos']), self.frames[i - 1]['parent']
        return place

    def add(self, name, parent, pos, params='', rot=STRAIGHT):
        self.frames.append(dict(self.dummy, name=name, parent=self.number(parent) if isinstance(parent, str) else parent, pos=tuple(float(c) for c in pos),
                                rot=rot, params=params))
        return len(self.frames)

    def leg(self, parent, a, b, radius):
        a, b = np.array(a), np.array(b)
        self.add('beltleg', parent, (a + b) / 2, 'length=%.3f,radius=%.3f' % (np.linalg.norm(b - a), radius), along_z(b - a))

    def wall(self, parent, x, top, behind, ahead):
        """A box's edge nearer the gun, and below it the insides of the walls about the place where the belt comes up: `behind` and `ahead` are where."""
        self.leg(parent, (x, top, behind), (x, top, ahead), 0.004)
        for down in (0.020, 0.050, 0.080):
            self.leg(parent, (x + 0.010, top - down, behind), (x + 0.010, top - down, ahead), 0.013)
        for down in (0.014, 0.045):
            for z in (behind - 0.009, ahead + 0.009):
                self.leg(parent, (x, top - down, z), (x - 0.075, top - down, z), 0.012)

    def stand(self, nn, low, high):
        """For a box that stands on the ground, `low` and `high` its corners: the dummy that the game sets down, and its place in the model."""
        at = np.array(((low[0] + high[0]) / 2, low[1], (low[2] + high[2]) / 2))
        self.add('BELTSTAND' + nn, 0, at, 'length=%.3f,width=%.3f,away=-0.6' % (high[0] - low[0], high[2] - low[2]))
        return 'BELTSTAND' + nn, at

    def show(self, name, parent, pos, lods, params):
        self.frames.append(dict(self.visual, name=name, parent=self.number(parent), pos=tuple(float(c) for c in pos), rot=STRAIGHT, scale=(1.0, 1.0, 1.0),
                                params=params, lods=lods, rflags=self.visual['rflags'] | h.VISUAL_NOT_IN_BOX))      # (soldiers walk past the gun as before)

    def fixed(self, names, params='fixedbelt'):
        for name in names:
            self.find(name)['params'] = params

    def without(self, names):
        """Takes these frames out of the model, and their motion out of its shot. Nothing may hang below them."""
        gone = [i for i, f in enumerate(self.frames, 1) if f['name'] in names]
        assert not any(f['parent'] in gone for f in self.frames)
        for f in self.frames:
            f['parent'] -= sum(i < f['parent'] for i in gone)
        self.frames[:] = [f for f in self.frames if f['name'] not in names]
        path = self.path[:-4] + '_f00_00.5DS'
        shot = h5.load(path)
        if any(o['name'] in names for o in shot['objects']):
            kept = []
            for o in shot['objects']:
                if o['name'] not in names:
                    kept.append((o['name'], {track: [(t, struct.unpack_from('<4f' if track == 'rot' else '<3f', shot['raw'], at + i * (16 if track == 'rot' else 12)))
                                                     for i, t in enumerate(times)] for track, (times, at) in h5.tracks(shot, o).items()}))
            with open(path, 'wb') as f:
                f.write(h5.build(shot['frames'], kept, shot['raw'][6:14]))

    def without_spare_materials(self):
        used = sorted({g['material'] for f in self.frames for l in f.get('lods') or () for g in l['groups']} - {0})
        self.model['materials'] = [self.model['materials'][i - 1] for i in used]
        for f in self.frames:
            for l in f.get('lods') or ():
                l['groups'] = [dict(g, material=1 + used.index(g['material']) if g['material'] else 0) for g in l['groups']]

    def belt(self, parent, way, params, barrel='00_00'):
        """The belt's way on `parent`, from the round in the chamber on."""
        number = self.add('BELT' + barrel, parent, way[0], params)
        for i, p in enumerate(way, 1):
            self.add('beltway%d' % i, number, np.array(p) - way[0])

    def save(self):
        h.save(self.model, self.path)
        print('%s: marked' % os.path.basename(self.path))


def over_edge(start, edge, bend, angles):
    """Straight out of the chamber to x = `edge`, then over it in a bend."""
    x, y, z = start
    return [start] + [(edge - bend * math.sin(math.radians(t)), y - bend * (1 - math.cos(math.radians(t))), z) for t in (0,) + angles]


def moved(level, by, material=None, metres=None):
    v = points(level).copy()
    v[:, :3] += np.array(by, '<f4')
    groups = level['groups'] if material is None else [dict(g, material=material) for g in level['groups']]
    return dict(level, vertices=v.astype('<f4').tobytes(), groups=groups, distance=level['distance'] if metres is None else metres * metres)


def row(level, places, material, metres):
    """Copies of a round at `places`, in one level."""
    v, count = points(level), len(points(level))
    every = np.vstack([np.hstack((v[:, :3] + np.array(p, '<f4'), v[:, 3:])) for p in places])
    faces = np.vstack([np.vstack([triangles(g) for g in level['groups']]).astype(int) + i * count for i in range(len(places))])
    return dict(level, vertices=every.astype('<f4').tobytes(), groups=[{'faces': faces.astype('<u2').tobytes(), 'material': material}], distance=metres * metres)


# ---- the M1919A4 -------------------------------------------------------------------------------------------
# All of them have the same gun about the pin: x to the right, y up, z ahead.

M1919_WAY = over_edge((-0.0061, 0.062, -0.0457), -0.046, 0.024, (20, 40))
M1919_FIXED = ['naboj%02d' % i for i in range(1, 7)] + ['pas01']
JEEP_TOP = -0.0295                           # the upper side of the rounds in the SAS Jeep's box, about the pin: 3 cm higher than they were
JEEP_LOW = -0.125                            # its floor


class JeepBox:
    """The SAS Jeep's box with its tray, and the rounds that lie in it."""

    def __init__(self, mods):
        rig = Rig(os.path.join(mods, 'M1919/Models/la_Jeepsas.4ds'))
        self.lods = rig.find('truhlik')['lods']
        self.textures = [m['diffuse_map'].upper() for m in rig.model['materials']]
        belt = [g for g in self.lods[0]['groups'] if self.textures[g['material'] - 1] == 'W_M1919BELT.BMP']
        rounds = taken(self.lods[0], triangles(belt[0]), 1, (0, 0, 0)) if belt else rig.added['naboj_bedna']['lods'][0]
        self.rounds = moved(rounds, (0.0, JEEP_TOP - points(rounds)[:, 1].max(), 0.0))
        # (Once they are a frame of their own, they are no longer in the box's.)
        self.lods = [dict(l, groups=[g for g in l['groups'] if self.textures[g['material'] - 1] != 'W_M1919BELT.BMP']) for l in self.lods]

    def with_tray(self, rig):
        return [dict(l, groups=[dict(g, material=rig.material(self.textures[g['material'] - 1])) for g in l['groups']]) for l in self.lods]

    def alone(self, rig, side, ground, middle):
        """Without the tray, its right side, its floor and the middle of its width there. Also the move that it took, and its corners."""
        near = []
        for level in self.lods[:2]:
            # (The tray holds it from below; the box is the piece that reaches highest.)
            near.append((level, max(pieces(level, level['groups'][0]), key=lambda f: points(level)[f.ravel(), 1].max())))
        at = points(self.lods[0])[near[0][1].ravel(), :3]
        low, high = at.min(0), at.max(0)
        move = np.array((side - high[0], ground - low[1], middle - (low[2] + high[2]) / 2))
        box = [taken(level, faces, rig.material('W_M1919MNT.BMP'), move) for level, faces in near]
        for level in self.lods[2:]:
            # From farther off it is a block with the tray: the same block, as large as the box.
            v = points(level).copy()
            a, b = v[:, :3].min(0), v[:, :3].max(0)
            v[:, :3] = (v[:, :3] - a) / (b - a) * (high - low) + low + move
            box.append(dict(level, vertices=v.astype('<f4').tobytes(), groups=[dict(g, material=rig.material('W_M1919LOD.BMP')) for g in level['groups']]))
        return box, move, low + move, high + move


def m1919(rig, jeep, seat, barrel_parent, pin_parent, box_at, legs):
    """`box_at`: (right side, ground, middle) of a box on the ground, or None for the one on the gun's tray."""
    nn = seat + '_00'
    rig.fixed(M1919_FIXED if 'pas01' in rig.names() else M1919_FIXED[1:-1] + ['ammo'], 'fixedbelt,of=' + nn)
    params = 'belt=belt_m1919,pitch=0.0155'
    store = 'beltstore,of=' + nn
    if box_at:
        box, move, low, high = jeep.alone(rig, *box_at)
        rig.belt(barrel_parent, M1919_WAY, params + ',floor=%g' % box_at[1], nn)
        stand, at = rig.stand(nn, low, high)
        rig.add('BELTBOX' + nn, stand, (high[0] - 0.035 - at[0], JEEP_TOP + move[1] + 0.002 - at[1], box_at[2] - at[2]), 'slack=1.06,sinks=%.3f' % (JEEP_TOP - JEEP_LOW - 0.014))
        rig.wall(stand, high[0] - at[0], high[1] - 0.003 - at[1], low[2] + 0.003 - at[2], high[2] - 0.003 - at[2])
        for a, b, radius in legs:
            rig.leg(0, a, b, radius)
        rig.show('truhlik', stand, -at, box, 'matid12')
        rig.show('naboj_bedna', stand, -at, [moved(jeep.rounds, move, rig.material('W_M1919BELT.BMP'), DISTANCES[1])], store)
    else:
        # (Straight down into the box beside it.)
        rig.belt(barrel_parent, M1919_WAY[:3] + [(-0.0615, 0.0553, M1919_WAY[0][2]), (-0.0685, 0.0420, M1919_WAY[0][2])], params, nn)
        rig.add('BELTBOX' + nn, pin_parent, (-0.0695, JEEP_TOP - 0.007, M1919_WAY[0][2]), 'slack=1.0,sinks=%.3f' % (JEEP_TOP - JEEP_LOW - 0.014))
        if 'truhlik' in rig.names():
            rig.find('truhlik')['lods'] = jeep.with_tray(rig)
        else:
            rig.show('truhlik', pin_parent, (0, 0, 0), jeep.with_tray(rig), 'matid12')
        rig.show('naboj_bedna', pin_parent, (0, 0, 0), [moved(jeep.rounds, (0, 0, 0), rig.material('W_M1919BELT.BMP'), DISTANCES[1])], store)
    rig.leg(barrel_parent, (-0.010, 0.010, -0.140), (-0.010, 0.010, 0.020), 0.022)            # the receiver below the feedway
    rig.leg(pin_parent, (-0.022, -0.050, -0.030), (-0.022, -0.050, 0.030), 0.024)             # the pintle's fork


# ---- the MG 34 and MG 42 -----------------------------------------------------------------------------------

MG_ROUNDS = 20                               # in the layer that shows
MG_TOP, MG_LOW = 0.138, 0.012                # the middle of that in the full box, and in the empty one
MG_EXIT = 0.035                              # the belt comes up so far from the box's right side


def german(rig, mods, fixed, edge, side, ground, parent=None, legs=(), gun=(), slack=1.03):
    """`edge`: where the belt goes over the edge of the feed, along the gun's x. `side`: the box's right side, `ground`: what it stands on, both in `parent`.
    `legs`: in the model, `gun`: on the gun."""
    first = rig.find('naboj01')
    texture = rig.model['materials'][first['lods'][0]['groups'][0]['material'] - 1]['diffuse_map'].upper()
    rounds = first['lods']
    rig.fixed(fixed)
    x, y, z = first['pos']
    rig.belt('BARREL00_00', over_edge((0.0035, y, z), edge, 0.024, (20, 40)), 'belt=belt_%s,pitch=0.0145,floor=%.4g' % (texture[2:6].lower(), rig.origin(parent)[1] + ground))
    middle = (rig.origin('BARREL00_00') - rig.origin(parent))[2] + z
    box = h.load(os.path.join(mods, 'MG42/Models/w_mgkasten.4ds'))['frames'][0]['lods']
    if not parent:
        corners = points(box[0])[:, :3] + (side, ground, middle)
        parent, at = rig.stand('00_00', corners.min(0), corners.max(0))
        side, ground, middle = side - at[0], ground - at[1], middle - at[2]
    rig.add('BELTBOX00_00', parent, (side - MG_EXIT, ground + MG_TOP + 0.004, middle), 'slack=%g,sinks=%.3f' % (slack, MG_TOP - MG_LOW))
    rig.wall(parent, side - 0.001, ground + 0.166, middle - 0.047, middle + 0.047)
    for a, b, radius in legs:
        rig.leg(0, a, b, radius)
    for a, b, radius in gun:
        rig.leg('BARREL00_00', a, b, radius)
    rig.show('kasten', parent, (side, ground, middle), [moved(l, (0, 0, 0), rig.material('W_MGKASTEN.BMP')) for l in box], 'matid12')
    places = [(-MG_EXIT - 0.0145 * (i + 1), MG_TOP, 0.0) for i in range(MG_ROUNDS)]
    belt = rig.material(texture)
    rig.show('naboj_bedna', parent, (side, ground, middle), [row(l, places, belt, d) for l, d in zip(rounds, (4.0, 15.0))], 'beltstore')


# ---- the M2HB ----------------------------------------------------------------------------------------------

def m2hb(rig, seat):
    """Its box is on the cradle, and its rounds lie in it already: they have to go down."""
    nn, pin = seat + '_00', 'VERT' + seat
    names = ['m2naboj%02d' % i for i in range(1, 10)]
    way = [np.array(rig.find(n)['pos']) + (0.0, 0.0, 0.069) for n in names[:8]]
    rig.fixed(names + ['m2clanek'], 'fixedbelt,of=' + nn)
    store = rig.find('m2pas')
    store['params'] = 'beltstore,of=' + nn
    rig.belt(pin, way, 'belt=belt_m2hb,pitch=0.0245,roll=50', nn)
    rig.add('BELTBOX' + nn, pin, (store['pos'][0] + 0.0008, store['pos'][1] - 0.004, way[0][2]), 'slack=1.05,sinks=0.122')
    rig.wall(pin, -0.140, 0.112, -0.155, 0.0)


# ---- the twin .50 ------------------------------------------------------------------------------------------

def twin(rig):
    """The belts run from the boxes in the ring, which turns, up to a guide on the mount, and from there to the guns, which tilt."""
    pin = rig.origin('VERT00') - rig.origin('HORT00')
    for k, side in ((0, -1), (1, 1)):
        nn = '00_%02d' % k

        def rounds(name, level=0):
            """The places of a fixed piece's rounds and where their bullets point."""
            f = rig.find(name)
            l = f['lods'][level]
            found = []
            for part in pieces(l, l['groups'][0]):
                v = points(l)[np.unique(part), :3]
                _, _, axes = np.linalg.svd(v - v.mean(0), full_matrices=False)
                if np.ptp(v @ axes[0]) > 0.1:                                # (not the links)
                    way = axes[0] if axes[0][2] > 0 else -axes[0]
                    t = v @ way
                    found.append((v.mean(0) + way * ((t.min() + t.max()) / 2 - v.mean(0) @ way) + np.array(f['pos']), way))
            return found

        fed = sorted(rounds('pas%d' % (10 + k)), key=lambda r: abs(r[0][0]))
        turning = sorted(rounds('pas%d' % (14 + k)), key=lambda r: abs(r[0][0]))
        rise = sorted(rounds('pas%02d' % (8 + k)), key=lambda r: -r[0][1])
        rig.fixed(['pas%02d' % (8 + k), 'pas%d' % (10 + k), 'pas%d' % (14 + k)], 'fixedbelt,of=' + nn)
        rig.find('pas%d' % (12 + k))['params'] = 'beltstore,of=' + nn
        z = fed[0][0][2]
        chamber = np.array((side * 0.0825, fed[0][0][1], z))
        rig.belt('VERT00', [chamber, fed[-2][0]], 'belt=belt_mk17,pitch=0.0245,roll=50,fan=8', nn)
        guide = turning + rise[:1]
        for i, (place, way) in enumerate(guide, 3):
            rig.add('beltway%d_%s' % (i, nn), 'HORT00', place, rot=along_z(way))
        last, way = rise[-1]
        up = rise[-4][0] - last
        up /= np.linalg.norm(up)
        rig.add('BELTBOX' + nn, 'HORT00', last, 'slack=1.01', turned_to(up, way))
        print('   twin %s: chamber %s, guide %s to %s, box %s' % (nn, chamber.round(3), guide[0][0].round(3), guide[-1][0].round(3), last.round(3)))


# ---- the TK vz. 37 -----------------------------------------------------------------------------------------

TK_MIDDLE = -0.6233


def tkvz37(rig):
    """It is fed from the right, out of a box on its cradle."""
    rig.fixed(['ammo07', 'ammo08'])
    way = [(0.0, 0.016, TK_MIDDLE), (0.0570, 0.016, TK_MIDDLE), (0.0757, 0.0138, TK_MIDDLE), (0.0865, 0.0, TK_MIDDLE)]
    rig.belt('BARREL00_00', way, 'belt=belt_tk37,pitch=0.019,roll=55')
    rig.add('BELTBOX00_00', 'VERT00', (0.0885, -0.082, TK_MIDDLE), 'slack=1.0,sinks=0.128')
    near, middle = tk_round(rig, 0), tk_round(rig, 1)
    places = [(0.0885 + 0.019 * i, -0.088, TK_MIDDLE) for i in range(1, 6)]
    rig.show('naboj_bedna', 'VERT00', (0, 0, 0), [row(near, places, 1, 4.0), row(middle, places, 2, 15.0)], 'beltstore')


def tk_round(rig, level):
    """The round in the chamber, with its part of the belt: about its middle, and turned over, as the belt comes from the right."""
    l = rig.find('ammo07')['lods'][level]
    found = []
    for group in l['groups']:
        for part in pieces(l, group):
            v = points(l)
            inside = np.abs(v[part, 0].mean(1)) < 0.0095                     # (the links hang together: those of this round)
            if inside.any():
                found.append(part[inside])
    new = taken(l, np.vstack(found), 1, (0.0, -0.016, -TK_MIDDLE))
    v = points(new).copy()
    v[:, [0, 1, 3, 4]] *= -1
    return dict(new, vertices=v.astype('<f4').tobytes())


# ---- the Gurttrommel ---------------------------------------------------------------------------------------
# It hangs at the side of the feed. The belt's file is tools/build_drum_belt.py's. The places are the gun's, about the first-person model's frame "magazine", which is turned half around.

DRUM_MIDDLE = (-0.0963, -0.0535)             # x and y of the drum's axis
DRUM_OPENING = (-0.0330, -0.0310, -0.1808)   # the middle of its opening, towards the gun, and of a round there
# The rounds lie so far from the axis, along its wall: from the opening up and over. (The drum is not straight: farther round a round does not fit any more.)
DRUM_COIL, DRUM_TURN = 0.049, range(38, 93, 18)
HALF_TURN = (0.0, 1.0, 0.0, 0.0)


def drum(rig, parent, nn, feed, by=(0.0, 0.0, 0.0), origin=None):
    """`feed`: y and z of the rounds in the gun. `by`: how far this gun's drum is from the MG 34's. `origin`: of a parent that is not turned."""
    by = np.array(by)
    middle, opening = np.array(DRUM_MIDDLE) + by[:2], np.array(DRUM_OPENING) + by
    way = [(-0.0014, *feed), (opening[0] + 0.014, *feed), opening]
    for turn in DRUM_TURN:
        t = math.radians(turn)
        way.append((middle[0] + DRUM_COIL * math.cos(t), middle[1] + DRUM_COIL * math.sin(t), opening[2]))
    way = np.array(way)
    # (Whole rounds from the chamber to the opening: so one lies right in it, in a full drum too.)
    length = np.linalg.norm(way[1] - way[0]) + np.linalg.norm(way[2] - way[1])
    way[0, 0] += round(length / 0.0145) * 0.0145 - length - 1e-4
    at = way[0] * (-1, 1, -1) if origin is None else way[0] - origin
    number = rig.add('BELTDRUM' + nn, parent, at, 'belt=belt_gurt34,pitch=0.0145,opening=3', HALF_TURN if origin is None else STRAIGHT)
    for i, p in enumerate(way, 1):
        rig.add('beltway%d' % i, number, p - way[0])


def drum_of_bmw(rig):
    """The carried gun's drum, about its own middle."""
    drum(rig, 'mgdrum', '02_00', MG34_FEED, origin=np.array((*DRUM_MIDDLE, -0.1803)))


MG34_FEED, MG42_FEED = (-0.0281, -0.1839), (-0.0219, -0.1509)
MG42_DRUM = (-0.004, 0.0, 0.031)


def drum_of_mg42(rig, mods):
    """The lying MG 42 has the carried one's drum. It turns about its bipod, and its feed is half a metre behind that: a box on the ground would be swept over,
    or go along over the ground with it."""
    rig.without(OTHERS + ['mgdrum'])
    carried, far = (h.load(os.path.join(mods, 'MG42/Models', name + '.4ds'))['frames'] for name in ('w_mg42FPV', 'w_mg42'))
    gun, case, muzzle, magazine = (next(f for f in carried if f['name'] == n) for n in ('fpv_weapon', 'Cardum', 'Shdum', 'magazine'))
    levels = [magazine['lods'][0], coarser(magazine['lods'][0], DRUM_SECOND)]
    around = []
    for level, material in zip(levels, ('W_MG42DRUM.BMP',) * 2):                                # (the first-person model has it turned half around)
        v = points(level).copy()
        v[:, [0, 2, 3, 5]] *= -1
        around.append((dict(level, vertices=v.astype('<f4').tobytes()), material))
    v = points(around[0][0])[:, :3]
    middle = (v.min(0) + v.max(0)) / 2
    around = [(moved(level, -middle), material) for level, material in around]
    around += [(level, 'W_MG42LOD.BMP') for level in next(f for f in far if f['name'] == 'mag2')['lods'][:2]]
    lods = [moved(level, (0, 0, 0), rig.material(material), metres) for (level, material), metres in zip(around, DRUM_LEVELS)]
    # Where the carried gun's own frames are on this one: the bore's height, and the cases' port along it.
    at = np.array(magazine['pos']) - gun['pos']
    at += (0.0, rig.find('SHDUM00')['pos'][1] - muzzle['pos'][1], rig.find('CARDUM00')['pos'][2] - case['pos'][2])
    rig.show('mgdrum', 'BARREL00_00', at + middle, lods, 'matid12')
    drum(rig, 'mgdrum', '00_00', MG42_FEED, MG42_DRUM, origin=middle)
    rig.without_spare_materials()


DRUM_SECOND = 0.27                           # the second level's share of the drum's triangles
DRUM_LEVELS = (6.0, 15.0, 32.0, 0.0)         # as the gun's


# ---- the belts' files --------------------------------------------------------------------------------------

def belt_file(rig, name, lods, textures, distances=DISTANCES):
    """belt_<name>.4ds beside the gun: `lods` of a round about its middle, each with its texture."""
    used = list(dict.fromkeys(textures))
    materials = [dict(rig.model['materials'][rig.material(t) - 1]) for t in used]
    lods = [dict(l, groups=[dict(g, material=1 + used.index(t)) for g in l['groups']], distance=d * d) for l, t, d in zip(lods, textures, distances)]
    path = os.path.join(os.path.dirname(rig.path), 'belt_%s.4ds' % name)
    h.save(dict(rig.model, materials=materials, frames=[dict(rig.visual, name='round', parent=0, pos=(0.0, 0.0, 0.0), rot=STRAIGHT, scale=(1.0, 1.0, 1.0), params='', lods=lods)]), path)
    print('belt_%s round: %s vertices, %s' % (name, [len(points(l)) for l in lods], ' '.join(used)))


def texture_of(rig, level):
    return rig.model['materials'][level['groups'][0]['material'] - 1]['diffuse_map'].upper()


def simple_belt(rig, name, frame='naboj01', by=(0, 0, 0), third=COARSE):
    """From a round that is a frame of its own. `third`: the third level's share of the second's triangles."""
    lods = [moved(l, by) for l in rig.find(frame)['lods'][:2]]
    texture = texture_of(rig, lods[0])
    if third:
        lods.append(coarser(lods[1], third))
    belt_file(rig, name, lods, [texture] * len(lods), DISTANCES if third else (6.0, 20.0))


def twin_belt(rig):
    """One of those level in the feedway, with its link."""
    lods, textures = [], []
    for l in rig.find('pas10')['lods'][:2]:
        x = [points(l)[np.unique(p), 0].mean() for p in pieces(l, l['groups'][0])]
        at = max((p for p in pieces(l, l['groups'][0])), key=len)
        centre = points(l)[np.unique(at), :3]
        centre = (centre.min(0) + centre.max(0)) / 2
        faces = np.vstack([p for p, c in zip(pieces(l, l['groups'][0]), x) if abs(c - centre[0]) < 0.012])
        lods.append(taken(l, faces, 1, -centre))
        textures.append(texture_of(rig, l))
    belt_file(rig, 'mk17', lods, textures, (6.0, 20.0))


def turned_to(up, ahead):
    """The rotation with y along `up` and z, as far as that leaves it, along `ahead`, as the file has it."""
    y = np.array(up) / np.linalg.norm(up)
    z = np.array(ahead) - y * (np.array(ahead) @ y)
    z /= np.linalg.norm(z)
    x = np.cross(y, z)
    m = np.array((x, y, z)).T
    w = math.sqrt(max(0.0, 1 + m[0, 0] + m[1, 1] + m[2, 2])) / 2
    assert w > 0.1
    x, y, z = (m[2, 1] - m[1, 2]) / (4 * w), (m[0, 2] - m[2, 0]) / (4 * w), (m[1, 0] - m[0, 1]) / (4 * w)
    return (-float(x), -float(y), -float(z), float(w))


# ---- the guns ----------------------------------------------------------------------------------------------

LAFETTE = ['naboj%02d' % i for i in range(1, 8)] + ['ammo07']
OTHERS = ['naboj%02d' % i for i in range(1, 6)] + ['ammo07']
RECEIVER = ((-0.012, 0.022, -0.16), (-0.012, 0.022, 0.06), 0.030)            # below an MG's feed, from the round in the chamber


def about(rig, *capsules):
    """Capsules from the first round of a German gun -> on the gun."""
    at = np.array(rig.find('naboj01')['pos']) * (0, 1, 1)
    return [(at + a, at + b, radius) for a, b, radius in capsules]


def lafette(rig, mods, edge):
    german(rig, mods, LAFETTE, edge, -0.300, 0.0,
           legs=[((-0.050, 0.675, 0.480), (-0.118, 0.545, 0.140), 0.022)],                     # its left strut
           gun=about(rig, ((-0.012, -0.045, -0.10), (-0.012, -0.045, 0.06), 0.030), ((-0.046, -0.115, -0.15), (-0.046, -0.115, 0.06), 0.026)))


def on_bipod(rig, mods, edge, lying):
    gun = about(rig, ((-0.012, -0.045, -0.10), (-0.012, -0.045, 0.06), 0.030))
    if lying:
        # The gun turns about its bipod, half a metre ahead: the box goes along, or the gun would sweep over it. (drum_of_mg42 is the better way.)
        german(rig, mods, OTHERS, edge, -0.125, -float(rig.origin('HORT00')[1]), 'HORT00', gun=gun)
    else:
        german(rig, mods, OTHERS, edge, -0.230, 0.0, gun=gun)


def on_tripod(rig, mods, edge):
    german(rig, mods, OTHERS, edge, -0.230, 0.0, gun=about(rig, ((-0.012, -0.045, -0.10), (-0.012, -0.045, 0.06), 0.030)))


GUNS = {
    'M1919/w_1919Crouch': lambda r, m, j: m1919(r, j, '00', 'BARREL00_00', 'HORT00', (-0.170, 0.405, 0.255), [((-0.049, 0.718, 0.275), (-0.170, 0.453, 0.165), 0.020)]),
    'M1919/w_1919Lie': lambda r, m, j: m1919(r, j, '00', 'BARREL00_00', 'HORT00', (-0.170, 0.0, 0.0860), [((-0.045, 0.118, 0.060), (-0.200, 0.055, -0.180), 0.018)]),
    'M1919/w_1919Stand': lambda r, m, j: m1919(r, j, '00', 'BARREL00_00', 'VERT00', None, ()),
    'M1919/la_Jeepsas': lambda r, m, j: m1919(r, j, '01', 'BARREL01_00', 'VERT01', None, ()),
    'MG42/w_mg42Crouch': lambda r, m, j: lafette(r, m, -0.054),
    'MG42/w_mg42Lie': lambda r, m, j: drum_of_mg42(r, m),
    'MG42/w_mg42Stand': lambda r, m, j: on_bipod(r, m, -0.054, False),
    'MG42/w_mg42MP': lambda r, m, j: on_tripod(r, m, -0.054),
    'MG34_Lafette/w_mg34Crouch': lambda r, m, j: lafette(r, m, -0.040),
    'MG34_Ground/w_mg34Lie': lambda r, m, j: on_bipod(r, m, -0.040, True),
    'MG34_Ground/w_mg34Stand': lambda r, m, j: on_bipod(r, m, -0.040, False),
    'MG34_Ground/w_mg34MP': lambda r, m, j: on_tripod(r, m, -0.040),
    'MG34/w_mg34FPV': lambda r, m, j: drum(r, 'magazine', '00_00', MG34_FEED),
    'MG42/w_mg42FPV': lambda r, m, j: drum(r, 'magazine', '00_00', MG42_FEED, MG42_DRUM),
    'BMW_R75/la_BmwR75M': lambda r, m, j: drum_of_bmw(r),
    'M2HB/w_M2Crouch': lambda r, m, j: m2hb(r, '00'),
    'M2HB/w_M2Lie': lambda r, m, j: m2hb(r, '00'),
    'M2HB/w_M2Stand': lambda r, m, j: m2hb(r, '00'),
    'M2HB/la_jeepM2H': lambda r, m, j: m2hb(r, '03'),
    'M2HB/la_JeepsM2': lambda r, m, j: (m2hb(r, '03'), m1919(r, j, '01', 'BARREL01_00', 'VERT01', None, ())),
    'PT_Boat_Gun/la_BoatGun': lambda r, m, j: twin(r),
    'TKvz37/la_m_Bunkr01': lambda r, m, j: tkvz37(r),
    'TKvz37/la_m_Bunkr02': lambda r, m, j: tkvz37(r),
    'TKvz37/Iron_Sights/la_m_Bunkr01': lambda r, m, j: tkvz37(r),
}
# The model whose rounds each belt's file is made from.
BELTS = {
    'M1919/w_1919Crouch': lambda r: simple_belt(r, 'm1919'),
    'MG42/w_mg42Crouch': lambda r: simple_belt(r, 'mg42', third=None),
    'MG34_Lafette/w_mg34Crouch': lambda r: simple_belt(r, 'mg34', third=None),
    'MG34_Ground/w_mg34Stand': lambda r: simple_belt(r, 'mg34', third=None),
    'M2HB/w_M2Crouch': lambda r: simple_belt(r, 'm2hb', 'm2naboj01', (0.0, 0.0, -0.069)),
    'PT_Boat_Gun/la_BoatGun': twin_belt,
    'TKvz37/la_m_Bunkr02': lambda r: belt_file(r, 'tk37', [tk_round(r, 0), tk_round(r, 1), coarser(tk_round(r, 1), 0.3)],
                                               ['LA_TK37GUN.BMP', 'LA_TK37LODA.BMP', 'LA_TK37LODA.BMP']),
}


def main():
    a = sys.argv[sys.argv.index('--mods') + 1:]
    mods, names = a[0], a[1:] or list(GUNS)
    jeep = JeepBox(mods)
    for name in names:
        folder, model = name.rsplit('/', 1)
        rig = Rig(os.path.join(mods, folder, 'Models', model + '.4ds'))
        if name in BELTS:
            BELTS[name](rig)
        GUNS[name](rig, mods, jeep)
        rig.save()


if __name__ == '__main__':
    main()
