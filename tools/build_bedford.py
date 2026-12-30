"""Builds the game's Bedford lorry, la_Bedford: a new Bedford OYD on the game's frames, its wreck, its shadow and its hit zones.

    SCULTA_EXE=.../sculta blender -b --factory-startup -P tools/build_bedford.py -- --game MODELS --out DIR [--stage body,bed,mech,far,wreck,model] [--draft] [--no-maps]

--game    the game's la_Bedford.4ds, cla_Bedford.4ds and DMla_Bedford.4ds (the one in Patch.dta: the game loads that)
--out     gets Models/la_Bedford.4ds, cla_Bedford.4ds, DMla_Bedford.4ds, sla_Bedford.6ds and Maps/: la_bedoydb.bmp (cab, bonnet, wings, tanks, boxes), la_bedoydc.bmp (bed and
          tilt), la_bedoydm.bmp (inside, wheels, mechanics), la_bedoydl.bmp (levels 1 to 3), cla_bedoyd.bmp (the wreck); the first three also with the normal and specular
          maps that OpenHD2 reads (_normal.dds, _specular.dds)

The shape is in bedford_source.py and bedford_parts.py, the paint in bedford_paint.py; the steps are those of build_jeep.py. All stages but the last can run at once.
The real cab is 17 cm higher than the game's: the two seats in it, the steering wheel and the cab's hit zones have moved up with it, and the four places on the bed by 18 cm
with its floor. Wheels and the box CENTRE stay: it drives as before.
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
import build_opel as opel           # noqa: E402    (its settings of build_jeep are all replaced below)
import build_jeep as j              # noqa: E402
import build_mg34 as b              # noqa: E402
import build_shadows                # noqa: E402
import bedford_source as shape      # noqa: E402
import hd2_4ds as h                 # noqa: E402
import paint                        # noqa: E402
import sculta                       # noqa: E402
import surf                         # noqa: E402
import surface_maps                 # noqa: E402
import vehicle_check                # noqa: E402
from bedford_paint import burnt, painted      # noqa: E402

MODEL = 'la_Bedford'
SHEETS = tuple('Mesh01__skin Mesh01__bonnet DOOR00__panel DOOR01__panel Mesh03__wing Mesh10__wing Loft03__bows'.split())      # those of the wreck that are finer
PANES = ('Line01', 'Mesh06', 'Mesh05', 'SKLOR00', 'SKLOR01')
CAB_UP, BED_UP = 0.170, 0.184
UP = {'SEAT00': CAB_UP, 'SEAT01': CAB_UP, 'SEAT02': BED_UP, 'SEAT03': BED_UP, 'SEAT04': BED_UP, 'SEAT05': BED_UP}
LAMPS = {'LIGHTRE00': (-0.573, 1.148, 2.730), 'LIGHTRE01': (0.573, 1.148, 2.730), 'LIGHTIN00': (-0.868, 1.188, 2.165), 'LIGHTIN01': (0.868, 1.188, 2.165),
         'LIGHTBI00': (-0.775, 1.012, -2.945), 'LIGHTBI01': (0.775, 1.012, -2.945), 'BILLBOARD07': (-0.775, 1.012, -3.030), 'BILLBOARD06': (0.775, 1.012, -3.030), 'EXHAUST00': (-0.845, 0.425, 0.240)}
METRES = (17.0, 38.0, 75.0, 0.0)                        # up to where each level is drawn
SETS = {'body': 'b', 'bed': 'c', 'mech': 'm', 'far': 'l'}
SIZES = {'body': 2048, 'bed': 2048, 'mech': 2048, 'far': 2048, 'wreck': 1024}
BRIGHT = {'body': 0.185, 'bed': 0.250, 'mech': 0.160, 'far': 0.205, 'wreck': 0.085}
BED = ('Box02', 'Box03', 'Box04', 'Loft03', 'Rectangle04', 'Box09')

j.MOVING = ('WHEEL', 'DRUM', 'SWHEEL')                  # these stand apart: they throw no shade on the rest
j.WHEELS = {'WHL00': ('FWHEEL', 0), 'WHR00': ('FWHEEL', 180), 'WHL01': ('FWHEEL', 0), 'WHR01': ('FWHEEL', 180)}
SPARE = tuple(v / 1e3 for v in shape.SPARE)

# Thin rods and small things, by Blender's axis that they are flattened along
PRESSED = {1: 'WHEEL__studs Mesh01__louvres Box02__rivets Box02__hooks Mesh01__gutter Mesh01__bead Mesh01__catchL2676 Mesh01__catchR2676 Mesh01__catchL1986 Mesh01__catchR1986 '
              'DOOR00__bead DOOR01__bead Mesh03__bead Mesh10__bead pedals02__pedals Box25__springR Box25__springL Box28__springR Box28__springL Box04__knots Box04__eyes Box25__shacklesR Box25__shacklesL Box28__shacklesR Box28__shacklesL Box08__clamp',
           0: 'Rectangle06__bolts Rectangle06__edge Box07__bolts Box07__studsR Box07__studsL Box03__rivets Mesh01__cowlbead Mesh02__knobs Loft03__bows Box04__fronteyes', 2: 'Mesh01__hinge'}
BACKED = 'Mesh01__louvres Mesh01__gutter Mesh01__bead DOOR00__bead DOOR01__bead Box02__rivets'.split()       # nobody sees their backs
opel.BACKED = BACKED
opel.SHIFT = 0.0


def strands(o):
    """A layout for the rope: each piece cut open on its inner side and laid out along its way, a metre a row, so that the painted strands run on round it."""
    import bmesh
    ways = [np.array(q) / 1e3 * (s, 1, 1) for s in (1, -1) for q in shape.lacing(20.0)] + [np.array(q) / 1e3 for q in shape.front_lacing(shape.BED[1] + 29)]
    A, B = np.concatenate([q[:-1] for q in ways]), np.concatenate([q[1:] for q in ways])
    far = np.cumsum(np.concatenate([[0]] + [np.linalg.norm(np.diff(q, axis=0), axis=1) for q in ways]))[:-1]

    def place(p, about=None):
        """How far along the rope and how far round it (`about`: only there along it)."""
        t = np.clip(((p - A) * (B - A)).sum(1) / np.maximum(((B - A) ** 2).sum(1), 1e-12), 0, 1)
        d = np.linalg.norm(A + (B - A) * t[:, None] - p, axis=1)
        if about is not None:
            d = np.where(np.abs(far - about) < 0.15, d, 9)
        i = int(np.argmin(d))
        ax = (B[i] - A[i]) / np.linalg.norm(B[i] - A[i])
        out = np.array((np.sign(p[0]), 0.0, 0.5))
        e = out - ax * (out @ ax)
        e /= np.linalg.norm(e)
        return far[i] + (p - A[i]) @ ax, math.atan2((p - A[i]) @ np.cross(ax, e), (p - A[i]) @ e)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    uv = bm.loops.layers.uv.active or bm.loops.layers.uv.new('UVMap')
    for q in bm.faces:
        C = np.array([(-v.co.y, v.co.z, v.co.x) for v in q.verts])
        f, m = place(C.mean(0))
        row = math.floor(f)
        for l, p in zip(q.loops, C):
            u, turn = place(p, f)
            l[uv].uv = (u - row, 0.0065 * (m + (turn - m + math.pi) % (2 * math.pi) - math.pi) + 0.06 * row)
    bm.to_mesh(o.data)
    bm.free()


j.LAYOUTS = {'Box04__rope': strands, 'SWHEEL__rim': lambda o: j.round_about(o, 0, 0.212), 'WHEEL__tire': lambda o: j.round_about(o, 1), 'WHEEL__rim': lambda o: j.round_about(o, 1),
             **{p: opel.pressed(k) for k, q in PRESSED.items() for p in q.split()}}
j.ROUND = ('WHEEL__lugs', 'Box04__rope', 'WHEEL__tire') + tuple(p for q in PRESSED.values() for p in q.split())
j.MIDDLE = 0.0
j.TEXELS = {'Rectangle06__mesh': 1.5, 'Mesh01__sill': 0.4, 'Box05__radiator': 0.2, 'Mesh02__dials': 3.4, 'Mesh02__dash': 1.2, 'Box07__bridge': 1.6, 'WHEEL__tire': 1.15, 'WHEEL__disc': 1.3,
            'WHEEL__hub': 1.2, 'WHEEL__studs': 1.3, 'DRUM__drum': 0.35, 'Mesh02__lining': 0.8, 'Mesh02__back': 0.8, 'Mesh02__firewall': 0.4, 'Mesh02__kick': 0.7, 'Mesh02__floor': 0.8,
            'Mesh02__lip': 0.4, 'Mesh02__cover': 0.9, 'Box04__front': 0.75, 'Box04__rope': 2.2, 'Box04__knots': 2.0, 'Box04__eyes': 1.6, 'Box04__fronteyes': 1.6, 'Loft03__bows': 0.6, 'Loft03__laths': 0.5,
            'Box02__joints': 0.3, 'Box03__joints': 0.3, 'Box09__runners': 0.4, 'Rectangle04__bearers': 0.4, 'Mesh03__apron': 0.4, 'Mesh10__apron': 0.4, 'Rectangle06__plate': 1.15,
            **{'%s__%s' % (f, q): 0.45 for f, qs in (('Box05', 'railR railL cross engine exhaust silencer battery hangers'), ('Box12', 'shaft hanger'), ('AXIS00', 'beam steering'), ('AXIS01', 'tube case'),
                                                    ('Box25', 'springR springL shacklesR shacklesL'), ('Box28', 'springR springL shacklesR shacklesL'), ('Box09', 'clamps hitch')) for q in qs.split()}}
INSIDE_OUT = {'Mesh01__skin': -1, 'Mesh02__lip': -1, 'Mesh01__bonnet': -1, 'Mesh02__lining': 1, 'DOOR00__card': 1, 'DOOR01__card': 1}
FLAT = ('skin', 'bonnet', 'panel', 'wing', 'lining', 'card', 'lip', 'kick', 'floor', 'rearwall', 'back', 'canvas', 'front', 'apron', 'disc', 'plate', 'sheet')
CURVED = {'Mesh01__skin': 'cab', 'DOOR00__panel': 'cab', 'DOOR01__panel': 'cab', 'Mesh01__bonnet': 'cab', 'Mesh03__wing': 'L', 'Mesh10__wing': 'R'}
opel.CURVED = CURVED
METAL = np.array((0.001, 0.001, 0.001))
_SKIN = {}


def source_of(frame):
    if frame in j.WHEELS:
        return j.WHEELS[frame][0], j.half_turn(j.WHEELS[frame][1]), None
    if frame == 'Cylinder05':                           # stands across, its outside to the cab
        return 'SPARE', np.array(((0.0, 0, -1), (0, 1, 0), (1, 0, 0))), SPARE
    return frame, np.eye(3), None if frame == 'SWHEEL' else 'vehicle'


j.source_of = source_of


def direction(name):
    """A tree of the true surface's points and their normals (Blender's axes): the skin of cab and bonnet, or a wing."""
    if name not in _SKIN:
        G = shape.skin(862, shape.FRONT_Z, 260, 90) if name == 'cab' else shape.wing(110, 60) * np.array((1 if name == 'R' else -1, 1, 1))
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
    tree, N = direction(CURVED.get(part, 'cab'))
    bm = bmesh.new()
    bm.from_mesh(o.data)

    def seen(c):                                        # its inside is seen at the windscreen's foot, behind the doors and through the grille
        return part == 'Mesh01__skin' and lv < 2 and (1.66 < c.x < 2.06 and c.z > 1.42 or c.x < 0.93 and abs(c.y) > 0.65)
    gone = [f for f in bm.faces if which * f.normal.dot(Vector(N[tree.find(f.calc_center_median())[1]])) > 0.6 and not (which < 0 and seen(f.calc_center_median()))]
    bmesh.ops.delete(bm, geom=gone, context='FACES')
    bm.to_mesh(o.data)
    bm.free()


def lugs(name):
    """The bars of the tread on both shoulders, six points each: Sculta makes closed solids only."""
    V, F, UV = [], [], []
    count, half = 24, 0.0245
    for s in (1, -1):
        for i in range(count):
            t = 2 * math.pi * (i + (0.5 if s > 0 else 0)) / count
            u, v = np.array((math.cos(t), math.sin(t))), np.array((-math.sin(t), math.cos(t)))
            k = len(V)
            for q, (r, w, lean) in enumerate(((0.4330, 0.1090, 0.0), (0.4690, 0.0960, 0.006), (0.4693, 0.0080, 0.034))):
                for e in (-1, 1):
                    z, y = u * r + v * (e * half * (1.12, 1.0, 0.85)[q] + s * lean)
                    z, y = z * r / math.hypot(z, y), y * r / math.hypot(z, y)      # on the circle: the game takes the wheel's size from its highest corner
                    V.append((z, s * w, y))             # the wheel's outside is Blender's +y
                    UV.append((q * 0.075, e * half + s * lean))
            F += [(k, k + 1, k + 3, k + 2), (k + 2, k + 3, k + 5, k + 4), (k, k + 2, k + 4), (k + 1, k + 5, k + 3)]
    return opel.solid_blocks(name, V, F, UV)


def parts_of(a, lv, folder, tag=''):
    """The parts of one level as Blender objects, x ahead, y left, z up, in metres; the moving ones beside the vehicle, the levels side by side."""
    glb = os.path.join(folder, '%s_%d.glb' % (tag or 'bedford', lv))
    if os.path.exists(glb):
        os.remove(glb)
    code, said = sculta.run(shape.text(lv), glb)
    if code or not os.path.exists(glb):
        raise SystemExit(said)
    bpy.ops.import_scene.gltf(filepath=glb)
    if lv == 0:
        lugs('WHEEL__lugs')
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
        if part in INSIDE_OUT and (lv < 3 or part == 'Mesh01__bonnet'):       # (the farthest cab has no lining: its skin keeps both sides)
            one_side(o, INSIDE_OUT.get(part, -1))
        if part.split('__')[1] in FLAT:
            opel.opened(o)
        shift = Matrix.Translation((j.AWAY * (1 + j.MOVING.index(frame)), 0, 0)) if frame in j.MOVING else Matrix()
        o.data.transform(Matrix.Translation((0, j.AWAY * lv, 0)) @ shift)
        out.append(o)
    return out


def laid_out(a, o, names, which):
    """Kept for the stage "model" and for --repaint."""
    work = os.path.join(os.path.abspath(a.out), 'work')
    np.save(os.path.join(work, which + '.npy'), [j.arrays(o, names)], allow_pickle=True)
    o['names'] = json.dumps(names)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(work, which + '.blend'))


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
    name = 'cla_bedoyd' if which == 'wreck' else 'la_bedoyd' + SETS[which]
    px = j.finish(px, have, have, name, BRIGHT[which])
    b.save_bmp(px, os.path.join(a.out, 'Maps', name + '.bmp'))
    if a.maps and more == 1:
        surface(o, used, keep, os.path.join(a.out, 'Maps', name))


def surface(o, used, keep, path):
    """PATH_normal.dds and PATH_specular.dds from what `painted` kept: relief in metres, the highlight's colour and its gloss (0 to 1)."""
    size = used.shape[0]
    q = np.zeros((size, size, 5), 'f4')
    q[used] = np.concatenate((keep['relief'][:, None], keep['light'], keep['gloss'][:, None]), 1)
    q = b.bled(q, used, 4)                              # (a step at a piece's end would be a slope)
    own, _ = surface_maps.frames(o, size)
    bent = surface_maps.bend(o, own[..., :3], q[..., 0]) * used[..., None]
    every = b.bled(np.concatenate((bent, q[..., 1:]), 2), used, 12)
    surface_maps.save(path, every[..., :2], np.clip(every[..., 2:5], 0, 1), np.clip(every[..., 5], 0, 1))
    print('%s: highlight %.2f, gloss %.2f, bent %.0f%% of the texels by more than 5 degrees' % (
        os.path.basename(path), q[used][:, 1:4].mean(), q[used][:, 4].mean(), 100 * (np.hypot(*bent[used].T) > 0.087).mean()))


