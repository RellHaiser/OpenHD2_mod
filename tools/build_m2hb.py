"""Builds the Browning M2HBs (item 36, which the game has without a model of its own)
(run tools/build_belts.py after it: that adds the moving belt):

    w_M2Lie         on the M3 tripod, its legs almost flat, the gunner lies
    w_M2Crouch      on the M3 with steeper legs
    w_M2Stand       on the M3 with its legs drawn out and spreader bars between them, the gunner stands
    la_jeepM2H      the US Jeep with the gun on the M31 pedestal between the front seats, the gunner on the rear bench
    la_JeepsM2      the SAS Jeep with the same, and our M1919A4 at the front passenger (tools/build_m1919.py)
    c.., DM.., s..  the wreck, the damage model and the shadow of both Jeeps

    blender -b --factory-startup -P tools/build_m2hb.py -- --glb DIR --game MODELS --out DIR [--size N] [--stage ground,jeep] [--maps]

--glb   holds M2HB and M31 (_textured.glb, _BaseColor / _ORM / _Normal .png)
--game  the game's w_1919Crouch.4ds and w_1919Crouch_f00_00.5DS; DMla_ and sla_jeepuvj.4ds; DMla_Jeepsas.4ds and sla_jeepsas.4ds
        (where Patch.dta has one, that: the game loads it); and mods/M1919's la_Jeepsas.4ds, la_Jeepsas_f01_00.5DS and cla_jeepsas.4ds;
        and mods/US_Jeep's la_ and cla_jeepuvj.4ds
--out   gets Models/ and Maps/w_m2hbgun.bmp, w_m2hbmnt.bmp (tripod, pedestal, ammunition box), w_m2hbbelt.bmp, w_m2hblod.bmp (far levels),
        w_m2hbsan.bmp and w_m2hbsal.bmp (the pedestal in the SAS Jeep's sand paint, near and far), w_m2hbbur.bmp and w_m2hbbul.bmp (burnt)
--maps  also writes the textures' normal and specular maps for OpenHD2 (the far levels': the specular map only; the burnt ones: none)

What moves the parts, NN the seat (00 on the ground, 03 in the Jeeps):
    lafeta / m2column   stand still: the tripod; the pedestal
    HORTNN > m2pintle   turns with the gun: the tripod's pintle; the pedestal's fork
    VERTNN > m2box      turns and tilts, does not recoil: the ammunition box on its tray
    BARRELNN_00         the gun; a shot pushes it back a little
    m2naboj01-09, m2pas the belt's rounds up to the box, and those that lie in it
    m2clanek            the empty link that flies out to the right

In the sources +X is ahead, 0 the pin the gun turns about, the bore at y 0.4995. The one M3 tripod of the source is posed for all three heights
(`posed`): its head's rear plate bends, the legs turn about it and are drawn out. So the three share their texture.

The game looks for a sitting gunner's hands (LWS, RWS) in the whole vehicle and takes the first pair it finds: only one of two such gunners can
hold his gun. In la_JeepsM2 that is the M2's. The M1919A4's has no "sits" flag (SEAT8 for SEAT18) and his points are called LWS01 and RWS01: he sits as
a passenger does.
"""
import json
import math
import os
import struct
import sys
import tempfile
import zlib

import bmesh
import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_mg34 as b           # noqa: E402
import build_mg34_ground as g    # noqa: E402
import build_mg34_lafette as l   # noqa: E402
import build_m1919 as m          # noqa: E402
import hd2_4ds as h              # noqa: E402
import hd2_5ds as h5             # noqa: E402

ITEM = 36
PIVOT = (0.0, 0.4625)                        # the pin (source x, y)
SIGHT, EYE = 0.5868, -0.805                  # the line over the front post's tip, the leaf folded, and the first-person eye on it: 30 cm behind the rear sight
MUZZLE = 1.027
GRIP = (-0.617, 0.494, 0.079)                # the middle of the right grip
PALM = (0.010, 0.005)                        # the hands' frames: farther out and higher than the grip's middle
# The real gun drops its cases from its underside, where the gunner never sees them. They are drawn over the gun, so they start where the gunner
# sees the receiver's right edge, below the charging handle, and fly to the right (tools/build_mg34_lafette.py, case_place).
CASES, EJECT = (-0.255, 0.447, 0.098), (1.0, 0.15, 0.35)
RECOIL, FRAMES = 0.008, 7
SHAKE = ((0, 0.0, 0.0), (1, 0.7, 0.2), (2, -0.35, -0.25), (3, 0.14, 0.14), (5, 0.0, 0.0), (FRAMES, 0.0, 0.0))
LIMITS = 'matid12,itemid%d,%s,hs140,vs140'

# ---- the belt: the source's own rounds, from the feedway over the box's edge into it ----
ROUND = (-0.149, 0.562, -0.2675)             # the middle of round_12, which lies level (source)
LOOSE, LYING = 9, 19                         # rounds with a frame of their own; the first of the box's lower layer
EMPTY_LINK = 0.030                           # the link's way out starts this far to the right, inside the receiver
FLIGHT = ((1, 0.045, 0.004, 0), (2, 0.120, -0.006, 80), (3, 0.190, -0.048, 170), (4, 0.245, -0.122, 260), (5, 0.285, -0.232, 330), (6, 0.315, -0.375, 400))
BELT_DISTANCES = (6.0, 20.0)

b.MODEL, b.BORE, b.BORE_END = 'm2hb', 0.4995, 0.0066
b.SIGHT_LINE = b.FRONT_TIP = SIGHT
b.BARREL_SEEN, b.CORE = True, (0.145, 0.25)
b.WORLD_TURNED = {'barrel': 12}
b.PORT, b.EJECT = CASES, EJECT
l.EYE, l.CASES = EYE, CASES

HANDLE_TURN = 125                            # the carrying handle, swung down to the right: upright it stands in the line of the sights
LEAF = (-0.505, 0.5745)                      # the rear sight leaf's hinge
LEFT_OUT = ('elevating_handwheel', 'elevating_screw', 'te_clamp')        # they tie the gun to the tripod: the game turns both stiffly

