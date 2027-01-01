"""Builds the Mercedes-Benz L 3000, la_MercL3000: a new lorry on the frames of the game's open Opel Blitz, its wreck, its shadow and its hit zones.

    SCULTA_EXE=.../sculta blender -b --factory-startup -P tools/build_l3000.py -- --game MODELS --out DIR [--stage body,bed,mech,far,wreck,model] [--draft] [--no-maps]

--game    the game's La_OpelAf.4ds and DMla_OpelAf.4ds
--out     gets Models/la_MercL3000.4ds, cla_MercL3000.4ds, DMla_MercL3000.4ds, sla_MercL3000.6ds and Maps/: la_ml3000b.bmp (cab, bonnet, wings, grille), la_ml3000c.bmp (bed),
          la_ml3000m.bmp (inside, wheels, mechanics), la_ml3000l.bmp (levels 1 to 3), cla_ml3000.bmp (the wreck); the first three also with the normal and specular maps that
          OpenHD2 reads (_normal.dds, _specular.dds)

The shape is in l3000_source.py and l3000_parts.py, the paint in l3000_paint.py; the steps are those of build_jeep.py. All stages but the last can run at once.
The game has no such lorry, so nothing of it is replaced. Front axle and the box CENTRE are the Opel's; the rear axle, the cab with its people and the bed stand where this
lorry has them (donor_of, zones).
"""
import argparse
import json
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.kdtree import KDTree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_opel as opel           # noqa: E402    (the settings of build_jeep that these two make are all replaced below)
from build_bedford import laid_out, surface      # noqa: E402
from build_chariot import halves    # noqa: E402
import build_jeep as j              # noqa: E402
import build_mg34 as b              # noqa: E402
import build_shadows                # noqa: E402
import l3000_source as shape        # noqa: E402
import hd2_4ds as h                 # noqa: E402
import paint                        # noqa: E402
import sculta                       # noqa: E402
import surf                         # noqa: E402
import vehicle_check                # noqa: E402
from l3000_paint import burnt, painted      # noqa: E402

DONOR, MODEL = 'La_OpelAf', 'la_MercL3000'
SHEETS = tuple('telo__skin telo__bonnet Loft16__wing Loft17__wing DOORR00__panel DOORL00__panel'.split())      # those of the wreck that are finer
PANES = ('sklo00', 'sklo01', 'Sklo02', 'Sklo03')
CAB, BED_UP = (shape.UP / 1e3, shape.BACK / 1e3), 0.090      # how far the cab's people move up and ahead; the places on the bed go up with its floor
MOVED = {'SEAT00': (0, *CAB), 'SEAT01': (0, *CAB), 'SEAT02': (0, BED_UP, -0.100), 'SEAT03': (0, BED_UP, -0.100), 'SEAT04': (0, BED_UP, -0.100), 'SEAT05': (0, BED_UP, -0.240),
         'AI01': (0, 0, -0.16), 'SMOKE_MOTOR': (0, 0.12, 0), 'DOORR00': (0.060, 0.13, -0.063), 'DOORL00': (-0.110, 0.13, -0.063), 'Loft07': (0, 0, -0.195), 'Loft18': (0, 0, -0.195),
         'Box30': (0, 0, -0.195), 'Box45': (0, 0, -0.195), 'Box06': (0, 0.20, 0), 'Mesh01': (0, 0.35, -0.10), 'kolo06': (-0.615, 0.13, 1.72)}
LAMPS = {'LIGHTRE00': (-0.734, 1.082, 2.745), 'LIGHTRE01': (0.734, 1.082, 2.745), 'EXHAUST00': (-0.836, 0.440, 0.250), 'EXPL_D01': (-0.800, 0.640, -0.440), 'EXPL_D02': (0.800, 0.660, -0.040)}
WHEELS_AT = {'DWHL00': (-0.840, 2.196), 'DWHR00': (0.840, 2.196), 'DWHL01': (-0.825, shape.REAR_AXLE / 1e3), 'DWHR01': (0.825, shape.REAR_AXLE / 1e3)}
# What soldiers, shots and other vehicles meet, in metres: (left, right), (lower, upper), (rear, front)
_X, _B, _F = shape.WIDE / 1e3, (shape.BED[0] / 1e3, shape.BED[1] / 1e3), (shape.FLOOR / 1e3 - 0.09, shape.TOP / 1e3)
BOXES = {'SPECCOLL00': ((-1.05, 1.05), (0.42, 1.50), (1.66, 3.00)), 'SPECCOLL01': ((-1.04, 1.04), (0.41, 2.17), (0.545, 1.66)), 'SPECCOLL02': ((-_X, _X), (_F[0], 1.72), _B),
         'SPECCOLL03': ((-_X, _X), _F, (_B[1] - 0.05, _B[1])), 'SPECCOLL04': ((-_X, _X), _F, (_B[0], _B[0] + 0.05)), 'SPECCOLL05': ((-_X - 0.01, -_X + 0.05), _F, _B),
         'SPECCOLL06': ((_X - 0.05, _X + 0.01), _F, _B), 'SPECCOLL07': ((-0.52, 0.52), (0.28, 0.50), (-1.74, -1.48)),
         'BODYCOLB00': ((-1.05, 1.05), (0.42, 1.50), (1.66, 3.00)), 'BODYCOLB01': ((-1.04, 1.04), (0.41, 2.10), (0.545, 1.66)), 'BODYCOLB02': ((-1.10, 1.10), (0.47, 1.95), _B)}
