"""Builds the Opel Admiral of 1937, la_OpelAdmir: a new staff car on the frames of the game's Citroen 11, its wreck, its shadow and its hit zones.

    SCULTA_EXE=.../sculta blender -b --factory-startup -P tools/build_admiral.py -- --game MODELS --out DIR [--stage body,inside,mech,far,wreck,model] [--draft] [--no-maps]

--game    the game's la_citroen.4ds and DMla_citroen.4ds (those of Patch.dta: the game loads them)
--out     gets Models/la_OpelAdmir.4ds, cla_OpelAdmir.4ds, DMla_OpelAdmir.4ds, sla_OpelAdmir.6ds and Maps/: la_opeladmb.bmp (body, wings, plates, flags), la_opeladmi.bmp (cabin),
          la_opeladmm.bmp (chrome, wheels, mechanics), la_opeladml.bmp (levels 1 to 3), cla_opeladm.bmp (the wreck); the first three also with the normal and specular maps
          that OpenHD2 reads (_normal.dds, _specular.dds)

The shape is in admiral_source.py, admiral_parts.py and admiral_inside.py, the paint in admiral_paint.py; the steps are those of build_l3000.py. All stages but the last can run
at once. The game has no such car, so nothing of it is replaced. Axles, seats, controls, lamps and boxes stand where this car has them (donor_of, zones).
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
import build_opel as opel           # noqa: E402    (the settings of build_jeep that these make are all replaced below)
from build_bedford import laid_out, surface      # noqa: E402
from build_chariot import halves    # noqa: E402
import build_jeep as j              # noqa: E402
import build_mg34 as b              # noqa: E402
import build_shadows                # noqa: E402
import admiral_source as shape      # noqa: E402
import hd2_4ds as h                 # noqa: E402
import paint                        # noqa: E402
import sculta                       # noqa: E402
import surf                         # noqa: E402
import vehicle_check                # noqa: E402
from admiral_paint import burnt, painted      # noqa: E402

DONOR, MODEL, NAME = 'la_citroen', 'la_OpelAdmir', 'la_opeladm'
PANES = ('Object03', 'Object11', 'Object06', 'Object020', 'Object04', 'Object05')
GLOWS_GONE = ('BILLBOARD04', 'BILLBOARD05')             # the front's orange glow: these are parking lamps
DOORS = ('DOOR00', 'DOOR01', 'DOOR02', 'DOOR03')
SIDES = ('Mesh01', 'Mesh02', 'Mesh05', 'Mesh06')
CABIN = ('sed00', 'sed03', 'sed04', 'SWHEEL', 'sajtr', 'pedals', 'pedals05', 'pedals06', 'Plech01', 'Mesh03')

# ---- where the frames stand, in metres: moved (all hang on BODY, which is not turned), or put at a place in the car
UP, ON = shape.UP / 1e3, shape.AHEAD / 1e3
MOVED = {**{f: (0, UP, ON) for f in ('SEAT00', 'SEAT01', 'SWHEEL', 'pedals', 'pedals05', 'pedals06', 'sajtr', 'sed00', 'sed03', 'Plech01')},
         **{f: (0, UP, -0.08) for f in ('SEAT02', 'SEAT03', 'sed04')}, 'Mesh03': (0, 0.10, 0), 'telo': (0, 0.10, 0),
         'DOOR00': (-0.10, 0.10, 0.05), 'DOOR01': (0.10, 0.10, 0.05), 'DOOR02': (0.10, 0.10, 0.12), 'DOOR03': (-0.10, 0.10, 0.12)}
_A, _R = shape.AXLE / 1e3, shape.REAR_AXLE / 1e3
PLACED = {'AI00': (0, 0.212, 2.42), 'AI01': (0, 0.216, -2.83), 'EXHAUST00': (0.264, 0.250, -2.665), 'SMOKE_MOTOR': (0, 0.95, 1.70), 'PROJECTOR00': (0, 0.870, 1.50),
          'Blinkr02': (0.606, 0.760, -2.094), 'Blinkr03': (-0.606, 0.760, -2.094), 'blinkr01': (0.624, 0.687, 2.112), 'blinkr00': (-0.624, 0.687, 2.112),
          'Object01': (0.378, 0.861, 2.083), 'Object02': (-0.378, 0.861, 2.083), 'Mesh02': (0.60, 0.60, _A), 'Mesh05': (-0.60, 0.60, _A), 'Mesh06': (0.60, 0.60, _R), 'Mesh01': (-0.60, 0.60, _R),
          'Loft06': (0, 0.414, 2.30), 'Loft05': (0, 0.430, -2.75), 'Rectangle01': (0, 0.416, 2.35), 'Rectangle02': (0, 0.546, -2.52), 'Cylinder10': (0.80, 1.262, 0.658), 'Cylinder13': (-0.80, 1.262, 0.658),
          'Object03': (0, 1.35, 0.62), 'Object11': (0, 1.38, -1.50), 'Object020': (0.70, 1.32, 0.15), 'Object06': (-0.70, 1.32, 0.15), 'Object04': (0.70, 1.32, -0.70), 'Object05': (-0.70, 1.32, -0.70),
          'DWHL00': (-0.576, 0.365, _A), 'DWHR00': (0.576, 0.365, _A), 'DWHL01': (-0.576, 0.365, _R), 'DWHR01': (0.576, 0.365, _R),
          'WHL00': (-0.668, 0.365, _A), 'WHR00': (0.668, 0.365, _A), 'WHL01': (-0.668, 0.365, _R), 'WHR01': (0.668, 0.365, _R)}
# What soldiers, shots and other vehicles meet: (left, right), (lower, upper), (rear, front)
BOXES = {'CENTRE': ((-0.90, 0.90), (0.15, 1.63), (-2.83, 2.35)),
         'SPECCOLL00': ((-0.87, 0.87), (0.20, 1.12), (0.72, 2.34)), 'SPECCOLL01': ((-0.80, 0.80), (0.25, 1.63), (-1.00, 0.72)), 'SPECCOLL02': ((-0.85, 0.85), (0.25, 1.60), (-1.52, -1.00)),
         'SPECCOLL03': ((-0.85, 0.85), (0.20, 1.05), (-2.80, -1.52)),
         'BODYCOLB00': ((-0.87, 0.87), (0.20, 1.12), (0.72, 2.34)), 'BODYCOLB01': ((-0.80, 0.80), (0.25, 1.60), (-1.00, 0.72)), 'BODYCOLB02': ((-0.85, 0.85), (0.20, 1.50), (-2.80, -1.00))}
# The corners of the Citroen's hit zones from the side (z, y) and where this car has them, with the half width there
CORNERS = (((-2.23, 0.18), (-2.52, 0.36), 0.66), ((-1.87, 0.85), (-2.00, 1.01), 0.68), ((-1.56, 0.90), (-1.60, 1.27), 0.70), ((-1.52, 0.90), (-1.60, 1.27), 0.70), ((-1.32, 1.43), (-1.22, 1.555), 0.72),
           ((0.31, 1.44), (0.49, 1.535), 0.70), ((0.50, 1.05), (0.69, 1.205), 0.70), ((0.58, 0.18), (0.70, 0.32), 0.74), ((1.81, 0.99), (2.07, 1.075), 0.46), ((2.05, 0.18), (2.24, 0.34), 0.48))
METRES = (14.0, 28.0, 55.0, 0.0)                        # up to where each level is drawn
SETS = {'body': 'b', 'inside': 'i', 'mech': 'm', 'far': 'l'}
SIZES = {'body': 2048, 'inside': 2048, 'mech': 2048, 'far': 2048, 'wreck': 1024}
BRIGHT = {'body': None, 'inside': None, 'mech': None, 'far': None, 'wreck': 0.080}

j.MENDED = True
j.MOVING = ('WHEEL', 'SWHEEL')                          # these stand apart: they throw no shade on the rest
j.WHEELS = {'WHL00': 0, 'WHL01': 0, 'WHR00': 180, 'WHR01': 180}
j.MIDDLE = -0.100
j.SHARP = 62

EDGELESS = ('telo__skin', *['%s__panel' % f for f in DOORS])
TRIM = ('telo__belt', 'telo__louvres', *['%s__frame' % f for f in DOORS])

def sloped(degrees):
    """halves() along the normal of a pane that leans back by so much: seen from straight ahead its frame would fold onto itself."""
    flat, turn = halves(0), Matrix.Rotation(math.radians(degrees), 4, 'Y')

    def go(o):
        o.data.transform(turn)
        flat(o)
        o.data.transform(turn.inverted())
    return go


# Thin rods and small things, by Blender's axis that they are flattened along, their back beside their front
_ALL = lambda q, frames: ' '.join('%s__%s' % (f, x) for f in frames for x in q.split()) + ' '      # noqa: E731
HALVES = {1: _ALL('wood handle boss inside knob piping quarter', DOORS) + _ALL('trim staff', SIDES)
             + 'telo__gutter telo__hinges telo__catches telo__rails Object01__case Object02__case WHEEL__cap WHEEL__disc pedals__arm pedals05__arm pedals06__arm sajtr__lever sajtr__brake Mesh03__straps Mesh03__strapends',
          0: 'Loft05__blade Loft06__blade Object01__ring Object02__ring Object01__lens Object02__lens Cylinder10__mirror Cylinder13__mirror Cylinder10__glass Cylinder13__glass telo__grillesides telo__lidhinges telo__ring telo__lidhandle telo__wiperarms telo__wipers '
             'Loft05__horns Loft06__horns Loft05__clasps Loft06__clasps Rectangle01__rim Rectangle01__screws Rectangle02__rim Rectangle02__stays Object01__fit Object02__fit Blinkr02__ring Blinkr03__ring '
             'Mesh03__knobs Mesh03__ribs Mesh03__tell Mesh03__tellring Mesh03__speedoring Mesh03__gaugesring Mesh03__badgering Mesh03__stalk Mesh03__stalkknob Mesh03__mirrorarm Mesh03__moulding '
             'Cylinder10__arm Cylinder13__arm SWHEEL__spokes telo__semaphoreR telo__semaphoreL',
          2: 'Mesh03__bows Mesh03__footrail Mesh03__visorrods telo__rib telo__ornament telo__under telo__arms telo__dampers Loft05__irons Loft06__irons'}
PLAIN = {1: ' '.join(TRIM), 0: 'telo__bars'}                # these show one side only
TURNED = ('WHEEL__tire', 'WHEEL__rim')
j.LAYOUTS = {'SWHEEL__rim': lambda o: j.round_about(o, 0, 0.194), **{p: lambda o: j.round_about(o, 1) for p in TURNED}, **{p: halves(k) for k, q in HALVES.items() for p in q.split()}, 'telo__screenframe': sloped(27.3), 'telo__screenbar': sloped(27.3), 'telo__backframe': sloped(-38.5), 'telo__backbar': sloped(-38.5),
             **{p: opel.pressed(k) for k, q in PLAIN.items() for p in q.split()}}
j.ROUND = TURNED + ('telo__screenframe', 'telo__backframe') + tuple(p for q in HALVES.values() for p in q.split() if p.split('__')[1] not in ('ribs', 'under', 'irons', 'fit', 'quarter', 'blade', 'ring', 'lens', 'glass', 'disc')) + TRIM + ('telo__bars',)
LOW = 'floor wellR wellL cradle arms exhaust silencer under dampers propshaft tank engine brakes irons'
j.TEXELS = {**{'telo__' + x: 0.35 for x in LOW.split()}, 'Loft05__irons': 0.35, 'Loft06__irons': 0.35, 'AXIS00__shafts': 0.35, 'AXIS01__beam': 0.35, 'AXIS01__diff': 0.35,
            'telo__grilleback': 0.3, 'telo__bars': 0.7, 'telo__louvreback': 0.5, 'telo__boards': 0.5, 'telo__name': 2.2, 'WHEEL__drum': 0.3, 'WHEEL__disc': 1.3, 'WHEEL__tire': 1.3, 'WHEEL__cap': 1.6,
            'Mesh02__flag': 1.5, 'Mesh05__flag': 1.5, 'Rectangle01__plate': 1.8, 'Rectangle02__plate': 1.6, 'Object01__lens': 1.6, 'Object02__lens': 1.6, 'telo__nose': 1.2,
            'Mesh03__speedo': 5.0, 'Mesh03__gauges': 5.0, 'Mesh03__clock': 4.5, 'Mesh03__fuel': 4.0, 'Mesh03__badge': 3.0, 'SWHEEL__dial': 2.0, 'Mesh03__dash': 1.3, 'Mesh03__centre': 1.5,
            'Mesh03__lining': 0.7, 'Mesh03__rearwall': 0.6, 'Mesh03__kick': 0.7, 'Mesh03__scuttle': 0.4, 'Plech01__floor': 0.7, 'sed04__sides': 0.6, **{'Mesh03__lip%d' % i: 0.3 for i in range(4)}}
# Sides of a skin that nothing sees: the inside of the body behind its lining, the outside of the lining
INSIDE_OUT = {'telo__skin': -1, 'Mesh03__lining': 1, 'Mesh03__kick': 1, **{'%s__card' % f: 1 for f in DOORS}}
FLAT = ('skin', 'panel', 'wing', 'lining', 'card', 'kick', 'floor', 'dash', 'nose', 'rearwall', 'scuttle', 'grilleback', 'cushion', 'back', 'plate', 'pocket', 'flag', 'name', 'louvreback', 'lip0', 'lip1', 'lip2', 'lip3')
CURVED = {'telo__skin': 'body', **{'%s__panel' % f: 'body' for f in DOORS}, **{'%s__wing' % f: f for f in SIDES}}
opel.CURVED, opel.BACKED, opel.SHIFT = CURVED, (), 0.0
METAL = np.array((0.001, 0.001, 0.001))
_SKIN = {}


def source_of(frame):
    if frame in j.WHEELS:
        return 'WHEEL', j.half_turn(j.WHEELS[frame]), None
    return frame, np.eye(3), None if frame == 'SWHEEL' else 'vehicle'


j.source_of = source_of


def direction(name):
    """A tree of the true surface's points and their normals (Blender's axes): the body's skin, or a wing."""
    if name not in _SKIN:
        if name == 'body':
            G = shape.skin(shape.NOSE, shape.TAIL, 260, 70)
        else:
            G = shape.net(shape.FRONT if name in ('Mesh02', 'Mesh05') else shape.REAR, 90, 60) * np.array((1 if name in ('Mesh02', 'Mesh06') else -1, 1, 1))
        N = shape.pushed(G, 1.0) - G
        P, N = opel.turned(G) * METAL, opel.turned(N)
        t = KDTree(len(P))
        for i, p in enumerate(P):
            t.insert(p, i)
        t.balance()
        _SKIN[name] = t, N
    return _SKIN[name]