GROUPS = {
    'gun': None,                             # all that is not named here
    'box': ('ammo_box', 'ammo_tray'), 'pintle': ('pintle', 'trunnion_bolt'),
    'head': ('tripod_head', 'pintle_bushing'), 'rear': ('trail_leg_l', 'trail_leg_r', 'trail_slide_l', 'trail_slide_r', 'traversing_bar'),
    'front': ('front_leg', 'front_slide'), 'strut': ('strut',),
    'column': ('pedestal', 'socket', 'braces', 'travel_lock'), 'fork': ('fork', 'fork_pin'),
}
ORDER = list(GROUPS)
TRIPOD = ('head', 'rear', 'front')
ASIDE = {n: 3.0 * i for i, n in enumerate(ORDER)}    # source z the groups are moved apart by, for what is seen and painted
M31_ASIDE = {'column': 0.0, 'fork': -2.0}            # where they stand in their source
KEEP = {'receiver': 0.82, 'barrel': 0.8, 'barrel_support': 0.35, 'carry_handle': 0.27, 'back_plate': 0.38, 'spade_grips': 0.9, 'feedway': 0.5,
        'charging_handle': 0.45, 'charging_grip': 0.9, 'traverse_yoke': 0.25, 'rear_sight': 0.8, 'rear_sight_leaf': 0.55, 'trunnion_bolt': 0.4, 'pintle': 0.7,
        'ammo_box': 0.5, 'ammo_tray': 0.8, 'tripod_head': 0.6, 'trail_leg_l': 0.42, 'trail_leg_r': 0.42, 'trail_slide_l': 0.45, 'trail_slide_r': 0.45,
        'front_leg': 0.5, 'front_slide': 0.5, 'traversing_bar': 0.5, 'socket': 0.55, 'travel_lock': 0.5, 'pedestal': 0.8, 'fork_pin': 0.4, 'fork': 0.8}
TEXELS = {'box': 1.25, 'pintle': 1.2, 'rear': 0.75, 'strut': 0.4, 'column': 0.75, 'fork': 1.2}
SECOND = {'gun': 0.32, 'box': 0.45, 'pintle': 0.4}
SECOND_MOUNT = 0.38
# The far levels: triangles by group (of the legs: the sides of a rod), voxel, texture scale, and what becomes the outline of a solid.
FAR = (({'gun': 560, 'box': 60, 'pintle': 40, 'head': 60, 'rear': 6, 'front': 6, 'strut': 4, 'column': 8, 'fork': 60}, 0.0055, 0.6, ('box', 'head', 'pintle')),
       ({'gun': 200, 'box': 12, 'pintle': 12, 'head': 20, 'rear': 4, 'front': 4, 'strut': 3, 'column': 5, 'fork': 16}, 0.0085, 0.35, ('box', 'head', 'pintle', 'fork')))
TEXTURES = {'gun': (2048, 0.150), 'mnt': (2048, 0.190)}
WEAR = 0.45
WRECK_DISTANCES = (12.0, 32.0, 0.0)
SPRAYED = ('column', 'fork')                 # what has the SAS Jeep's sand paint (tools/build_m1919.py, sand)

# ---- the tripod's joints, as the source stands (source x, y; the legs' feet: x, z) ----
BEND = (-0.070, 0.400)                       # where the head's rear plate bends
REAR_TOP, REAR_FOOT = (-0.095, 0.387, 0.030), (-0.985, 0.058, 0.500)
HUB, FRONT_FOOT = (0.0925, 0.373, 0.0), (0.350, 0.058, 0.0)
SOLE = 0.056                                 # the plates' undersides; the spades below them go into the ground
REAR_CUTS, FRONT_CUTS = (0.42, 0.62, 0.92), (0.115, 0.185, 0.315)        # metres along a leg: its plain tube, the inner tube's, the foot


class Ground:
    """`pin`: its height and how far ahead of the origin; `rear`, `front`: metres the legs are drawn out by; `lift`: how far the pintle
    stands out of the tripod's head, so that the receiver clears its rear plate when the muzzle goes up; `struts`: spreader bars between the legs."""

    def __init__(self, model, seat, seat_params, pin, limits, camera, rear, front, lift=0.020, struts=False):
        self.model, self.seat, self.seat_params, self.pin, self.limits = model, seat, seat_params, pin, limits
        self.camera, self.rear, self.front, self.lift, self.struts = camera, rear, front, lift, struts


# The seats, the limits and where the grips are: the earlier M2 mod's, whose grips were fitted to the gunners' poses (the MG 42s').
GUNS = (
    Ground('Crouch', -0.635, 'SEAT38,name7101', (0.7235, 0.567), 'up24,down32,left45,right45', ((0.0, 1.305, -2.682), (-0.004, 0.0, 0.0, 0.99999)), -0.10, 0.30),
    Ground('Lie', -1.205, 'SEAT68,name7101', (0.2085, 0.397), 'up7,down12,left45,right45', ((0.0, 1.257, -3.441), (-0.017, 0.0, 0.0, 0.99986)), 0.0, 0.0, 0.042),
    Ground('Stand', -0.962, 'SEAT28,name7101', (1.3835, 0.490), 'up18,down6,left35,right35', ((0.0, 1.792, -3.288), (0.0, 0.0, 0.0, 1.0)), 0.58, 0.97, struts=True),
)

# ---- the Jeeps ----
SEAT, PASSENGER = 3, 2                       # the gunner, on the middle of the rear bench; who sat there moves to the bench's right end
JEEP_PIN = (0.0, 1.523, -0.429)              # over the transmission tunnel's top (y 0.424), between the front seats' backs
SEAT_AT, SEAT_PARAMS = (0.0, 0.770, -1.255), 'SEAT18,name7101'
PASSENGER_AT, PASSENGER_YAW = (0.490, 0.770, -1.290), 6.0
JEEP_LIMITS = 'up13,down5,left25,right25'    # what the seated gunner reaches, and what clears the driver's helmet
JEEP_CAMERA = (0.0, 2.105, -3.481)
DROOP = 8.0                                  # the wreck's gun; from its lowest aim it still clears the windscreen


class Jeep:
    def __init__(self, model, base, sas):
        self.model, self.base, self.sas = model, base, sas


JEEPS = (Jeep('la_jeepM2H', 'la_jeepuvj', False), Jeep('la_JeepsM2', 'la_Jeepsas', True))


# ---- the sources -------------------------------------------------------------------------------------------

def turn(x, y, pivot, degrees):
    """Points (arrays) turned about `pivot` in the source's x-y plane; positive lifts what is ahead."""
    c, s = math.cos(math.radians(degrees)), math.sin(math.radians(degrees))
    dx, dy = x - pivot[0], y - pivot[1]
    return pivot[0] + c * dx - s * dy, pivot[1] + s * dx + c * dy