METRES = (17.0, 38.0, 75.0, 0.0)                        # up to where each level is drawn
SETS = {'body': 'b', 'bed': 'c', 'mech': 'm', 'far': 'l'}
SIZES = {'body': 2048, 'bed': 2048, 'mech': 2048, 'far': 2048, 'wreck': 1024}
BRIGHT = {'body': 0.212, 'bed': 0.240, 'mech': 0.168, 'far': 0.212, 'wreck': 0.080}
BED = ('Box06', 'Mesh01', 'Box24')

j.MENDED = True
j.MOVING = ('FWHEEL', 'RWHEEL', 'DRUM', 'SWHEEL')       # these stand apart: they throw no shade on the rest
j.WHEELS = {'WHL00': ('FWHEEL', 0), 'WHR00': ('FWHEEL', 180), 'WHL01': ('RWHEEL', 0), 'WHR01': ('RWHEEL', 180)}

# Thin rods and small things, by Blender's axis that they are flattened along; those of HALVES with their back beside their front
_BOTH = lambda *q: ' '.join(x % s for x in q for s in 'LR')      # noqa: E731
PRESSED = {1: 'FWHEEL__nuts RWHEEL__nuts telo__louvres Box06__bolts telo__gutter DOORR00__leaves DOORL00__leaves telo__crease',
           0: 'Loft02__bolts palubka__knobs telo__cowlbead telo__shelljoint telo__shellrim', 2: 'telo__hinge'}
HALVES = {1: 'Loft16__bead Loft17__bead Loft07__bead Loft18__bead telo__catches DOORR00__handle DOORL00__handle DOORR00__hinges DOORL00__hinges DOORR00__frame DOORL00__frame Mesh03__inside Mesh04__inside '
             'Box06__levers Box06__barrels Box06__irons Box06__ribs Box07__latches Box29__hooks Box54__hitch pedals__arm pedals03__arm pedals04__arm sajtr__lever '
             + _BOTH('Box29__shackles%s', 'Box25__shackles%s'),
          0: 'telo__wipers telo__grillerim SWHEEL__spokes Mesh01__irons Mesh01__step Box25__straps ' + _BOTH('telo__mirror%s'),
          2: 'AXIS00__steering Box54__exhaust Box54__carrier palubka__grab Loft16__brackets Loft17__brackets'}
BACKED = 'telo__louvres telo__gutter telo__crease'.split()       # nobody sees their backs
opel.BACKED = BACKED
opel.SHIFT = 0.0
TYRES = ('FWHEEL__tire', 'FWHEEL__rim', 'RWHEEL__tireo', 'RWHEEL__tirei', 'RWHEEL__rimo', 'RWHEEL__rimi')
j.LAYOUTS = {'SWHEEL__rim': lambda o: j.round_about(o, 0, 0.200), **{p: lambda o: j.round_about(o, 1) for p in TYRES},
             **{p: opel.pressed(k) for k, q in PRESSED.items() for p in q.split()}, **{p: halves(k) for k, q in HALVES.items() for p in q.split()}}
j.ROUND = ('FWHEEL__lugs', 'RWHEEL__lugs') + TYRES + tuple(p for q in (*PRESSED.values(), *HALVES.values()) for p in q.split()
                                                          if not p.startswith(('DOORR00__leaves', 'DOORL00__leaves', 'Box06__ribs', 'Box06__irons', 'Mesh01__irons', 'Box07__latches')))