opel.direction = direction


def bare(o):
    """Takes away what closes a sheet or a bead behind its visible face: the edges in the doors' 3 mm gaps, the undersides of trim. Those of the windscreen's and the rear window's
    openings stay, one sees them from the seats."""
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(o.data)
    gone = []
    for f in bm.faces:
        p, n = f.calc_center_median(), f.normal
        if o['part'] in EDGELESS:
            tree, N = direction('body')
            out = n.dot(Vector(N[tree.find(p)[1]]))
            if out < 0.5 and not (abs(p.y) < 0.63 and p.z > 1.14):
                gone.append(f)
        elif n.y * math.copysign(1, p.y) < -0.25:
            gone.append(f)
    bmesh.ops.delete(bm, geom=gone, context='FACES')
    bm.to_mesh(o.data)
    bm.free()


def one_side(o, which):
    """Takes away the faces that look inwards (-1) or outwards (1)."""
    import bmesh
    tree, N = direction(CURVED.get(o['part'], 'body'))
    bm = bmesh.new()
    bm.from_mesh(o.data)
    gone = [f for f in bm.faces if which * f.normal.dot(Vector(N[tree.find(f.calc_center_median())[1]])) > 0.6]
    bmesh.ops.delete(bm, geom=gone, context='FACES')
    bm.to_mesh(o.data)
    bm.free()