def points(o):
    co = np.empty(3 * len(o.data.vertices), 'f4')
    o.data.vertices.foreach_get('co', co)
    return co.reshape(-1, 3).astype(float)


def set_points(o, p):
    o.data.vertices.foreach_set('co', p.astype('f4').ravel())
    o.data.update()


def load(a):
    """The parts of each group, {group: {part: object}}, each group moved aside; and the belt's sources with its rounds' places."""
    source = b.load_source(a, 'M2HB')
    m31 = b.load_source(a, 'M31')
    belt = [source.pop(n) for n in [k for k in source if k.startswith(('round_', 'link_'))]]
    for n in LEFT_OUT:
        bpy.data.objects.remove(source.pop(n))
    o = source['carry_handle']
    p = points(o)
    y, z = turn(p[:, 1], p[:, 2], (0.0, b.BORE), HANDLE_TURN)            # (Blender's y is to the gun's left: this way is down to the right)
    p[:, 1], p[:, 2] = -y, z
    p[:, 1] *= -1
    set_points(o, p)
    o = source['rear_sight_leaf']
    p = points(o)
    p[:, 0], p[:, 2] = turn(p[:, 0], p[:, 2], LEAF, -90)
    set_points(o, p)
    strut = b.duplicate(source['traversing_bar'])                        # the plain middle of the bar, for the spreaders
    strut.name = 'strut'
    source['strut'] = strut
    source.update(m31)
    groups = {}
    for n, parts in GROUPS.items():
        if parts:
            groups[n] = {q: source.pop(q) for q in parts}
    groups['gun'] = source
    for n, parts in groups.items():
        for o in parts.values():
            p = points(o)
            p[:, 1] -= ASIDE[n] - M31_ASIDE.get(n, 0.0)
            set_points(o, p)
    return groups, belt


def belt_places(belt):
    """[(source z, y, turn in degrees)] of the source's rounds, from the feedway on."""
    rounds = {int(o.name.split('_')[1].split('.')[0]): points(o) for o in belt if o.name.startswith('round_')}
    level = rounds[12]
    far = max(range(len(level)), key=lambda i: abs(level[i, 1] - level[0, 1]) + abs(level[i, 2] - level[0, 2]))
    places = []
    for i in sorted(rounds):
        p = rounds[i]
        v, w = level[far, 1:] - level[0, 1:], p[far, 1:] - p[0, 1:]
        t = math.atan2(v[0] * w[1] - v[1] * w[0], v @ w)
        c, s = math.cos(t), math.sin(t)
        dy, dz = level[0, 1] + ROUND[2], level[0, 2] - ROUND[1]          # (from the round's middle to its first vertex)
        places.append((-(p[0, 1] - (c * dy - s * dz)), p[0, 2] - (s * dy + c * dz), math.degrees(t)))
    return places


def visible(a, groups):
    """b.visible_faces, kept in the temporary folder as long as the sources are the same."""
    crc = zlib.crc32(repr((HANDLE_TURN, LEAF, LEFT_OUT, GROUPS)).encode())
    for n in ('M2HB', 'M31'):
        with open(os.path.join(a.glb, n + '_textured.glb'), 'rb') as f:
            crc = zlib.crc32(f.read(), crc)
    path = os.path.join(tempfile.gettempdir(), 'm2hb_seen_%08x.json' % crc)
    if os.path.exists(path):
        with open(path) as f:
            return {n: set(v) for n, v in json.load(f).items()}
    seen = {}
    for parts in groups.values():
        seen.update(b.visible_faces(list(parts.values()), 40))
    with open(path, 'w') as f:
        json.dump({n: sorted(v) for n, v in seen.items()}, f)
    return seen


# ---- levels ------------------------------------------------------------------------------------------------

def far_legs(group, parts, sides, name):
    """A leg (or the pedestal) from far away: plain rods, and cones for the feet. Simplifying tears thin tubes to pieces."""
    made = []
    clouds = {n: points(o) + (0.0, ASIDE[group], 0.0) for n, o in parts.items()}

    def rod(p, n, reach=0.0):
        made.append(m.rod(p, n, name + str(len(made)), reach))

    def inner_tube(top, end, start, side, radius):
        """From `start` metres along the leg into its foot: the source's inner tubes have too few points for a rod about them."""
        a, e = (np.array((v[0], -side * v[2], v[1])) for v in (top, end))
        d = (e - a) / np.linalg.norm(e - a)
        u = np.cross(d, (0.0, 0.0, 1.0))
        u /= np.linalg.norm(u)
        w = np.cross(d, u)
        ring = [radius * (math.cos(k * math.pi / 8) * u + math.sin(k * math.pi / 8) * w) for k in range(16)]
        rod(np.array([c + q for c in (a + start * d, e) for q in ring]), sides)

    def foot(p, n):
        me = bpy.data.meshes.new(name)
        me.from_pydata([tuple(v) for v in p], [], [])
        made.append(b.hull([bpy.data.objects.new(name, me)], 3 * n, name + str(len(made))))

    if group == 'rear':
        for s in 'lr':
            top, slide = clouds['trail_leg_' + s], clouds['trail_slide_' + s]
            rod(top, sides, 0.02)
            inner_tube(REAR_TOP, REAR_FOOT, 0.70, 1 if top[:, 1].mean() < 0 else -1, 0.014)
            foot(slide[(slide[:, 0] < -0.92) & (slide[:, 2] > SOLE - 0.01)], sides)
        rod(clouds['traversing_bar'], 4)
    elif group == 'front':
        leg, slide = clouds['front_leg'], clouds['front_slide']
        rod(leg[np.abs(leg[:, 1]) < 0.024], sides, 0.02)
        plate = (slide[:, 2] < 0.10)
        inner_tube(HUB, FRONT_FOOT, 0.20, 1, 0.014)
        foot(slide[plate & (slide[:, 2] > SOLE - 0.01)], sides)
    elif group == 'strut':
        rod(clouds['strut'], sides)
    else:
        tube = clouds['pedestal']
        rod(tube[(tube[:, 2] > PIVOT[1] - 0.95)], sides, 0.08)
        rod(tube[(tube[:, 2] < PIVOT[1] - 0.95) & (np.hypot(tube[:, 0], tube[:, 1]) < 0.04)], sides)
        foot(tube[tube[:, 2] < PIVOT[1] - 1.075], 4)
        if sides > 5:
            q = clouds['braces']
            for part in (q[:, 0] < -0.045, (q[:, 0] > 0.03) & (q[:, 1] > 0.012), (q[:, 0] > 0.03) & (q[:, 1] < -0.012)):
                rod(q[part & (q[:, 2] < PIVOT[1] - 0.70)], 4)
    o = b.join(made, name)
    p = points(o)
    p[:, 1] -= ASIDE[group]
    set_points(o, p)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(o.data)
    bm.free()
    return o