def buckled(o):
    """What the fire leaves: sheets that have warped, the roof sunk in, the boards out of line."""
    frame = o['part'].split('__')[0]
    if frame in j.MOVING:
        return
    side = j.AWAY * o['level']
    P = np.array([v.co for v in o.data.vertices])
    P[:, 1] -= side
    up = np.clip((P[:, 2] - 0.55) / 0.4, 0, 1)
    d = np.stack([paint.noise(P, 2.4, 30 + i) - 0.5 for i in range(3)], 1) * 0.13 + np.stack([paint.noise(P, 7, 40 + i) - 0.5 for i in range(3)], 1) * 0.04
    P += d * up[:, None]
    roof = np.clip((P[:, 2] - 2.00) / 0.12, 0, 1) * (P[:, 0] > 0.80) * np.exp(-((P[:, 0] - 1.25) / 0.45) ** 2 - (P[:, 1] / 0.55) ** 2)
    P[:, 2] -= 0.11 * roof
    hood = np.clip((P[:, 2] - 1.32) / 0.1, 0, 1) * np.exp(-((P[:, 0] - 2.35) / 0.35) ** 2 - (P[:, 1] / 0.35) ** 2)
    P[:, 2] += 0.035 * hood
    P[:, 1] += side
    o.data.vertices.foreach_set('co', P.ravel())