def parts_of(a, lv, folder, tag=''):
    """The parts of one level as Blender objects, x ahead, y left, z up, in metres; the moving ones beside the car, the levels side by side."""
    glb = os.path.join(folder, '%s_%d.glb' % (tag or 'admiral', lv))
    if os.path.exists(glb):
        os.remove(glb)
    code, said = sculta.run(shape.text(lv), glb)
    if code or not os.path.exists(glb):
        raise SystemExit(said)
    bpy.ops.import_scene.gltf(filepath=glb)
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
        if part in INSIDE_OUT or lv > 1 and part in CURVED:
            one_side(o, INSIDE_OUT.get(part, -1))
        if part in EDGELESS or part in TRIM:
            bare(o)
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
    name = 'c' + NAME if which == 'wreck' else NAME + SETS[which]
    px = j.finish(px, have, have, name, BRIGHT[which])
    b.save_bmp(px, os.path.join(a.out, 'Maps', name + '.bmp'))
    if a.maps and more == 1:
        surface(o, used, keep, os.path.join(a.out, 'Maps', name))


def buckled(o):
    """What the fire leaves: sheets that have warped, the roof sunk in, the bonnet sprung."""
    if o['part'].split('__')[0] in j.MOVING:
        return
    side = j.AWAY * o['level']
    P = np.array([v.co for v in o.data.vertices])
    P[:, 1] -= side
    up = np.clip((P[:, 2] - 0.38) / 0.4, 0, 1)
    d = np.stack([paint.noise(P, 3.0, 30 + i) - 0.5 for i in range(3)], 1) * 0.11 + np.stack([paint.noise(P, 8, 40 + i) - 0.5 for i in range(3)], 1) * 0.035
    P += d * up[:, None]
    roof = np.clip((P[:, 2] - 1.42) / 0.15, 0, 1) * np.exp(-((P[:, 0] + 0.35) / 0.60) ** 2 - (P[:, 1] / 0.50) ** 2)
    P[:, 2] -= 0.10 * roof
    hood = np.clip((P[:, 2] - 1.02) / 0.1, 0, 1) * np.exp(-((P[:, 0] - 1.35) / 0.40) ** 2 - (P[:, 1] / 0.28) ** 2)
    P[:, 2] += 0.035 * hood
    P[:, 1] += side
    o.data.vertices.foreach_set('co', P.ravel())