def make_levels(a, groups):
    """All levels of every group as the source stands, {group: [object of each level]}, and the four textures."""
    everything = [o for parts in groups.values() for o in parts.values()]
    seen = visible(a, groups)
    levels = {}
    for kind, members in (('gun', ('gun',)), ('mnt', ORDER[1:])):
        near = []
        for n in members:
            o = b.join([b.reduced(o, seen[o.name], KEEP.get(p, 1.0)) for p, o in groups[n].items()], n + '_0')
            near.append(g.tag(o, ORDER.index(n), TEXELS.get(n, 1.0)))
        name = 'w_%s%s' % (b.MODEL, kind)
        o = b.join(near, name)
        b.shade(o, 45)
        b.unwrap(o, 0.002, angle=76)
        sources = [s for n in members for s in groups[n].values()]
        size, mean = TEXTURES[kind]
        px = b.texture(a, o, b.bake(o, sources, a.size or size, 0.0020, 0.0055), sources, mean, name, nicks=0.3, wear=WEAR)
        if kind == 'gun':
            b.save_bmp(m.burnt(px, 2), os.path.join(a.out, 'Maps', 'w_%sbur.bmp' % b.MODEL))
        for n in members:
            first = l.part_of(o, ORDER.index(n))
            second = b.duplicate(first)
            b.decimate(second, SECOND.get(n, SECOND_MOUNT))
            b.shade(second, 65)
            levels[n] = [first, second]
        if kind == 'mnt':
            m.save_sand(a, px, [o for n in SPRAYED for o in levels[n]], 'san')

    solid = b.solids(groups['gun'])
    shapes = {n: list(parts.values()) for n, parts in groups.items()}
    small = ('barrel', 'carry_handle', 'bolt', 'bolt_release', 'trigger', 'rear_sight_leaf', 'traverse_yoke')
    shapes['gun'] = [solid.get(n, o) for n, o in groups['gun'].items() if n not in small] + [solid['barrel']]
    shapes['box'] = [groups['box']['ammo_box']]
    far, order = [], []
    for i, (targets, voxel, texels, hulls) in enumerate(FAR):
        for n, amount in targets.items():
            name = '%s_%d' % (n, i + 2)
            o = far_legs(n, groups[n], amount, name) if n in ('rear', 'front', 'strut', 'column') else b.hull(shapes[n], amount, name) if n in hulls else \
                b.blocky(shapes[n], voxel, amount, name)
            b.shade(o, 60)
            far.append(g.tag(o, len(order), texels * (0.5 if n in ('rear', 'front', 'strut', 'column') else 1.0)))
            order.append((i, n))
    both = b.join(far, 'far')
    b.unwrap(both, 0.004)
    sources = everything + [b.black_core()]
    px = b.texture(a, both, b.bake(both, sources, 2 * (a.size or 512), 0.020, 0.050), sources, 0.185, 'w_%slod' % b.MODEL, halved=True)
    b.save_bmp(m.burnt(px, 1), os.path.join(a.out, 'Maps', 'w_%sbul.bmp' % b.MODEL))
    for k, (i, n) in enumerate(order):
        levels[n].append(l.part_of(both, k))
    m.save_sand(a, px, [o for n in SPRAYED for o in levels[n][2:]], 'sal', whole=True)      # (else the lock's dark steel is all over the pedestal)
    return levels


def build_belt(a, belt):
    """A round in its link near, far and as the box's lower layer has it, and a link alone, each about the round's middle; one texture."""
    parts = [next(o for o in belt if o.name.split('.')[0] == n) for n in ('round_12', 'link_12', 'link_14')]
    for o, step in zip(parts, (0.0, 0.0, 2 * 0.0245)):
        p = points(o) + (-ROUND[0], ROUND[2] + step, -ROUND[1])
        if step:
            p[:, 0] -= 0.12                              # beside the round, to be painted by itself
        set_points(o, p)
    seen = b.visible_faces(parts, 40)
    round_ = b.join([b.reduced(o, seen[o.name], s) for o, s in zip(parts[:2], (0.27, 0.20))], 'round')
    link = b.reduced(parts[2], seen[parts[2].name], 0.30)
    o = b.join([g.tag(round_, 0, 1.0), g.tag(link, 1, 0.6)], 'belt')
    b.shade(o, 62)
    b.unwrap(o, 0.008, angle=80)
    name = 'w_%sbelt' % b.MODEL
    b.texture(a, o, b.bake(o, parts, a.size or 512, 0.0010, 0.0030), parts, 0.34, name, shade=0.6, nicks=0.3)
    near = l.part_of(o, 0)
    far = b.duplicate(near)
    b.decimate(far, 0.45)
    b.shade(far, 89)
    low = b.duplicate(far)
    b.decimate(low, 0.40)
    b.shade(low, 89)
    link = l.part_of(o, 1)
    p = points(link)
    p[:, 0] += 0.12
    set_points(link, p)
    b.decimate(link, 0.6)
    b.shade(link, 60)
    return near, far, low, link


# ---- the tripod's poses ------------------------------------------------------------------------------------

def drawn_out(p, top, foot, cuts, metres):
    """Points of a leg that runs from `top` to `foot` (x, y, side), drawn out by `metres`: its plain tube and the inner one are stretched."""
    axis = np.subtract(foot, top)
    axis = axis / np.linalg.norm(axis)
    along = (p - top) @ axis
    start, inner, end = cuts
    share = np.interp(along, (start, inner, end), (0.0, 0.62, 1.0))
    return p + (metres * share)[:, None] * axis


def solve(f, low, high):
    """The angle between them at which f is 0."""
    for _ in range(50):
        mid = (low + high) / 2
        if (f(mid) > 0) == (f(high) > 0):
            high = mid
        else:
            low = mid
    return mid