def for_lorry(arrays):
    """The arrays under the names of the source's frames: one wheel for four places and the spare, which has no drum."""
    out = {}
    for (frame, lv), (V, F) in arrays.items():
        for to in {'WHEEL': ('FWHEEL', 'SPARE'), 'DRUM': ('FWHEEL',)}.get(frame, (frame,)):
            if (to, lv) in out:
                V0, F0 = out[to, lv]
                out[to, lv] = np.concatenate((V0, V)), np.concatenate((F0, F + len(V0)))
            else:
                out[to, lv] = V, F
    return out


def turned_down(q, angle):
    """The turn q (x, y, z, w) with `angle` more about x, before it."""
    s, c = math.sin(angle / 2), math.cos(angle / 2)
    return s, 0.0, 0.0, c


def donor_of(a):
    donor = h.load(os.path.join(a.game, MODEL + '.4ds'))
    world = vehicle_check.VehicleChecker.matrices(donor['frames'])
    for i, f in enumerate(donor['frames']):
        x, y, z = f['pos']
        if f['name'] in LAMPS:                          # (the projector that the headlamps hang on looks down by a few degrees)
            axes, at = np.array(world[f['parent'] - 1][0]), np.array(world[f['parent'] - 1][1])
            f['pos'] = tuple(float(v) for v in (np.array(LAMPS[f['name']]) - at) @ np.linalg.inv(axes))
        if f['name'] in UP:
            f['pos'] = (x, y + UP[f['name']], z)
        if f['name'] == 'SWHEEL':
            f['pos'] = tuple(float(q + new / 1e3 - old) for q, new, old in zip(f['pos'], shape.WHEEL_AT, world[i][1]))
            f['rot'] = (-math.sin(shape.WHEEL_TILT / 2), 0.0, 0.0, math.cos(shape.WHEEL_TILT / 2))
        if f['name'] == 'EXHAUST00':                    # to the left now
            f['rot'] = tuple(-v if k == 1 else v for k, v in enumerate(f['rot']))
        if f['name'] == 'SPECCOLL01':                   # what shots and soldiers meet: the cab and the tilt are higher than the game's
            f['pos'], f['scale'] = (x, y + 0.085, z), (0.84, f['scale'][1] + 0.085, f['scale'][2])
        if f['name'] == 'SPECCOLL02':
            f['pos'], f['scale'] = (x, y + 0.115, z), (1.07, f['scale'][1] + 0.115, f['scale'][2])
    # A whole axle is put at the right wheel and stretched to the left one as soon as the game runs (C_Vehicle::UpdateStruts). Placed so here, the mesh, which is made
    # for its place, fits then too.
    world = vehicle_check.VehicleChecker.matrices(donor['frames'])
    at = {f['name']: world[i][1] for i, f in enumerate(donor['frames']) if f['name'] in j.WHEELS}
    for f in donor['frames']:
        if f['name'] in ('AXIS00', 'AXIS01'):
            assert '[' not in f['params']                # (an offset would count too)
            left, right = at['WHL' + f['name'][4:]], at['WHR' + f['name'][4:]]
            f['pos'], f['scale'] = tuple(float(v) for v in right), (1.0, 1.0, math.dist(left, right))
    return donor, vehicle_check.VehicleChecker.matrices(donor['frames'])