j.TEXELS = {'telo__grille': 2.3, 'telo__shell': 1.2, 'telo__star': 2.0, 'palubka__cluster': 3.4, 'palubka__panel': 1.2, 'SPZtka00__plate': 1.6, 'SPZtka01__plate': 1.3, 'SPZtka01__back': 0.5, 'telo__valance': 0.8, 'Box07__lid': 1.3, 'telo__rearwall': 0.6,
            'FWHEEL__tire': 1.15, 'RWHEEL__tireo': 1.15, 'RWHEEL__tirei': 0.4, 'RWHEEL__rimi': 0.35, 'RWHEEL__disci': 0.4, 'FWHEEL__disc': 1.3, 'RWHEEL__disco': 1.3, 'FWHEEL__hub': 1.2, 'RWHEEL__hub': 1.2,
            'FWHEEL__nuts': 1.2, 'RWHEEL__nuts': 1.2, 'DRUM__drum': 0.35, 'RWHEEL__drum': 0.35, 'Object01__lining': 0.7, 'Object01__firewall': 0.4, 'Object01__floor': 0.8, 'Object01__back': 0.6, 'Object01__lip': 0.4,
            'Box08__tunnel': 0.6, 'Object02__box': 0.4, 'Loft16__apron': 0.8, 'Loft17__apron': 0.8, 'Loft16__inner': 0.3, 'Loft17__inner': 0.3, 'telo__sill': 0.3, 'Box06__joints': 0.25, 'Mesh01__joints': 0.25,
            'Box24__bearers': 0.35, 'Box24__clamps': 0.35, 'Box25__cross': 0.35, 'Box25__straps': 0.4, 'Box30__board': 0.8, 'Box45__board': 0.8, 'Loft07__flap': 0.5, 'Loft18__flap': 0.5,
            **{'%s__%s' % (f, q): 0.45 for f, qs in (('Box54', 'railR railL cross engine block exhaust silencer hitch bladearms radiatorfoot carrier'), ('Prism02', 'shaft hanger'), ('AXIS00', 'beam steering'),
                                                    ('AXIS01', 'tube case'), ('Box25', 'springR springL shacklesR shacklesL'), ('Box29', 'springR springL shacklesR shacklesL hooks'),
                                                    ('Loft16', 'brackets steprim'), ('Loft17', 'brackets steprim'), ('Box07', 'hangers'), ('Box53', 'hangers')) for q in qs.split()}}
INSIDE_OUT = {'telo__skin': -1, 'telo__bonnet': -1, 'Object01__lining': 1, 'Mesh03__card': 1, 'Mesh04__card': 1}
FLAT = ('skin', 'bonnet', 'panel', 'wing', 'lining', 'card', 'floor', 'kick', 'back', 'rearwall', 'apron', 'inner', 'disc', 'disco', 'disci', 'plate', 'board', 'grille', 'valance', 'pocket', 'firewall', 'flap', 'sill')
CURVED = {'telo__skin': 'body', 'telo__bonnet': 'body', 'DOORR00__panel': 'body', 'DOORL00__panel': 'body', 'Loft16__wing': 'L', 'Loft17__wing': 'R'}
opel.CURVED = CURVED
METAL = np.array((0.001, 0.001, 0.001))
_SKIN = {}


def source_of(frame):
    if frame in j.WHEELS:
        return j.WHEELS[frame][0], j.half_turn(j.WHEELS[frame][1]), None
    if frame == 'kolo06':                               # lies under the bed, its outside down
        return 'SPARE', np.array(((0.0, 1, 0), (-1, 0, 0), (0, 0, 1))), tuple(v / 1e3 for v in shape.SPARE)
    return frame, np.eye(3), None if frame == 'SWHEEL' else 'vehicle'


j.source_of = source_of


def direction(name):
    """A tree of the true surface's points and their normals (Blender's axes): the skin of cab and bonnet, or a wing."""
    if name not in _SKIN:
        G = shape.skin(545, shape.FRONT_Z + 4, 260, 90) if name == 'body' else shape.wing(110, 60) * np.array((1 if name == 'R' else -1, 1, 1))
        N = shape.pushed(G, 1.0) - G
        P, N = opel.turned(G) * METAL, opel.turned(N)
        t = KDTree(len(P))
        for i, p in enumerate(P):
            t.insert(p, i)
        t.balance()
        _SKIN[name] = t, N
    return _SKIN[name]


opel.direction = direction