def leg_angles(gun):
    """Degrees the rear legs and the front leg turn by, so that their feet stand on the ground."""
    ground = PIVOT[1] + gun.lift - gun.pin[0] + (0.058 - SOLE)
    out = {}
    for name, pivot, top, foot, metres, span in (('rear', BEND, REAR_TOP, REAR_FOOT, gun.rear, (-30, 65)), ('front', HUB[:2], HUB, FRONT_FOOT, gun.front, (-60, 60))):
        axis = np.subtract(foot, top)
        end = np.add(foot, metres * axis / np.linalg.norm(axis))
        out[name] = solve(lambda t: turn(end[0], end[1], pivot, t)[1] - ground, *span)
    return out


def posed(levels, group, gun):
    """Copies of the group's levels, standing as this gun's tripod does."""
    angle = leg_angles(gun)
    made = []
    for o in levels[group]:
        o = b.duplicate(o)
        p = points(o)
        q = np.stack([p[:, 0], p[:, 2], -(p[:, 1] + ASIDE[group])], 1)   # source x, y, z
        if group == 'head':
            t = np.clip((BEND[0] - q[:, 0]) / 0.012, 0, 1) * angle['rear']
            x, y = turn(q[:, 0], q[:, 1], BEND, 0)
            c, s = np.cos(np.radians(t)), np.sin(np.radians(t))
            dx, dy = x - BEND[0], y - BEND[1]
            q[:, 0], q[:, 1] = BEND[0] + c * dx - s * dy, BEND[1] + s * dx + c * dy
        elif group in ('rear', 'front'):
            t = angle[group]
            for side in ((1, -1) if group == 'rear' else (0,)):
                mine = (q[:, 2] * side > 0) if side else np.ones(len(q), bool)
                if group == 'rear':
                    bar = (q[:, 0] > -0.372) & (q[:, 0] < -0.332) & (np.abs(q[:, 2]) < 0.105)
                    top, foot, cuts = REAR_TOP[:2] + (side * REAR_TOP[2],), REAR_FOOT[:2] + (side * REAR_FOOT[2],), REAR_CUTS
                    mine &= ~bar
                    sole = q[:, 0] < -0.935
                    metres = gun.rear
                else:
                    top, foot, cuts, metres = HUB, FRONT_FOOT, FRONT_CUTS, gun.front
                    sole = (q[:, 1] < 0.075) & (q[:, 0] > 0.29)
                flat = mine & sole                       # the foot stays level, the leg turns
                q[flat, 0], q[flat, 1] = turn(q[flat, 0], q[flat, 1], foot[:2], -t)
                axis = np.subtract(foot, top)
                axis = axis / np.linalg.norm(axis)
                moved = drawn_out(q[mine], top, foot, cuts, metres)
                moved[sole[mine]] = q[flat] + metres * axis
                q[mine] = moved
            q[:, 0], q[:, 1] = turn(q[:, 0], q[:, 1], BEND if group == 'rear' else HUB[:2], t)
        p = np.stack([q[:, 0], -q[:, 2] - ASIDE[group], q[:, 1] - gun.lift], 1)
        set_points(o, p)
        b.shade(o, 60)
        made.append(o)
    return made


def struts(levels, gun):
    """Three spreader bars between the drawn-out legs."""
    angle = leg_angles(gun)
    ends = []
    for side in (1, -1):
        top, foot = np.array(REAR_TOP[:2] + (side * REAR_TOP[2],)), np.array(REAR_FOOT[:2] + (side * REAR_FOOT[2],))
        axis = (foot - top) / np.linalg.norm(foot - top)
        q = top + 0.86 * axis
        ends.append(np.array([*turn(q[0], q[1], BEND, angle['rear']), q[2]]))
    axis = np.subtract(FRONT_FOOT, HUB) / np.linalg.norm(np.subtract(FRONT_FOOT, HUB))
    q = np.array(HUB) + 0.72 * axis
    ends.append(np.array([*turn(q[0], q[1], HUB[:2], angle['front']), 0.0]))
    made = []
    for o in levels['strut']:
        copies = []
        for start, end in ((ends[0], ends[1]), (ends[0], ends[2]), (ends[1], ends[2])):
            c = b.duplicate(o)
            p = points(c)
            p[:, 1] += ASIDE['strut']
            mid = (p.min(0) + p.max(0)) / 2
            half = (p[:, 1].max() - p[:, 1].min()) / 2
            along = np.clip((p[:, 1] - mid[1]) / half, -1, 1)
            d = end - start
            length = np.linalg.norm(d)
            d = d / length
            up = np.array((0.0, 1.0, 0.0)) - d * d[1]
            up /= np.linalg.norm(up)
            across = np.cross(d, up)
            q = (start + end) / 2 + (along * length / 2)[:, None] * d + 0.75 * ((p[:, 2] - mid[2])[:, None] * up + (p[:, 0] - mid[0])[:, None] * across)
            set_points(c, np.stack([q[:, 0], -q[:, 2] - ASIDE['strut'], q[:, 1] - gun.lift], 1))
            bm = bmesh.new()
            bm.from_mesh(c.data)
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
            bm.to_mesh(c.data)
            bm.free()
            copies.append(c)
        c = b.join(copies, 'struts')
        b.shade(c, 60)
        made.append(c)
    return made


# ---- the models --------------------------------------------------------------------------------------------

class Place:
    """The gun in a model: the pin at (side, height, ahead), and the materials' numbers."""

    def __init__(self, levels, pin, materials, sprayed=None):
        self.levels, self.pin, self.sprayed = levels, pin, sprayed       # `sprayed`: the materials of the parts in sand paint, near and far
        self.up, self.ahead = pin[1] - PIVOT[1], pin[2] - PIVOT[0]
        self.materials = dict(zip(('gun', 'mnt', 'belt', 'far'), materials))

    def lods(self, groups, frame, distances=l.DISTANCES, skip=0, place=None):
        """The levels of `groups` in the space of a frame at `frame` (in the model). `place`: another way there."""
        made = []
        for i in range(max(len(self.levels[n]) for n in groups) - skip):
            parts = []
            for n in groups:
                if i + skip < len(self.levels[n]):
                    material = self.materials['far' if i + skip > 1 else 'gun' if n == 'gun' else 'mnt']
                    if self.sprayed and n in SPRAYED:
                        material = self.sprayed[i + skip > 1]
                    origin = (frame[0] - self.pin[0] + ASIDE[n], frame[1], frame[2])
                    to = b.placer(self.up, self.ahead, origin)
                    parts.append(b.level(self.levels[n][i + skip], (lambda *v, n=n, to=to: place(to(*v), len(v) > 3)) if place else to, material, distances[i]))
            made.append(m.merged(parts))
        return made

    def on_gun(self, x, y, z, direction=False):
        """A source point in the space of the gun's frame, which is at the pin."""
        return (z, y, x) if direction else (z, y - PIVOT[1], x - PIVOT[0])