def donor_of(a):
    donor = h.load(os.path.join(a.game, DONOR + '.4ds'))
    F = donor['frames']
    names = {f['name'] for f in F}
    missing = [f for f in (*MOVED, *PLACED, *BOXES) if f not in names]
    assert not missing, (missing, 'this is not the la_citroen of Patch.dta')
    for f in F:                                         # (a frame comes after the one it hangs on)
        name = f['name']
        if name in MOVED:
            f['pos'] = tuple(float(v + d) for v, d in zip(f['pos'], MOVED[name]))
        if name in PLACED or name in BOXES:
            world = vehicle_check.VehicleChecker.matrices(F)
            axes, at = (np.array(v) for v in world[f['parent'] - 1]) if f['parent'] else (np.eye(3), np.zeros(3))
            to = np.array(PLACED[name]) if name in PLACED else np.array(BOXES[name]).mean(1)
            f['pos'] = tuple(float(v) for v in (to - at) @ np.linalg.inv(axes))
        if name in BOXES:
            size = abs(np.frombuffer(f['bbox'], '<f4')[0])
            f['scale'] = tuple(float((q[1] - q[0]) / 2 / size) for q in BOXES[name])
    beam(donor)
    F = donor['frames']
    # A whole axle is put at the right wheel and stretched to the left one as soon as the game runs (C_Vehicle::UpdateStruts). Placed so here, the mesh, which is made
    # for its place, fits then too.
    at = {f['name']: F[f['parent'] - 1]['pos'] for f in F if f['name'] in j.WHEELS}
    for f in F:
        if f['name'] in ('AXIS00', 'AXIS01'):
            assert '[' not in f['params']                # (an offset would count too)
            left, right = at['WHL' + f['name'][4:]], at['WHR' + f['name'][4:]]
            f['pos'], f['scale'] = tuple(right), (1.0, 1.0, math.dist(left, right))
    return donor, vehicle_check.VehicleChecker.matrices(F)