def one_side(o, which):
    """Takes away the faces that look inwards (-1) or outwards (1)."""
    import bmesh
    part, lv = o['part'], o['level']
    tree, N = direction(CURVED.get(part, 'body'))
    bm = bmesh.new()
    bm.from_mesh(o.data)

    def seen(c):                                        # its inside is seen at the windscreen's foot, and through the gap over the doors
        return part == 'telo__skin' and lv < 2 and (1.38 < c.x < 1.76 and c.z > 1.38 or c.x < 1.60 and abs(c.y) > 0.50 and c.z > 1.96)
    gone = [f for f in bm.faces if which * f.normal.dot(Vector(N[tree.find(f.calc_center_median())[1]])) > 0.6 and not (which < 0 and seen(f.calc_center_median()))]
    bmesh.ops.delete(bm, geom=gone, context='FACES')
    bm.to_mesh(o.data)
    bm.free()


def lugs(name, rows):
    """The bars of the tread on both shoulders, eight points each: Sculta makes closed solids only."""
    V, F, UV = [], [], []
    count, half = 22, 0.0260
    for off, s in rows:
        for i in range(count):
            t = 2 * math.pi * (i + (0.5 if s > 0 else 0)) / count
            u, v = np.array((math.cos(t), math.sin(t))), np.array((-math.sin(t), math.cos(t)))
            k = len(V)
            for q, (r, w, lean) in enumerate(((0.4300, 0.0935, 0.0), (0.4645, 0.0800, 0.006), (0.4650, 0.0060, 0.032), (0.4480, 0.0040, 0.032))):
                for e in (-1, 1):
                    z, y = u * r + v * (e * half * (1.12, 1.0, 0.85, 0.85)[q] + s * lean)
                    z, y = z * r / math.hypot(z, y), y * r / math.hypot(z, y)      # on the circle: the game takes the wheel's size from its highest corner
                    V.append((z, s * w + off, y))       # the wheel's outside is Blender's +y
                    UV.append((q * 0.075, e * half + s * lean))
            F += [(k, k + 1, k + 3, k + 2), (k + 2, k + 3, k + 5, k + 4), (k + 4, k + 5, k + 7, k + 6), (k, k + 2, k + 4, k + 6), (k + 1, k + 7, k + 5, k + 3)]
    return opel.solid_blocks(name, V, F, UV, 8)


def star(lv):
    """The maker's star in its ring, in front of the radiator's wire: three arms with a ridge each. Seen from ahead only."""
    at, r = shape.STAR[0] / 1e3, shape.STAR[1] / 1e3
    x0 = (shape.SHELL_Z - 24) / 1e3
    V, F = [], []
    n, m = ((40, 5), (24, 4), (14, 3), (9, 3))[lv]
    for i in range(n):
        t = 2 * math.pi * i / n
        for q in np.linspace(-0.12 * math.pi, 1.12 * math.pi, m):
            k = r + 0.0085 * math.cos(q)
            V.append((x0 + 0.010 * math.sin(q), -k * math.sin(t), at + k * math.cos(t)))
    F += [(i * m + q, i * m + q + 1, (i + 1) % n * m + q + 1, (i + 1) % n * m + q) for i in range(n) for q in range(m - 1)]
    k = len(V)
    V.append((x0 + 0.017, 0.0, at))
    for i in range(3):
        for t, d, x in ((120 * i, r - 0.004, 0.006), (120 * i + 60, 0.021, -0.002)):
            V.append((x0 + x, -d * math.sin(math.radians(t)), at + d * math.cos(math.radians(t))))
    F += [(k, k + 1 + i, k + 1 + (i + 1) % 6) for i in range(6)]
    me = bpy.data.meshes.new('telo__star')
    me.from_pydata(V, [], F)
    me.uv_layers.new(name='UVMap')
    me.materials.append(bpy.data.materials.new('Star'))
    for p in me.polygons:
        if p.normal.x < 0 or abs(p.normal.x) < 0.3 and False:
            p.flip()
    for l in me.loops:
        v = me.vertices[l.vertex_index].co
        me.uv_layers[0].data[l.index].uv = (-v.y, v.z)
    o = bpy.data.objects.new('telo__star', me)
    bpy.context.scene.collection.objects.link(o)