def round_pose(place):
    z, y, t = place
    a = math.radians(t) / 2
    return (z, y - PIVOT[1], ROUND[0] - PIVOT[0]), (0.0, 0.0, math.sin(a), math.cos(a))


def gun_frames(place, old, like, parent, still, number, belt, places, names):
    """What moves with the gun: muzzle, cases, eye, camera, hands, belt. `old`: the donor's frames; `like`: a visual of it; `parent`: BARREL's number, `still`: VERT's, for the
    belt, which does not recoil: it would come through the box's side."""
    near, far, low, link = belt
    frames = []

    def dummy(name, pos, rot=(0.0, 0.0, 0.0, 1.0), like_name='SHDUM00'):
        frames.append(dict(old[like_name], name=name, parent=parent, pos=tuple(pos), rot=tuple(rot)))

    dummy('SHDUM' + number, place.on_gun(MUZZLE, b.BORE, 0))
    dummy('CARDUM' + number, place.on_gun(*l.case_place()), b.eject_rotation())
    dummy(names['eye'], place.on_gun(EYE, SIGHT, 0), like_name='cameraFPV')
    dummy(names['camera'], l.minus(names['camera_at'][0], place.pin), names['camera_at'][1], 'CAMERA3RD')
    x, y, z = GRIP
    for name, side in (('LWS', -1), ('RWS', 1)):                         # the palms on the grips, thumbs up
        dummy(name, place.on_gun(x, y + PALM[1], side * (z + PALM[0])), (0.5, 0.5 * side, 0.5 * side, 0.5), name)
    material = place.materials['belt']
    to = b.placer(0, 0)
    rounds = [b.level(o, to, material, d) for o, d in zip((near, far), BELT_DISTANCES)]
    for i in range(LOOSE):
        pos, rot = round_pose(places[i])
        frames.append(dict(l.visual(like, 'm2naboj%02d' % (i + 1), still, pos, rounds), rot=rot))
    # The belt lying in the box: its upper layer moves on; of the lower one little is seen.
    first = round_pose(places[LOOSE])[0]

    def lying(o, numbers):
        copies = []
        for i in numbers:
            c = b.duplicate(o)
            pos = round_pose(places[i])[0]
            set_points(c, points(c) + (0.0, -(pos[0] - first[0]), pos[1] - first[1]))
            copies.append(c)
        c = b.join(copies, 'lying')
        b.shade(c, 70)
        return c

    upper = range(LOOSE + 1, LYING)
    frames.append(l.visual(like, 'm2pas', still, first,
                           [m.merged([b.level(lying(far, upper), to, material, BELT_DISTANCES[0]), b.level(lying(low, range(LYING, len(places))), to, material, BELT_DISTANCES[0])]),
                            b.level(lying(far, upper), to, material, BELT_DISTANCES[1])]))
    frames.append(l.visual(like, 'm2clanek', parent, place.on_gun(ROUND[0], places[0][1], EMPTY_LINK), [b.level(link, to, material, 12.0)]))
    return frames


def new_materials(rig, donor, burnt_ones=False):
    """Adds the new textures' materials, on the donor's gun material. Their numbers."""
    like = next(x for x in donor['materials'] if x['diffuse_map'].upper() == 'W_1919FPV.BMP')
    names = ('bur', 'bul') if burnt_ones else ('gun', 'mnt', 'belt', 'lod')
    first = len(rig['materials']) + 1
    rig['materials'] += [b.textured(like, 'w_%s%s.bmp' % (b.MODEL, n)) for n in names]
    if burnt_ones:
        return first, first + 1, first + 1, first + 1
    return tuple(range(first, first + 4))


def donor_frames(a):
    donor = h.load(os.path.join(a.game, 'w_1919Crouch.4ds'))
    return donor, {f['name']: f for f in donor['frames']}


def build_ground(a, gun, levels, belt, places):
    rig, old = donor_frames(a)
    rig['materials'], donor = [], h.load(os.path.join(a.game, 'w_1919Crouch.4ds'))
    mine = dict(levels)
    for n in TRIPOD:
        mine[n] = posed(levels, n, gun)
    legs = TRIPOD
    if gun.struts:
        mine['strut'] = struts(levels, gun)
        legs += ('strut',)
    place = Place(mine, (0.0, *gun.pin), new_materials(rig, donor))
    like = old['BARREL00_00']
    seat = dict(old['SEAT00'], pos=(0.0, 0.0, gun.seat), params=gun.seat_params)
    frames = [dict(l.visual(like, 'lafeta', 0, (0, 0, 0), place.lods(legs, (0, 0, 0))), params=old['lafeta']['params']),
              seat,
              dict(old['HORT00'], parent=2, pos=l.minus(place.pin, seat['pos'])),
              l.visual(like, 'm2pintle', 3, (0, 0, 0), place.lods(('pintle',), place.pin)),
              dict(old['VERT00'], parent=3, pos=(0.0, 0.0, 0.0)),
              l.visual(like, 'm2box', 5, (0, 0, 0), place.lods(('box',), place.pin)),
              dict(l.visual(like, 'BARREL00_00', 5, (0, 0, 0), place.lods(('gun',), place.pin)), params=LIMITS % (ITEM, gun.limits))]
    frames += gun_frames(place, old, like, len(frames), 5, '00', belt, places, {'eye': 'cameraFPV', 'camera': 'CAMERA3RD', 'camera_at': gun.camera})
    if gun.model == 'Lie':
        # A soldier who lies can turn only over a low gun: the game's box about it leaves the gun and its ammunition out (docs/Weapon_Pipeline.md).
        for f in frames:
            if f.get('lods') and f['name'] != 'lafeta':
                f['rflags'] |= h.VISUAL_NOT_IN_BOX
    rig['frames'] = frames
    name = 'w_M2' + gun.model
    h.save(rig, os.path.join(a.out, 'Models', name + '.4ds'))
    print('%s: legs turned by %s degrees' % (name, {k: round(v, 1) for k, v in leg_angles(gun).items()}))
    m.totals(name, frames)
    build_shot(a, name + '_f00_00.5DS', {f['name']: f for f in frames}, places, 'BARREL00_00', 'cameraFPV')