def beam(donor):
    """The two headlamps below the PROJECTOR, where they stand: the game makes a beam only for one with exactly two lamps below it, and Patch.dta's la_citroen has them on the
    headlamps' meshes (build_citroen.py)."""
    F = donor['frames']
    world = vehicle_check.VehicleChecker.matrices(F)
    at = next(i for i, f in enumerate(F) if f['name'] == 'PROJECTOR00')
    lamps = [i for i, f in enumerate(F) if f['name'].startswith('LIGHTRE')]
    moved = [i for i, f in enumerate(F) if i in lamps or f['parent'] - 1 in lamps]
    assert len(lamps) == 2
    back = np.linalg.inv(np.array(world[at][0]))
    for i in lamps:
        axes = np.array(world[i][0]) @ back
        size = np.linalg.norm(axes, axis=1)
        turn = Matrix((axes / size[:, None]).tolist()).to_quaternion()                # (as the file turns)
        F[i].update(parent=at + 1, scale=tuple(size.tolist()), rot=(turn.x, turn.y, turn.z, turn.w), pos=tuple(((np.array(world[i][1]) - np.array(world[at][1])) @ back).tolist()))
    assert not any(f.get('instance') for f in F)
    order = [i for i in range(at + 1) if i not in moved] + moved + [i for i in range(at + 1, len(F)) if i not in moved]       # (a frame comes after the one it hangs on)
    new = {o: n for n, o in enumerate(order)}
    for f in F:
        f['parent'] = new[f['parent'] - 1] + 1 if f['parent'] else 0
    donor['frames'] = [F[i] for i in order]
    now = vehicle_check.VehicleChecker.matrices(donor['frames'])
    for o, n in new.items():                            # nothing has moved
        assert np.allclose(world[o][0], now[n][0], atol=1e-4) and np.allclose(world[o][1], now[n][1], atol=1e-4), F[o]['name']