def assembled(a):
    donor, world = donor_of(a)
    n, plain = len(donor['materials']), opel.solid(donor)
    donor['materials'] += [b.textured(plain, 'la_bedoyd%s.bmp' % s) for s in SETS.values()]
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
    donor['materials'].append(b.textured(opel.solid(donor), 'cla_bedoyd.bmp'))
    material = len(donor['materials'])
    mine = for_lorry({k: v for k, v in np.load(os.path.join(a.out, 'work', 'wreck.npy'), allow_pickle=True)[0].items() if k[0] != 'Box04'})      # the tilt is burnt, its hoops stand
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
    """The game's own hit zones, moved to where this lorry's cab, tilt and tanks are; the two seats in the cab with them."""
    m = h.load(os.path.join(a.game, 'DM%s.4ds' % MODEL))
    # heights of the game's boxes, and this lorry's: underside, the bonnet's front and rear end, roof; floor, canvas; frame, floor
    cab, tilt, box = ((0.51, 1.28, 1.47, 2.04), (0.63, 1.31, 1.51, 2.14)), ((1.04, 3.11), (1.14, 3.08)), ((0.51, 1.04), (0.62, 1.14))
    world = vehicle_check.VehicleChecker.matrices(m['frames'])
    for i, f in enumerate(m['frames']):
        name = f['name']
        if name in ('SEAT00', 'SEAT01'):
            f['pos'] = (f['pos'][0], f['pos'][1] + CAB_UP, f['pos'][2])
        if not name.startswith('D_ZONE'):
            continue
        k = int(name[6:])
        tall = cab if k in (0, 3, 4, 5, 6, 7, 8, 9, 24, 25) else tilt if k in (2, 11, 12, 13, 14, 15, 20, 21, 22, 23) else box
        across = (0.722, 0.835) if tall is cab else (1.002, 1.085)
        for l in f['lods']:                             # (the corners themselves are moved: the frames stay)
            V = np.frombuffer(l['vertices'], '<f4').reshape(-1, 8).copy()
            axes, place = np.array(world[i][0]), np.array(world[i][1])
            Q = V[:, :3] @ axes + place
            Q[:, 1] = np.interp(Q[:, 1], *tall)
            Q[:, 0] *= across[1] / across[0]
            V[:, :3] = (Q - place) @ np.linalg.inv(axes)
            l['vertices'] = V.astype('<f4').tobytes()
    h.save(m, os.path.join(a.out, 'Models', 'DM%s.4ds' % MODEL))