def parts_of(a, lv, folder, tag=''):
    """The parts of one level as Blender objects, x ahead, y left, z up, in metres; the moving ones beside the vehicle, the levels side by side."""
    glb = os.path.join(folder, '%s_%d.glb' % (tag or 'l3000', lv))
    if os.path.exists(glb):
        os.remove(glb)
    code, said = sculta.run(shape.text(lv), glb)
    if code or not os.path.exists(glb):
        raise SystemExit(said)
    bpy.ops.import_scene.gltf(filepath=glb)
    if lv == 0:
        lugs('FWHEEL__lugs', ((0, 1), (0, -1)))
        lugs('RWHEEL__lugs', ((0.135, 1), (-0.135, -1)))      # (nobody looks between the twins)
    star(lv)
    out = []
    bpy.context.view_layer.update()
    for o in [o for o in bpy.data.objects if o.type == 'MESH' and 'part' not in o]:
        part = o.name.split('.')[0]
        frame = part.split('__')[0]
        place = o.matrix_world.copy()
        o.data = o.data.copy()
        o.data.transform(place)
        o.matrix_world = Matrix()
        o.parent = None
        o['part'], o['paint'], o['level'] = part, o.data.materials[0].name.split('.')[0], lv
        if part in INSIDE_OUT and lv < 3:                # (the farthest cab has no lining: its skin keeps both sides)
            one_side(o, INSIDE_OUT[part])
        if part.split('__')[1] in FLAT:
            opel.opened(o)
        shift = Matrix.Translation((j.AWAY * (1 + j.MOVING.index(frame)), 0, 0)) if frame in j.MOVING else Matrix()
        o.data.transform(Matrix.Translation((0, j.AWAY * lv, 0)) @ shift)
        out.append(o)
    return out


def textures(o, names, which, a, how):
    """build_jeep's texture(), and for the nearest level's three the normal and specular maps."""
    more = 2 if which in ('far', 'wreck') else 1          # painted at twice their size: thin lines stay whole
    size = SIZES[which] // (2 if a.draft else 1) * more
    pos, nrm, ids = j.maps(o, size)
    used = ids >= 0
    ao = j.shade_map(o, size)[used].astype(float)
    p = pos[used].astype(float)
    away = np.round(p[:, 2] / j.AWAY).astype(int)
    lv = np.array([x[2] for x in names])[ids[used]]
    p[:, 2] -= away * j.AWAY
    p[:, 0] += lv * j.AWAY
    A, B = opel.edges_in_the_light(o)
    k, e_lv = np.round(A[:, 2] / j.AWAY).astype(int), np.round(-A[:, 0] / j.AWAY).astype(int)
    d = np.full(len(p), 0.008, np.float32)
    for u, v in {(int(u), int(v)) for u, v in zip(away, lv)}:
        q, e = (away == u) & (lv == v), (k == u) & (e_lv == v)
        if e.any():
            back = np.array((-v * j.AWAY, 0, u * j.AWAY))
            d[q] = surf.near(p[q], A[e] - back, B[e] - back, 0.008)[0]
    keep = {}
    colour = how(p, nrm[used].astype(float), ids[used], names, ao, d.astype(float), surf.par(paint.noise), j.letters, keep)
    px = np.zeros((size, size, 3))
    px[used] = np.clip(colour / 255, 0, 1)
    have = used
    if more > 1:
        k = size // more
        weight = used.reshape(k, more, k, more).sum((1, 3))
        px, have = px.reshape(k, more, k, more, 3).sum((1, 3)) / np.maximum(weight, 1)[..., None], weight > 0
    name = 'cla_ml3000' if which == 'wreck' else 'la_ml3000' + SETS[which]
    px = j.finish(px, have, have, name, BRIGHT[which])
    b.save_bmp(px, os.path.join(a.out, 'Maps', name + '.bmp'))
    if a.maps and more == 1:
        surface(o, used, keep, os.path.join(a.out, 'Maps', name))


def buckled(o):
    """What the fire leaves: sheets that have warped, the roof sunk in, the bonnet sprung, the boards out of line."""
    frame = o['part'].split('__')[0]
    if frame in j.MOVING:
        return
    side = j.AWAY * o['level']
    P = np.array([v.co for v in o.data.vertices])
    P[:, 1] -= side
    up = np.clip((P[:, 2] - 0.55) / 0.4, 0, 1)
    d = np.stack([paint.noise(P, 2.4, 30 + i) - 0.5 for i in range(3)], 1) * 0.13 + np.stack([paint.noise(P, 7, 40 + i) - 0.5 for i in range(3)], 1) * 0.04
    P += d * up[:, None] * (0.60 if frame in BED else 1.0)                    # (boards that part let the light through)
    roof = np.clip((P[:, 2] - 2.08) / 0.12, 0, 1) * np.exp(-((P[:, 0] - 1.00) / 0.42) ** 2 - (P[:, 1] / 0.55) ** 2)
    P[:, 2] -= 0.12 * roof
    hood = np.clip((P[:, 2] - 1.38) / 0.1, 0, 1) * np.exp(-((P[:, 0] - 2.15) / 0.35) ** 2 - (P[:, 1] / 0.35) ** 2)
    P[:, 2] += 0.035 * hood
    P[:, 1] += side
    o.data.vertices.foreach_set('co', P.ravel())