def assembled(a):
    donor, world = donor_of(a)
    n, plain = len(donor['materials']), opel.solid(donor)
    donor['materials'] += [b.textured(plain, '%s%s.bmp' % (NAME, s)) for s in SETS.values()]
    work = os.path.join(a.out, 'work')
    sets = [(np.load(os.path.join(work, s + '.npy'), allow_pickle=True)[0], n + 1 + i) for i, s in enumerate(SETS)]
    m = j.assembled(donor, sets, world, METRES, PANES, 1.0)
    panes = np.load(os.path.join(work, 'panes.npy'), allow_pickle=True)[0]
    for i, (f, old) in enumerate(zip(m['frames'], donor['frames'])):
        if f['name'] in PANES:
            V, F = panes[f['name']]
            v, q = j.packed(V, F, place=world[i])
            f['lods'] = [{'distance': 0.0, 'unk': 0, 'vertices': v, 'groups': [{'faces': q, 'material': old['lods'][0]['groups'][0]['material']}]}]
        elif f['name'] in GLOWS_GONE:
            f['lods'] = [j.tiny(1)]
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
    donor['materials'].append(b.textured(opel.solid(donor), 'c%s.bmp' % NAME))
    material = len(donor['materials'])
    mine = np.load(os.path.join(a.out, 'work', 'wreck.npy'), allow_pickle=True)[0]
    have = {k[0] for k in mine}
    gone = [f['name'] for f in donor['frames'] if f.get('lods') and source_of(f['name'])[0] not in have and not f['name'].startswith('BILLBOARD')]
    m = j.assembled(donor, [(mine, material)], world, (0, 18.0, 38.0, 0.0), tuple(gone), 1.0)
    for f in m['frames']:
        if f['name'] in gone:                           # each with a material of its own: a pane that cracks changes its material's texture
            m['materials'].append(dict(m['materials'][material - 1]))
            f['lods'] = [j.tiny(len(m['materials']))]
    m = h.without_unused_materials(j.meshes_only(m))
    print('c' + MODEL, 'gone:', gone)
    j.report(m)
    h.save(m, os.path.join(a.out, 'Models', 'c' + MODEL + '.4ds'))