def group_of(o):
    frame = o['part'].split('__')[0]
    if frame in BED:
        return 'bed'
    return 'body' if o['paint'] in ('Paint', 'Plate') and frame not in j.MOVING else 'mech'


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
        parts = j.seen_only(parts)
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
        lost = ('lens', 'glass', 'bead', 'pane', 'rope', 'cap', 'capR', 'glassR', 'glassL', 'maskR', 'maskL', 'slitR', 'slitL', 'mirrorL', 'mirrorR', 'runners', 'post', 'steering', 'bearers', 'cross', 'battery', 'braces', 'clamps', 'springR', 'springL', 'tailR', 'tailL', 'frontposts', 'kick', 'gutter', 'hinge', 'roofstrip', 'screenframeR', 'screenframeL', 'cushion', 'back', 'step', 'cotters')
        left = []                                       # near by the big sheets of level 1, and the rest of level 2: 8,000 vertices
        for lv, take in ((1, lambda p: p in SHEETS), (2, lambda p: p not in SHEETS), (2, None), (3, None)):
            for o in parts_of(a, lv, work, 'w'):
                part = o['part']
                if o['paint'] == 'Glass' or part.startswith('Box04') or part.split('__')[1] in lost and part != 'Mesh02__back' or take and not take(part):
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