def for_lorry(arrays):
    """The arrays under the names of the source's frames: the front wheel is the spare too, which has no drum."""
    out = {}
    for (frame, lv), (V, F) in arrays.items():
        for to in {'FWHEEL': ('FWHEEL', 'SPARE'), 'DRUM': ('FWHEEL',)}.get(frame, (frame,)):
            if (to, lv) in out:
                V0, F0 = out[to, lv]
                out[to, lv] = np.concatenate((V0, V)), np.concatenate((F0, F + len(V0)))
            else:
                out[to, lv] = V, F
    return out


def donor_of(a):
    donor = h.load(os.path.join(a.game, DONOR + '.4ds'))
    world = vehicle_check.VehicleChecker.matrices(donor['frames'])
    for f in donor['frames']:
        if f['name'] in LAMPS:
            axes, at = (np.array(v) for v in world[f['parent'] - 1]) if f['parent'] else (np.eye(3), np.zeros(3))
            f['pos'] = tuple(float(v) for v in (np.array(LAMPS[f['name']]) - at) @ np.linalg.inv(axes))
        if f['name'] in MOVED:                          # (they hang on BODY, which is not turned)
            f['pos'] = tuple(float(v + d) for v, d in zip(f['pos'], MOVED[f['name']]))
        if f['name'] in WHEELS_AT:
            f['pos'] = (WHEELS_AT[f['name']][0], f['pos'][1], WHEELS_AT[f['name']][1])
        if f['name'] == 'SWHEEL':
            f['pos'] = tuple(float(v / 1e3 - q) for v, q in zip(shape.WHEEL_AT, world[f['parent'] - 1][1]))
        if f['name'] in BOXES:
            size = abs(np.frombuffer(f['bbox'], '<f4')[0])
            f['pos'] = tuple(float(sum(q) / 2) for q in BOXES[f['name']])
            f['scale'] = tuple(float((q[1] - q[0]) / 2 / size) for q in BOXES[f['name']])
        # The game's own words, but for one it has misspelt: "[DEFORM WING[" never dents
        f['params'] = f['params'].replace('[DEFORM WING[', '[DEFORM WING]')
    # A whole axle is put at the right wheel and stretched to the left one as soon as the game runs (C_Vehicle::UpdateStruts). Placed so here, the mesh, which is made
    # for its place, fits then too.
    at = {f['name']: donor['frames'][f['parent'] - 1]['pos'] for f in donor['frames'] if f['name'] in j.WHEELS}
    for f in donor['frames']:
        if f['name'] in ('AXIS00', 'AXIS01'):
            assert '[' not in f['params']                # (an offset would count too)
            left, right = at['WHL' + f['name'][4:]], at['WHR' + f['name'][4:]]
            f['pos'], f['scale'] = tuple(right), (1.0, 1.0, math.dist(left, right))
    return donor, vehicle_check.VehicleChecker.matrices(donor['frames'])