def turned_about_x(degrees):
    c, s = math.cos(math.radians(degrees)), math.sin(math.radians(degrees))
    return lambda p, direction=False: (p[0], c * p[1] - s * p[2], s * p[1] + c * p[2])


def build_jeep(a, jeep, levels, belt, places):
    """The Jeep's own frames keep their numbers and meshes; only two of its seats change, and the mount and the gun come last."""
    rig = h.load(os.path.join(a.game, jeep.base + '.4ds'))
    donor, old = donor_frames(a)
    frames = rig['frames']
    number = {f['name']: i for i, f in enumerate(frames, 1)}
    live = {f['name']: f for f in frames}
    body = m.world(frames, number['BODY'])
    seat, passenger = live['SEAT%02d' % SEAT], live['SEAT%02d' % PASSENGER]
    assert seat['parent'] == passenger['parent'] == number['BODY']
    seat.update(pos=l.minus(SEAT_AT, body), rot=(0.0, 0.0, 0.0, 1.0), params=SEAT_PARAMS)
    t = math.radians(PASSENGER_YAW) / 2
    passenger.update(pos=l.minus(PASSENGER_AT, body), rot=(0.0, math.sin(t), 0.0, math.cos(t)))
    if jeep.sas:
        assert live['SEAT01']['params'].startswith('SEAT18,')
        live['SEAT01']['params'] = live['SEAT01']['params'].replace('SEAT18,', 'SEAT8,')
        for n in ('LWS', 'RWS'):                                         # the only pair of these names must be the M2's
            live[n]['name'] = n + '01'
    place = Place(levels, JEEP_PIN, new_materials(rig, donor))
    if jeep.sas:
        place.sprayed = [len(rig['materials']) + 1, len(rig['materials']) + 2]
        rig['materials'] += [dict(rig['materials'][-1], diffuse_map='W_%s%s.BMP' % (b.MODEL.upper(), n)) for n in ('SAN', 'SAL')]
    like = old['BARREL00_00']
    nn = '%02d' % SEAT
    first = len(frames)
    frames += [l.visual(like, 'm2column', number['BODY'], l.minus(JEEP_PIN, body), place.lods(('column',), place.pin)),
               dict(old['HORT00'], name='HORT' + nn, parent=number['SEAT' + nn], pos=l.minus(JEEP_PIN, SEAT_AT)),
               l.visual(like, 'm2pintle', first + 2, (0, 0, 0), place.lods(('fork',), place.pin)),
               dict(old['VERT00'], name='VERT' + nn, parent=first + 2, pos=(0.0, 0.0, 0.0)),
               l.visual(like, 'm2box', first + 4, (0, 0, 0), place.lods(('box',), place.pin)),
               dict(l.visual(like, 'BARREL%s_00' % nn, first + 4, (0, 0, 0), place.lods(('gun',), place.pin)), params=LIMITS % (ITEM, JEEP_LIMITS))]
    for k in (0, 2, 4):
        frames[first + k]['params'] = 'matid12'
    # The camera's names are for this seat alone: the game looks below the seat, the shot's animation in the whole model.
    names = {'eye': 'cameraFPVM2', 'camera': 'CAMERA3RDM2', 'camera_at': (JEEP_CAMERA, (0.0, 0.0, 0.0, 1.0))}
    frames += gun_frames(place, old, like, len(frames), first + 4, nn, belt, places, names)
    all_names = [f['name'].lower() for f in frames]
    twice = sorted({n for n in all_names if all_names.count(n) > 1})
    assert not twice, twice
    h.save(rig, os.path.join(a.out, 'Models', jeep.model + '.4ds'))
    m.totals(jeep.model, frames[first:])
    build_shot(a, '%s_f%s_00.5DS' % (jeep.model, nn), {f['name']: f for f in frames[first:]}, places, 'BARREL%s_00' % nn, 'cameraFPVM2')
    if jeep.sas:
        with open(os.path.join(a.game, jeep.base + '_f01_00.5DS'), 'rb') as f, open(os.path.join(a.out, 'Models', jeep.model + '_f01_00.5DS'), 'wb') as o:
            o.write(f.read())
    build_wreck(a, jeep, levels, donor, like)
    build_damage(a, jeep)
    build_shadow(a, jeep)


def in_folder(folder, name):
    """The file whatever its letters' case is."""
    return os.path.join(folder, next(n for n in os.listdir(folder) if n.lower() == name.lower()))


def build_wreck(a, jeep, levels, donor, like):
    """The burnt gun, its muzzle down. The game takes only the meshes, by their names in the Jeep, and puts them on the Jeep's own frames: HORT and VERT as the gunner
    left them. A part without a burnt mesh would look new."""
    rig = h.load(in_folder(a.game, 'c%s.4ds' % jeep.base))
    place = Place(levels, JEEP_PIN, new_materials(rig, donor, True))
    first = len(rig['frames'])
    droop = turned_about_x(DROOP)
    parts = (('m2column', 'column', None), ('m2pintle', 'fork', None), ('m2box', 'box', droop), ('BARREL%02d_00' % SEAT, 'gun', droop))
    rig['frames'] += [dict(l.visual(like, name, 0, JEEP_PIN, place.lods((group,), place.pin, WRECK_DISTANCES, 1, way)), params='matid12') for name, group, way in parts]
    rig['frames'] += [m.burnt_away(like, name, place.materials['belt']) for name in ['m2naboj%02d' % (i + 1) for i in range(LOOSE)] + ['m2pas', 'm2clanek']]
    h.save(rig, os.path.join(a.out, 'Models', 'c%s.4ds' % jeep.model))
    m.totals('c' + jeep.model, rig['frames'][first:])


def matrix(q):
    """Rows: where the frame's axes point. The files keep the inverse of the usual quaternion's turn."""
    x, y, z, w = q
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y + w * z), 2 * (x * z - w * y)], [2 * (x * y - w * z), 1 - 2 * (x * x + z * z), 2 * (y * z + w * x)],
                     [2 * (x * z + w * y), 2 * (y * z - w * x), 1 - 2 * (x * x + y * y)]])