def zones(a):
    """The Citroen's hit zones with their corners moved to where this car has them (CORNERS); the seats' boxes with the seats."""
    m = h.load(os.path.join(a.game, 'DM%s.4ds' % DONOR))
    world = vehicle_check.VehicleChecker.matrices(m['frames'])
    old = np.array([q[0] for q in CORNERS])
    for i, f in enumerate(m['frames']):
        name = f['name']
        if name.startswith('SEAT'):
            f['pos'] = tuple(float(v + d) for v, d in zip(f['pos'], MOVED[name]))
        if name == 'PARTICLE':
            f['pos'] = tuple(float(v + d) for v, d in zip(f['pos'], (0, 0.15, 0.22)))
        if name.startswith('D_ZONE') or name == 'EXPL_D00':
            for l in f['lods']:                         # (the corners themselves are moved: the frames stay)
                V = np.frombuffer(l['vertices'], '<f4').reshape(-1, 8).copy()
                axes, place = np.array(world[i][0]), np.array(world[i][1])
                Q = V[:, :3] @ axes + place
                if name == 'EXPL_D00':
                    Q[:, 0] = np.interp(Q[:, 0], (-0.58, 0.60), (-0.70, 0.70))
                    Q[:, 1] = np.interp(Q[:, 1], (0.21, 1.03), (0.33, 1.11))
                    Q[:, 2] = np.interp(Q[:, 2], (0.48, 2.00), (0.70, 2.22))
                else:
                    for q in Q:
                        far = np.hypot(*(old - q[[2, 1]]).T)
                        k = int(far.argmin())
                        assert far[k] < 0.03, (name, q)
                        q[:] = np.sign(q[0]) * CORNERS[k][2], CORNERS[k][1][1], CORNERS[k][1][0]
                V[:, :3] = (Q - place) @ np.linalg.inv(axes)
                l['vertices'] = V.astype('<f4').tobytes()
    h.save(m, os.path.join(a.out, 'Models', 'DM%s.4ds' % MODEL))


def group_of(o):
    frame, piece = o['part'].split('__')
    if frame in CABIN and not piece.startswith('lip') or frame in DOORS and piece in ('card', 'wood', 'inside', 'knob', 'pocket', 'piping', 'armrest'):
        return 'inside'
    return 'body' if o['paint'] in ('Paint', 'Plate', 'Lens', 'Red', 'Flag') and frame not in j.MOVING else 'mech'


SHEETS = ('telo__skin', *['%s__panel' % f for f in DOORS], *['%s__wing' % f for f in SIDES])      # those of the wreck that are finer
LEFT = SHEETS + tuple(('%s %s' % (_ALL('cushion back', ('sed00', 'sed03', 'sed04')), 'telo__floor telo__nose telo__boards telo__wellR telo__wellL telo__engine telo__grillesides telo__rib telo__screenbar telo__backbar '
                       'Plech01__floor Mesh03__dash Mesh03__column Mesh03__rearwall Loft05__blade Loft06__blade Object01__case Object02__case SWHEEL__rim SWHEEL__spokes AXIS00__shafts AXIS01__beam '
                       'WHEEL__disc WHEEL__rim WHEEL__tire telo__cradle telo__exhaust Rectangle02__plate')).split())


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--game', required=True)
    p.add_argument('--out', required=True)
    p.add_argument('--stage', default='body,inside,mech,far,wreck,model')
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

    for which in ('body', 'inside', 'mech'):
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
        # the lining would hide the cabin's things from a view from outside: they keep all their faces
        parts = j.seen_only(parts, whole=tuple(o['part'] for o in parts if o['part'].startswith('Mesh03__')))
        # the others stay for the shade they throw
        o, names = j.together([o for o in parts if group_of(o) == which], which)
        opel.true_normals(o, names)
        j.layout(o, 0.0016)
        laid_out(a, o, names, which)
        textures(o, names, which, a, painted)
    if 'far' in a.stage:
        j.TEXELS.update({'telo__grilleback': 2.0, 'telo__louvreback': 1.6})      # their bars are only paint there
        bpy.ops.wm.read_factory_settings(use_empty=True)
        o, names = j.together(j.seen_only([o for lv in (1, 2, 3) for o in parts_of(a, lv, work, 'f') if o['paint'] != 'Glass']), 'far')
        opel.true_normals(o, names)
        j.layout(o, 0.0016)
        laid_out(a, o, names, 'far')
        textures(o, names, 'far', a, painted)
    if 'wreck' in a.stage:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        left = []                                       # near by the big sheets of level 1, and the rest of level 2: 8,000 vertices
        for lv, take in ((1, lambda p: p in SHEETS), (2, lambda p: p not in SHEETS), (2, None), (3, None)):
            for o in parts_of(a, lv, work, 'w'):
                part = o['part']
                if part not in LEFT or take and not take(part):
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