def assembled(a):
    donor, world = donor_of(a)
    n, plain = len(donor['materials']), opel.solid(donor)
    donor['materials'] += [b.textured(plain, 'la_ml3000%s.bmp' % s) for s in SETS.values()]
    work = os.path.join(a.out, 'work')
    sets = [(for_lorry(np.load(os.path.join(work, s + '.npy'), allow_pickle=True)[0]), n + 1 + i) for i, s in enumerate(SETS)]
    m = j.assembled(donor, sets, world, METRES, PANES, 1.0)
    panes = np.load(os.path.join(work, 'panes.npy'), allow_pickle=True)[0]
    for i, (f, old) in enumerate(zip(m['frames'], donor['frames'])):
        if f['name'] in PANES:
            V, F = panes[f['name']]
            v, q = j.packed(V, F, place=world[i])
            f['lods'] = [{'distance': 0.0, 'unk': 0, 'vertices': v, 'groups': [{'faces': q, 'material': old['lods'][0]['groups'][0]['material']}]}]
    m = h.without_unused_materials(m)
    print(MODEL)
    j.report(m)
    h.save(m, os.path.join(a.out, 'Models', MODEL + '.4ds'))
    parts = []                                          # the shadow: the farthest level, each mesh under the name of the frame it follows
    for f in m['frames']:
        if f.get('lods') and f['name'] not in PANES and not f['name'].startswith('BILLBOARD'):
            full = [l for l in f['lods'] if len(l['vertices']) > 32 * 4]
            if full:
                parts.append(dict(f, lods=[full[-1]]))
    data = build_shadows.convert(dict(m, frames=parts))
    with open(os.path.join(a.out, 'Models', 's' + MODEL + '.6ds'), 'wb') as f:
        f.write(data)
    print('  shadow: %d parts, %d vertices, %d bytes' % (len(parts), sum(len(f['lods'][0]['vertices']) // 32 for f in parts), len(data)))


def wreck(a):
    donor, world = donor_of(a)
    donor['materials'].append(b.textured(opel.solid(donor), 'cla_ml3000.bmp'))
    material = len(donor['materials'])
    mine = for_lorry(np.load(os.path.join(a.out, 'work', 'wreck.npy'), allow_pickle=True)[0])
    have = {k[0] for k in mine}
    gone = [f['name'] for f in donor['frames'] if f.get('lods') and source_of(f['name'])[0] not in have and not f['name'].startswith('BILLBOARD')]
    m = j.assembled(donor, [(mine, material)], world, (0, 24.0, 55.0, 0.0), tuple(gone), 1.0)
    for f in m['frames']:
        if f['name'] in gone:                           # each with a material of its own: a pane that cracks changes its material's texture
            m['materials'].append(dict(m['materials'][material - 1]))
            f['lods'] = [j.tiny(len(m['materials']))]
    m = h.without_unused_materials(j.meshes_only(m))
    print('c' + MODEL, 'gone:', gone)
    j.report(m)
    h.save(m, os.path.join(a.out, 'Models', 'c' + MODEL + '.4ds'))


def zones(a):
    """The Opel's hit zones with their corners moved to where this lorry has cab, bonnet, bed, tank and chest; the seats' boxes with the seats."""
    m = h.load(os.path.join(a.game, 'DM%s.4ds' % DONOR))
    world = vehicle_check.VehicleChecker.matrices(m['frames'])
    Z = (-3.08, -3.05, 0.70, 0.72, 0.73, 1.45, 1.65, 2.92, 3.00), (-3.175, -3.160, 0.430, 0.447, 0.548, 1.420, 1.620, 2.752, 3.000)
    bed, cab = ((0.38, 0.98, 1.66), (0.40, 1.07, 2.045)), ((0.42, 0.49, 1.44, 1.51, 2.08), (0.43, 0.50, 1.47, 1.555, 2.215))
    left, right = ((0.50, 0.87), (0.50, 0.765)), ((0.50, 0.87), (0.46, 0.862))
    for i, f in enumerate(m['frames']):
        name = f['name']
        if name in MOVED:
            f['pos'] = tuple(float(v + d) for v, d in zip(f['pos'], MOVED[name]))
        if name.startswith('D_ZONE') or name in ('EXPL_D01', 'EXPL_D02'):
            k = int(name[6:])
            for l in f['lods']:                         # (the corners themselves are moved: the frames stay)
                V = np.frombuffer(l['vertices'], '<f4').reshape(-1, 8).copy()
                axes, place = np.array(world[i][0]), np.array(world[i][1])
                Q = V[:, :3] @ axes + place
                if name.startswith('EXPL'):
                    Q[:, 1] = np.interp(Q[:, 1], *(left if k == 1 else right))
                    Q[:, 2] = np.interp(Q[:, 2], (-0.31, 0.66), (-0.69, -0.19) if k == 1 else (-0.42, 0.34))
                else:
                    on_bed = k in (1, 3) or 8 <= k <= 16
                    Q[:, 1] = np.interp(Q[:, 1], *(bed if on_bed else cab))
                    Q[:, 2] = np.interp(Q[:, 2], *Z)
                    Q[:, 0] *= 0.970 if on_bed else 1.0
                V[:, :3] = (Q - place) @ np.linalg.inv(axes)
                l['vertices'] = V.astype('<f4').tobytes()
    h.save(m, os.path.join(a.out, 'Models', 'DM%s.4ds' % MODEL))


def group_of(o):
    frame = o['part'].split('__')[0]
    if frame in BED or o['part'] in ('Box25__cross', 'Box25__straps'):
        return 'bed'
    return 'body' if o['paint'] in ('Paint', 'Plate', 'Lens', 'Mesh', 'Star') and frame not in j.MOVING else 'mech'


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--game', required=True)
    p.add_argument('--out', required=True)
    p.add_argument('--stage', default='body,bed,mech,far,wreck,model')
    p.add_argument('--draft', action='store_true', help='textures of half the size, less tightly packed')
    p.add_argument('--repaint', action='store_true', help='only paint again what an earlier run has laid out')
    p.add_argument('--no-maps', dest='maps', action='store_false', help='without the normal and specular maps')
    a = p.parse_args(sys.argv[sys.argv.index('--') + 1:])
    a.stage = a.stage.split(',')
    work = os.path.join(a.out, 'work')
    for d in (work, os.path.join(a.out, 'Models'), os.path.join(a.out, 'Maps')):
        os.makedirs(d, exist_ok=True)

    if a.draft:
        j.PACK = 'AABB'                                 # (the close packing takes a minute)
    if a.repaint:
        for which in [s for s in a.stage if s in SIZES]:
            bpy.ops.wm.open_mainfile(filepath=os.path.join(os.path.abspath(work), which + '.blend'))
            o = bpy.data.objects[which]
            for x in bpy.context.selected_objects:
                x.select_set(False)
            o.select_set(True)
            bpy.context.view_layer.objects.active = o
            textures(o, json.loads(o['names']), which, a, burnt if which == 'wreck' else painted)
        a.stage = [s for s in a.stage if s not in SIZES]

    for which in ('body', 'bed', 'mech'):
        if which not in a.stage:
            continue
        bpy.ops.wm.read_factory_settings(use_empty=True)
        parts = parts_of(a, 0, work, 'n' + which)
        if which == 'mech':
            panes = {o['part'].split('__')[0]: opel.pane(o, None) for o in parts if o['paint'] == 'Glass'}
            panes = {k: (np.frombuffer(v, '<f4').reshape(-1, 8).astype(float), np.frombuffer(f, '<u2').reshape(-1, 3).astype(int)) for k, (v, f) in panes.items()}
            np.save(os.path.join(work, 'panes.npy'), [panes], allow_pickle=True)
        for o in [o for o in parts if o['paint'] == 'Glass']:
            parts.remove(o)
            bpy.data.objects.remove(o)
        parts = j.seen_only(parts, whole=('palubka__panel',))
        # the others stay for the shade they throw
        o, names = j.together([o for o in parts if group_of(o) == which], which)
        opel.true_normals(o, names)
        j.layout(o, 0.0016)
        laid_out(a, o, names, which)
        textures(o, names, which, a, painted)
    if 'far' in a.stage:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        o, names = j.together(j.seen_only([o for lv in (1, 2, 3) for o in parts_of(a, lv, work, 'f') if o['paint'] != 'Glass']), 'far')
        opel.true_normals(o, names)
        j.layout(o, 0.0016)
        laid_out(a, o, names, 'far')
        textures(o, names, 'far', a, painted)
    if 'wreck' in a.stage:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        lost = tuple('lens light slit ring hood stalk bead pane handle boss hinges leaves inside pocket frame gutter crease hinge cowlbead wipers backrim crank cap mask block rim hub nuts sill lip kick fuses '
                     'steprim brackets stays tail lamp flap mirrorL mirrorR semaphoreL semaphoreR hooks shacklesL shacklesR springL springR exhaust radiatorfoot hanger steering hitch joints irons ribs barrels '
                     'frontirons bearers clamps cross straps step carrier filler hangers latches box cushiona cushionb backa backb panel_ plate_ card column lever knob arm grillerim inner disci tunnel'.split())
        keep = ('Loft16__step', 'Loft17__step', 'Box07__box')
        left = []                                       # near by the big sheets of level 1, and the rest of level 2: 8,000 vertices
        for lv, take in ((1, lambda p: p in SHEETS), (2, lambda p: p not in SHEETS), (2, None), (3, None)):
            for o in parts_of(a, lv, work, 'w'):
                part = o['part']
                if o['paint'] == 'Glass' or part.split('__')[1] in lost and part not in keep or take and not take(part):
                    bpy.data.objects.remove(o)
                    continue
                if take and lv == 2:
                    o.data.transform(Matrix.Translation((0, -j.AWAY, 0)))
                    o['level'] = 1
                left.append(o)
        for o in left:
            buckled(o)
        o, names = j.together(j.seen_only(left), 'wreck')
        j.layout(o, 0.0022)
        laid_out(a, o, names, 'wreck')
        textures(o, names, 'wreck', a, burnt)
    if 'model' in a.stage:
        assembled(a)
        wreck(a)
        zones(a)


if __name__ == '__main__':
    main()