def build_damage(a, jeep):
    """The boxes in which a shot hits the crew: the gunner's and the bench passenger's follow them."""
    rig = h.load(in_folder(a.game, 'DM%s.4ds' % jeep.base))
    frames = rig['frames']
    wanted = {SEAT: ((-0.25, SEAT_AT[2] - 0.30), (0.25, SEAT_AT[2] + 0.45)), PASSENGER: ((0.255, PASSENGER_AT[2] - 0.26), (0.76, PASSENGER_AT[2] + 0.46))}
    for i, f in enumerate(frames, 1):
        if not f['name'].startswith('SEAT') or int(f['name'][4:6]) not in wanted:
            continue
        turn_, at = matrix(f['rot']), np.array(m.world(frames, i))
        scale = np.array(f['scale'])
        (x0, z0), (x1, z1) = wanted[int(f['name'][4:6])]
        clouds = [np.frombuffer(d['vertices'], '<f4').reshape(-1, 8).copy() for d in f['lods']]
        for d, v in zip(f['lods'], clouds):
            p = v[:, :3] * scale @ turn_ + at
            low, high = p.min(0), p.max(0)
            new_low, new_high = np.array((x0, low[1], z0)), np.array((x1, high[1], z1))
            p = new_low + (p - low) / (high - low) * (new_high - new_low)
            v[:, :3] = (p - at) @ turn_.T / scale
            d['vertices'] = v.astype('<f4').tobytes()
        print('DM%s %s: %s .. %s' % (jeep.model, f['name'], np.round(new_low, 2), np.round(new_high, 2)))
    h.save(rig, os.path.join(a.out, 'Models', 'DM%s.4ds' % jeep.model))


def boxes(list_, material):
    """Closed boxes (low corner, high corner) as one mesh level."""
    verts, faces = [], []
    for low, high in list_:
        for ax in range(3):
            for end in (0, 1):
                n = [0.0] * 3
                n[ax] = 2.0 * end - 1
                u, v = (ax + 1) % 3, (ax + 2) % 3
                base = len(verts)
                for i, j in ((0, 0), (1, 0), (1, 1), (0, 1)):
                    p = [0.0] * 3
                    p[ax], p[u], p[v] = (low, high)[end][ax], (low, high)[i][u], (low, high)[j][v]
                    verts.append(struct.pack('<8f', *p, *n, 0.0, 0.0))
                for t in ((0, 1, 2), (0, 2, 3)):
                    faces.append(struct.pack('<3H', *(base + k for k in (t if end else t[::-1]))))
    return {'distance': 0.0, 'unk': 0, 'vertices': b''.join(verts), 'groups': [{'faces': b''.join(faces), 'material': material}]}


def build_shadow(a, jeep):
    rig = h.load(in_folder(a.game, 's%s.4ds' % jeep.base))
    like = next(f for f in rig['frames'] if f.get('lods'))
    material = like['lods'][0]['groups'][0]['material']
    gun = [((-0.033, -1.05, -0.033), (0.033, -0.10, 0.033)), ((-0.04, -0.05, -0.58), (0.04, 0.10, 0.02)), ((-0.46, -0.06, -0.16), (-0.137, 0.12, 0.0)),
           ((-0.035, 0.0, 0.02), (0.035, 0.07, 0.28)), ((-0.017, 0.02, 0.28), (0.017, 0.054, 1.02))]
    rig['frames'].append(l.visual(like, 'm2shadow', 0, JEEP_PIN, [boxes(gun, material)]))
    h.save(rig, os.path.join(a.out, 'Models', 's%s.4ds' % jeep.model))


def build_shot(a, name, frames, places, barrel, eye):
    """One shot: the gun jumps back, the belt moves on by a round, the empty link flies out. The gunner's eye stays where it is and only shakes a little."""
    donor = h5.load(os.path.join(a.game, 'w_1919Crouch_f00_00.5DS'))
    still = (0.0, 0.0, 0.0, 1.0)

    def moved(f, ahead):
        x, y, z = f['pos']
        return (x, y, z + ahead)

    def turned(up, side):
        x, y = (math.sin(math.radians(v) / 2) for v in (up, side))
        return (x, y, 0.0, math.sqrt(1 - x * x - y * y))

    kick = ((0, 0.0), (1, RECOIL), (3, 0.0), (FRAMES, 0.0))
    objects = [(barrel, {'rot': [(0, still), (FRAMES, still)], 'pos': [(t, moved(frames[barrel], -d)) for t, d in kick]}),
               (eye, {'rot': [(t, turned(u, s)) for t, u, s in SHAKE], 'pos': [(t, moved(frames[eye], d)) for t, d in kick]})]
    steps = ((0, 0), (1, 0.45), (2, 1), (3, 0), (FRAMES, 0))             # (at the third frame every round is where the next one was)
    out = [(places[0][0] + 0.0245, *places[0][1:])] + list(places)       # the round in the feedway goes on into the gun
    for i in range(LOOSE):
        poses = [round_pose([p + (q - p) * u for p, q in zip(out[i + 1], out[i])]) for _, u in steps]
        objects.append(('m2naboj%02d' % (i + 1), {'pos': [(t, p) for (t, _), (p, _) in zip(steps, poses)], 'rot': [(t, q) for (t, _), (_, q) in zip(steps, poses)]}))
    x, y, z = frames['m2pas']['pos']
    objects.append(('m2pas', {'pos': [(t, (x + 0.0245 * u, y, z)) for t, u in steps]}))
    x, y, z = frames['m2clanek']['pos']
    flight = [(0, (x, y, z), 0)] + [(t, (x + side, y + up, z - 0.004 * t), turn_) for t, side, up, turn_ in FLIGHT] + [(FRAMES, (x, y, z), 360)]
    objects.append(('m2clanek', {'pos': [(t, p) for t, p, _ in flight],
                                 'rot': [(t, (0.0, 0.0, math.sin(math.radians(-d) / 2), math.cos(math.radians(-d) / 2))) for t, _, d in flight]}))
    with open(os.path.join(a.out, 'Models', name), 'wb') as f:
        f.write(h5.build(FRAMES, objects, donor['raw'][6:14]))


def main():
    a = b.parse_args('ground,jeep')
    for d in ('Models', 'Maps'):
        os.makedirs(os.path.join(a.out, d), exist_ok=True)
    b.reset().cycles.samples = 4
    groups, sources = load(a)
    places = belt_places(sources)
    belt = build_belt(a, sources)
    for o in sources:
        bpy.data.objects.remove(o)
    levels = make_levels(a, groups)
    if 'ground' in a.stage:
        for gun in GUNS:
            build_ground(a, gun, levels, belt, places)
    if 'jeep' in a.stage:
        for jeep in JEEPS:
            build_jeep(a, jeep, levels, belt, places)


if __name__ == '__main__':
    main()
