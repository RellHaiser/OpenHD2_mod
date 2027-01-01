"""Builds the light armoured car Sd.Kfz. 222: a vehicle the game does not have, on a rig of its own, with everything that belongs to it.

    SCULTA_EXE=.../sculta blender -b --factory-startup -P tools/build_sdkfz222.py -- --game MODELS --mg34 MODS/MG34_Lafette --out DIR [--car africa]
                                                                                    [--stage body,turret,mech,far,wreck,model] [--draft] [--repaint]

--game    the unpacked game's models: only as a pattern of the file (la_puma, sla_puma, DMla_kubelEv); nothing of their meshes is used
--mg34    our MG 34 on its Lafette: Models/w_mg34Crouch.4ds and Maps/w_mg34laf.bmp
--car     europe (la_kfz222, dark yellow with camouflage), africa (la_kfz222af, sand) or grey (la_kfz222gr)
--out     gets Models/<model>.4ds, c<model>.4ds (wreck), DM<model>.4ds (hit zones), s<model>.6ds (shadow), <model>_f01_00.5DS and _f02_00.5DS (shots) and
          Maps/<model>.bmp (plates), ..t.bmp (turret and guns), ..m.bmp (inside, wheels, stowage), ..l.bmp (levels 1 to 3), c<model>.bmp, la_kfz222g.bmp (the machine gun);
          _normal.dds and _specular.dds for the first three and the machine gun

The shape is in sdkfz222_source.py, sdkfz222_parts.py and sdkfz222_outside.py, the paint in sdkfz222_paint.py; the steps are those of build_jeep.py. docs/Vehicle_Pipeline.md explains them.
"""
import argparse
import json
import math
import os
import re
import struct
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_jeep as j              # noqa: E402
import build_mg34 as b              # noqa: E402
import build_panzer3j as small      # noqa: E402  (ways to lay out bolts and round things; it sets much in build_jeep that is set anew below)
import hd2_4ds as h                 # noqa: E402
import hd2_5ds as h5                # noqa: E402
import own_shadow                   # noqa: E402
import paint                        # noqa: E402
import sculta                       # noqa: E402
import sdkfz222_paint as colours    # noqa: E402
import sdkfz222_parts as plan       # noqa: E402
import sdkfz222_source as shape     # noqa: E402
import surface_maps                 # noqa: E402
import vehicle_check                # noqa: E402

CARS = {'europe': ('la_kfz222', colours.EUROPE), 'africa': ('la_kfz222af', colours.AFRICA), 'grey': ('la_kfz222gr', colours.GREY)}
METRES = (14.0, 28.0, 55.0, 0.0)                        # up to where each level is drawn
CANNON, MACHINE_GUN = 364, 48                           # the weapons' items: ours (tools/add_kwk38.py) and the game's tank MG 34
M = 1e-3
WX, WR, WZ = (v * M for v in shape.WHEELS)
GUN, MG = (tuple(v * M for v in p) for p in (plan.GUN, plan.MG))
TURRET = (0.0, shape.DECK * M, shape.TURRET * M)
WHEEL = (-0.080, 1.090, 0.705)                          # the steering wheel

TURRET_MAP = 'turret'                                   # a texture of its own for the turret and its guns
j.SIZES = {j.BODY: 2048, TURRET_MAP: 2048, j.MECH: 2048, j.FAR: 1024, j.BURNT: 2048}
j.SURFACES, j.SMALLER = (j.BODY, TURRET_MAP, j.MECH), 1     # these get a normal and a specular map, the second of half the size
j.MOVING = ('WHEEL', 'SWHEEL', 'ARM', 'SPARE')
j.MIDDLE = 0.0
j.SHARP, j.PACK = 50, 'CONCAVE'
CORNERS = ('RR', 'RL', 'FR', 'FL')


def each(frame, pieces):
    """The parts frame__piece of a list of pieces."""
    return ['%s__%s' % (frame, p) for p in pieces.split()]


TURNS = ('vez', 'sito00', 'sito01', 'lafeta', 'kozlik', 'kolibka', 'magazin', 'BARREL01_00', 'BARREL02_00')      # what goes on that texture
# bolts and nuts are laid out from their heads and are lit as if they were round
j.ROUND = tuple(each('telo', 'bolts welds lugs dials shackles') + each('vez', 'bolts racebolts welds') + ['DOOR00__bolts', 'DOOR01__bolts', 'DOOR01__boxbolts', 'box__bolts', 'lafeta__bolts', 'BARREL02_00__bolts',
                'kolibka__bolts', 'WHEEL__nuts', 'exhaustR__bolts', 'exhaustL__bolts', 'sito00__small', 'sito01__small'] + ['wing%s__bolts' % q for q in CORNERS])
j.LAYOUTS = {x: small.face_on for x in j.ROUND}
j.LAYOUTS['WHEEL__lugs'] = small.face_on
j.LAYOUTS.update({x: small.face_on for x in each('telo', 'visorslits visorglass visorhinges visorarms drip hatchfittings coverfittings filler bulkfit pedals levers radioface ammo ammofit canrack canrackl rackfit rackfitl hooks '
                  'rollstraps nosestraps clips platefit axe headset shafts cups drive') + each('vez', 'lip fittings slits magazines racks') + each('lafeta', 'small wheels grips') +
                  each('kozlik', 'belt small cradle') + each('kolibka', 'small ring arc') + each('box', 'fittings latches lock') + each('DOOR00', 'fittings lock pocket') +
                  each('DOOR01', 'fittings lock pocket boxlatches') + each('BARREL02_00', 'cover') + ['magazin__ribs', 'bumper__clamps', 'bumper__irons', 'wingRL__bottlefit', 'wingRL__jack', 'wingRL__jackstraps',
                  'wingRR__toolfit', 'wingRR__toolstraps', 'wingRR__platefit', 'wingRL__lamp', 'wingRL__lampglass', 'sito00__frame', 'sito01__frame', 'sito00__handle', 'sito01__handle'] +
                  [w % q for q in 'RL' for w in ('lamp%s__fit', 'lamp%s__slit', 'exhaust%s__bands', 'exhaust%s__cowl', 'wingF%s__post')] + ['wing%s__ribs' % q for q in CORNERS] +
                  ['kanystr%d__%s' % (i, x) for i in range(3) for x in ('canseam', 'canribs', 'canhandles', 'cancap')]})
j.LAYOUTS.update({x: small.dome(1, True) for x in ('WHEEL__tire', 'WHEEL__rim', 'WHEEL__ring', 'WHEEL__hub', 'WHEEL__drum', 'SPARE__cover', 'SPARE__wheel')})
j.LAYOUTS.update({'lamp%s__%s' % (q, x): small.dome(0) for q in 'RL' for x in ('case', 'cover')})
j.LAYOUTS['SWHEEL__rim'] = lambda o: j.round_about(o, 0, 0.190)
j.LAYOUTS['box__case'] = small.planes


def sheets(o):
    """The front wings near by: each plane of the folded sheet and of its turned edge as it is. Sculta lays them out in one piece, drawn out three times on the slopes. The rolled rims keep theirs."""
    if not o['level'] and max(p.area for p in o.data.polygons) > 0.005:
        small.planes(o)


j.LAYOUTS.update({'wingF%s__wing' % q: sheets for q in 'RL'})
j.TEXELS = {'vez__base': 0.4, 'telo__floor': 0.4, 'telo__springs': 0.25, 'telo__beams': 0.3, 'telo__cups': 0.3, 'telo__shafts': 0.3, 'telo__drive': 0.3, 'WHEEL__drum': 0.4, 'WHEEL__lugs': 0.6, 'telo__bulkhead': 0.4, 'telo__dash': 1.6,
            'telo__plate': 1.5, 'wingRR__plate': 1.5, 'telo__transmission': 0.35, 'telo__ammo': 0.5, 'telo__ammofit': 0.4, 'telo__tins': 0.4, 'sito00__wire': 0.3, 'sito01__wire': 0.3, 'sito00__small': 0.5,
            'sito01__small': 0.5, 'sito00__frame': 0.6, 'sito01__frame': 0.6, 'lafeta__pillar': 0.6, 'lafeta__small': 0.6, 'lafeta__bolts': 0.6, 'telo__ring': 0.6, 'WHEEL__tire': 1.1, 'WHEEL__rim': 1.1, 'WHEEL__hub': 1.2,
            'BARREL02_00__receiver': 1.3, 'BARREL02_00__cover': 1.3, 'BARREL02_00__spring': 0.5, 'kolibka__shield': 1.2, 'kolibka__sight': 1.3, 'telo__seatframe': 0.4, 'ARM__arm': 0.4, 'telo__levers': 0.5,
            'antena__rod': 0.4, 'telo__cables': 0.35, 'telo__welds': 0.5, 'vez__welds': 0.6, 'telo__bolts': 0.7, 'vez__racebolts': 0.5, 'telo__lugs': 0.6, 'box__bolts': 0.6, 'exhaustR__bolts': 0.6, 'exhaustL__bolts': 0.6,
            'SPARE__wheel': 0.3, 'SPARE__cover': 1.0, 'telo__headset': 0.5, **{'wing%s__ribs' % q: 0.4 for q in CORNERS}, **{'wing%s__bolts' % q: 0.6 for q in CORNERS}}
FLAT = ('plates', 'walls', 'floor', 'bulkhead', 'panel', 'case', 'lids', 'cover', 'ports')     # plates: every face is lit by itself
PACKING = {'body': 0.45, 'turret': 0.45, 'mech': 0.45, 'far': 0.45, 'wreck': 0.45}
packing = j.layout


def layout(o, margin):
    """With so many pieces the search for the margin takes minutes. Here in two passes: the margin is only right once the pieces have about their size."""
    j.MARGIN = 'SCALED'
    for _ in (0, 1):
        packing(o, margin * PACKING[o.name])


j.layout = layout

SPARE = shape.LOW[0] * np.sign(shape.LOW[0][0])     # the spare wheel stands out from the right lower plate, along this
_at = np.array((0.0, 1010.0, -237.0))
_at[0] = (shape.LOW[1] - shape.LOW[0][1] * _at[1] - shape.LOW[0][2] * _at[2]) / shape.LOW[0][0]
SPARE_AT = tuple((_at + SPARE * 215) * M)


def spare_turn():
    """The rows: where the wheel's x (its inside), y and z go."""
    x = -SPARE
    z = np.array((0.0, 0, -1.0))
    y = np.cross(z, x)
    return np.array((x, y, z))


COVERED = [False]                                       # the grey car's spare wheel has a cover, until it burns


def source_of(frame):
    if re.match(r'WH[LR]\d', frame):
        return 'WHEEL', j.half_turn(180 if frame[2] == 'R' else 0), None
    if frame == 'kolo':
        return 'SPARE' if COVERED[0] else 'WHEEL', spare_turn(), SPARE_AT
    if frame.startswith('AXIS'):
        return 'ARM', np.eye(3), None
    if frame == 'SWHEEL':
        return 'SWHEEL', np.eye(3), None
    return frame, np.eye(3), 'vehicle'


j.source_of = source_of
STILL = (0.0, 0.0, 0.0, 1.0)


# ---- the frames ----------------------------------------------------------------------------------------------

def rig(model):
    """Every frame of the vehicle. Places are in the model; the file keeps them against the parent's.

    The game searches a frame's children from the LAST to the first, and goes down into each before it looks at the next. So of two with names that fit (CAMERAFPV..
    below the turret), the one later in the file is found: VERT02 with the gunner's cameras has to come after HORT01 with the loader's."""
    F, index = [], {}

    def add(name, parent, at, params='', box=0.1, rot=STILL, mesh=False):
        up = index[parent] if parent else 0
        p = np.array(at, float)
        if parent:
            axes, base = vehicle_check.VehicleChecker.matrices(F)[up - 1]
            p = (p - np.array(base)) @ np.linalg.inv(np.array(axes))
        f = {'type': 1 if mesh else 6, 'parent': up, 'pos': tuple(float(v) for v in p), 'rot': tuple(float(v) for v in rot), 'scale': (1.0, 1.0, 1.0), 'unk': 0, 'cull': 9,
             'name': name, 'params': params}
        if mesh:
            f.update(vtype=0, rflags=10752, instance=0, lods=[j.tiny(1)])
        else:
            q = (box,) * 3 if np.isscalar(box) else box
            f['bbox'] = struct.pack('<8f', -q[0], -q[1], -q[2], 0, *q, 0)
        F.append(f)
        index[name] = len(F)

    def mesh(name, parent, at, params='', rot=STILL):
        add(name, parent, at, params, rot=rot, mesh=True)

    tilt = lambda degrees: (math.sin(math.radians(degrees) / 2), 0.0, 0.0, math.cos(math.radians(degrees) / 2))      # noqa: E731
    B = 'BODY'
    add(B, None, (0, 0.50, -0.20))
    add('AI00', B, (0, 0.75, 2.25), box=0.04)
    add('AI01', B, (0, 0.75, -2.45), box=0.04)
    add('CENTRE', B, (0, 1.08, -0.14), box=(0.95, 0.60, 2.26))
    mesh('telo', B, (0, 0.50, -0.20), '[DEFORM BODY],matid13')
    mesh('DOOR00', B, (-0.75, 1.0, 0.32), 'matid13')
    mesh('DOOR01', B, (0.75, 1.0, 0.32), 'matid13')
    for q, x in (('R', 1), ('L', -1)):
        mesh('wingF' + q, B, (x * 0.8, 1.0, 1.4), '[DEFORM WING],matid12')
        mesh('wingR' + q, B, (x * 0.8, 1.0, -1.4), '[DEFORM WING],matid12')
        mesh('lamp' + q, 'wingF' + q, (x * 0.573, 1.096, 1.745), '[DEFORM LIGHT],matid11')
        mesh('exhaust' + q, B, (x * 0.8, 0.8, -2.0), 'matid11')
        add('EXHAUST0%d' % (x > 0), B, (x * 0.80, 0.70, -2.13), box=0.05, rot=(0.0, 1.0, 0.0, 0.0))
    mesh('bumper', B, (0, 0.745, 2.2), '[DEFORM BUMPER],matid12')
    mesh('box', B, (-0.9, 0.9, -0.2), 'matid12')
    mesh('kolo', B, SPARE_AT, '[DEFORM STEPNEY],matid87')
    mesh('kanystr0', B, (0.82, 1.44, -1.01), 'matid11')
    if model.endswith('af'):
        mesh('kanystr1', B, (-0.79, 1.42, -1.01), 'matid11')
        mesh('kanystr2', B, (0.0, 1.0, 1.90), 'matid11')
    mesh('antena', B, (-0.43, 1.652, -1.04), 'matid11')
    add('SMOKE_MOTOR', B, (0, 1.50, -1.65), 'SMOKE_MOTOR', 0.23)
    # the driver: drawn, behind his open visor; in first person his eyes are close to it, where he sees the road
    add('SEAT00', B, SEATS[0], 'SEAT0,name7100')
    add('CAMERA3RD', 'SEAT00', (0, 3.05, -4.60), rot=tilt(-15))
    add('CAMERAFPV', 'SEAT00', (-0.150, 1.535, 0.700))
    mesh('SWHEEL', B, WHEEL, '[DEFORM WING],matid13', rot=tilt(-25))
    axes, base = vehicle_check.VehicleChecker.matrices(F)[index['SWHEEL'] - 1]
    for name, x, rot in (('LWC', -1, (0.399, -0.748, 0.026, 0.530)), ('RWC', 1, (0.399, 0.679, -0.128, 0.603))):
        add(name, 'SWHEEL', np.array(base) + np.array((x * 0.126, 0.142, 0.010)) @ np.array(axes), box=0.03, rot=rot)
    # the turret with its people. First all of the machine gun, then the cannon's (see above)
    T = 'HORT02'
    add(T, B, TURRET, 'SOUNDM60,SOUNDS79')
    mesh('vez', T, TURRET, 'matid13')
    mesh('sito00', T, (-0.55, 1.93, -0.1), 'matid12')
    mesh('sito01', T, (0.55, 1.93, -0.1), 'matid12')
    mesh('lafeta', T, TURRET, 'matid12')
    add('SEAT02', T, SEATS[2], 'SEAT18,name7102')
    add('LWS', T, (0.150, 1.470, -0.085), box=0.03, rot=(0.5, -0.5, -0.5, 0.5))
    add('RWS', T, (0.395, 1.520, -0.095), box=0.03, rot=(0.5, 0.5, 0.5, 0.5))
    add('HORT01', T, MG, 'SOUNDM78')
    add('SEAT01', 'HORT01', SEATS[1], 'SEAT8,name7101')
    add('VERT01', 'HORT01', MG)
    mesh('kozlik', 'VERT01', MG, 'matid12')
    G = 'BARREL01_00'
    mesh(G, 'VERT01', MG, 'itemid%d,up45,down6,left5,right5,matid12,hs200,vs200' % MACHINE_GUN)
    add('SHDUM01', G, (MG[0], MG[1], MG[2] + 0.61), box=0.05)
    add('CARDUM01', G, (MG[0], MG[1] - 0.05, MG[2] - 0.13), box=0.03, rot=(0.0, 0.0, 1.0, 0.0))       # the cases fly along its y: down
    add('CAMERAFPVMG', G, (MG[0], MG[1] + 0.080, MG[2] - 0.61))          # behind the whole gun: nothing nearer than 0.1 m is drawn
    add('CAMERA3RDMG', G, (MG[0], MG[1] + 0.85, MG[2] - 3.0))
    add('LWS01', G, (MG[0] - 0.045, MG[1] - 0.020, MG[2] - 0.10), box=0.03, rot=(0.5, -0.5, -0.5, 0.5))
    add('RWS01', G, (MG[0], MG[1] - 0.095, MG[2] - 0.305), box=0.03, rot=(0.464, 0.464, 0.534, 0.534))
    add('VERT02', T, GUN)
    mesh('kolibka', 'VERT02', GUN, 'matid12')
    mesh('magazin', 'VERT02', GUN, 'matid12')
    add('CAMERAFPVKwK', 'VERT02', (GUN[0] + 0.168, GUN[1] + 0.150, GUN[2] - 0.40))
    add('CAMERA3RDKwK', 'VERT02', (GUN[0], GUN[1] + 1.05, GUN[2] - 3.9))
    G = 'BARREL02_00'
    mesh(G, 'VERT02', GUN, 'itemid%d,up75,down5,matid12,hs100,vs100' % CANNON)
    add('SHDUM02', G, (GUN[0], GUN[1], GUN[2] + 1.56), box=0.05)
    add('CARDUM02', G, (GUN[0], GUN[1] - 0.07, GUN[2] - 0.15), box=0.03)
    # what touches the world: a box, and the points of it that do
    add('BODYCOLB00', None, (0, 1.08, -0.14), box=(0.98, 0.62, 2.38))
    points = [(x, 0.78, 2.08) for x in (-0.80, -0.40, 0.0, 0.40, 0.80)] + [(x, 0.80, -2.36) for x in (-0.40, 0.0, 0.40)]
    points += [(s * x, y, z) for s in (1, -1) for x, y, z in ((0.92, 0.92, 1.62), (0.92, 0.85, -0.20), (0.92, 1.02, -1.80))] + [(0, 1.82, -0.05), (0, 1.60, -0.90)]
    for i, p in enumerate(points, 1):
        add('Dummy%02d' % i, 'BODYCOLB00', p, box=(0.12, 0.16, 0.10))
    # wheels, held where the arms end
    for i, z in enumerate((WZ, -WZ)):
        for q, x in (('R', 1), ('L', -1)):
            add('DWH%s%02d' % (q, i), None, (x * (WX - 0.09), WR, z), '[21]')
            mesh('WH%s%02d' % (q, i), 'DWH%s%02d' % (q, i), (x * WX, WR, z), 'matid87')
            for tag, y, off in (('a', -0.09, '[6 -9]'), ('b', 0.09, '[6 9]')):
                mesh('AXIS%s%02d%s' % (q, i, tag), None, (x * 0.33, 0.47 + y * 0.6, z), off, rot=(0.0, 0.70710678, 0.0, 0.70710678) if q == 'L' else (0.70710678, 0.0, 0.70710678, 0.0))
    for i, (low, high) in enumerate((((-0.98, 0.36, 0.86), (0.98, 1.14, 2.20)), ((-0.95, 0.42, -1.05), (0.95, 1.66, 0.86)), ((-0.98, 0.42, -2.45), (0.98, 1.42, -1.05)),
                                     ((-0.66, 1.66, -0.95), (0.66, 1.92, 0.46)))):
        add('SPECCOLL%02d' % i, None, [(u + v) / 2 for u, v in zip(low, high)], box=[(v - u) / 2 for u, v in zip(low, high)])
    return F


SEATS = {0: (-0.080, 0.760, 0.350), 1: (-0.335, 1.130, -0.525), 2: (0.335, 1.130, -0.525)}


# ---- meshes --------------------------------------------------------------------------------------------------

def parts_of(a, lv, folder, tag=''):
    """The parts of one level as Blender objects, x ahead, y left, z up, in metres; the moving ones beside the vehicle, the levels side by side."""
    glb = os.path.join(folder, '%s_%d.glb' % (tag or 'car', lv))
    if os.path.exists(glb):
        os.remove(glb)
    code, said = sculta.run(shape.text(lv, a.car), glb)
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
    """Armour is flat: its faces are lit each by itself, also where two plates meet at a blunt angle."""
    me = o.data
    part = [v.value for v in me.attributes['part'].data]
    N = [Vector(c.vector) for c in me.corner_normals]
    for p in me.polygons:
        if names[part[p.index]][0].split('__')[1] in FLAT and names[part[p.index]][1] in ('Paint', 'Inside'):
            for l in p.loop_indices:
                N[l] = p.normal.copy()
    me.normals_split_custom_set(N)


def machine_gun(a, material):
    """Our MG 34 from its Lafette, the two near levels: without the frame it recoils in there and without the butt, which the one in the turret did not have."""
    lods = next(f for f in h.load(os.path.join(a.mg34, 'Models', 'w_mg34Crouch.4ds'))['frames'] if f['name'] == 'BARREL00_00')['lods']
    out = []
    for lod, metres in zip(lods[:2], (5.0, METRES[1])):
        V = np.frombuffer(lod['vertices'], '<f4').reshape(-1, 8).copy()
        T = np.concatenate([np.frombuffer(g['faces'], '<u2').reshape(-1, 3) for g in lod['groups']]).astype(int)
        _, at = np.unique(V[:, :3].round(5), axis=0, return_inverse=True)
        at = at.reshape(-1)
        over = np.arange(at.max() + 1)

        def top(x):
            while over[x] != x:
                over[x] = over[over[x]]
                x = over[x]
            return x
        for t in at[T]:
            r = [top(x) for x in t]
            for q in r:
                over[q] = min(r)
        lump = np.array([top(x) for x in at])
        gone = np.zeros(len(V), bool)
        for u in np.unique(lump):
            k = lump == u
            lo, hi = V[k, :3].min(0), V[k, :3].max(0)
            frame = lo[1] < 0.030 and hi[1] < 0.110 and (hi[0] - lo[0] > 0.036 or lo[2] > -0.24 or hi[2] - lo[2] < 0.012)      # the Lafette's: low, and wide or ahead of the grip
            if frame or hi[2] < -0.455 or lo[0] < -0.07:
                gone |= k
        T = T[~gone[T].any(1)]
        used, T = np.unique(T, return_inverse=True)
        V = V[used]
        V[:, 1] -= 0.103                                # the bore, in that model
        V, T = capped(V, T.reshape(-1, 3), 20 if not out else 10)
        out.append({'distance': metres ** 2, 'unk': 0, 'vertices': V.astype('<f4').tobytes(), 'groups': [{'faces': T.reshape(-1, 3).astype('<u2').tobytes(), 'material': material}]})
        print('  machine gun: %d vertices' % len(V))
    return out


def capped(V, T, sides):
    """The gun with a round cap where the butt was: the gunner looks straight at that end. A clean piece of the gun's texture serves for it."""
    end = V[V[:, 2] < V[:, 2].min() + 1e-4]
    x, y = (end[:, 0].min() + end[:, 0].max()) / 2, (end[:, 1].min() + end[:, 1].max()) / 2
    v, t, k = [], [], len(V)
    rings = ((0.0246, 0.006), (0.0246, -0.004), (0.0215, -0.0105), (0.0120, -0.0125), (0.0, -0.0125))
    for (r0, z0), (r1, z1) in zip(rings, rings[1:]):
        lean = np.array((z0 - z1, r0 - r1)) / np.hypot(z0 - z1, r0 - r1)         # outward, backward
        for i in range(sides + 1):
            u = 2 * np.pi * i / sides
            for r, z in ((r0, z0), (r1, z1)):
                c, s = np.cos(u), np.sin(u)
                v.append((x + r * c, y + r * s, end[0, 2] + z, c * lean[0], s * lean[0], -lean[1], 0.749 + 0.0095 * c * r / 0.0246, 0.9248 + 0.0095 * s * r / 0.0246))
        for i in range(sides):
            a = k + 2 * i
            t += [(a, a + 1, a + 2)] * (r0 > 0) + [(a + 2, a + 1, a + 3)] * (r1 > 0)
        k += 2 * (sides + 1)
    v, t = np.array(v), np.array(t)
    P = v[t - len(V)][:, :, :3]
    n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])
    wrong = (n * v[t[:, 0] - len(V), 3:6]).sum(1) < 0
    t[wrong] = t[wrong][:, ::-1]
    return np.concatenate([V, v]), np.concatenate([T, t])


def boxed(low, high, corners=None):
    """A box as (corner points of its six faces), with `corners` its eight points instead."""
    q = corners or [(x, y, z) for z in (low[2], high[2]) for y in (low[1], high[1]) for x in (low[0], high[0])]
    return [[q[i] for i in f] for f in ((0, 2, 3, 1), (4, 5, 7, 6), (0, 4, 6, 2), (1, 3, 7, 5), (0, 1, 5, 4), (2, 6, 7, 3))]


def polygons(P, material, centre=None):
    """Flat polygons as a mesh level, outside away from `centre` (game's axes)."""
    P = [[np.array(p, float) for p in q] for q in P]
    c = np.mean([p for q in P for p in q], 0) if centre is None else np.array(centre, float)
    V, T = [], []
    for q in P:
        n = sum(np.cross(q[i] - q[0], q[i + 1] - q[0]) for i in range(1, len(q) - 1))
        n /= np.linalg.norm(n)
        if n @ (np.mean(q, 0) - c) < 0:
            q, n = q[::-1], -n
        k = len(V)
        V += [(*p, *n, 0.0, 0.0) for p in q]
        T += [(k, k + i, k + i + 1) for i in range(1, len(q) - 1)]
    return np.array(V), np.array(T), material


def as_lod(mesh, place):
    v, q = j.packed(mesh[0], mesh[1], place=place)
    return {'distance': 0.0, 'unk': 0, 'vertices': v, 'groups': [{'faces': q, 'material': mesh[2]}]}


def hull_plates():
    """The hull's plates by name, as polygons in metres."""
    C = lambda n, s=1: shape.corner(n, s) * M                               # noqa: E731
    both = lambda *n: [C(x) for x in n] + [C(x, -1) for x in n[::-1]]       # noqa: E731
    out = {'driver': both('P1', 'P2'), 'glacis': both('P2', 'P3'), 'nose': both('P3', 'N', 'P4'), 'chin': both('P4', 'P5', 'B'), 'deck': both('P1', 'D1', 'D2', 'D3'),
           'engine': both('D3', 'E1'), 'back': both('E1', 'T1', 'V'), 'floor': both('B', 'L1', 'L2', 'V')}
    for s, q in ((1, 'R'), (-1, 'L')):
        out['fore' + q] = [C(x, s) for x in ('P1', 'P2', 'P3', 'N', 'K1', 'D1')]
        out['side' + q] = [C(x, s) for x in ('D1', 'K1', 'K2', 'D2')]
        out['hind' + q] = [C(x, s) for x in ('D2', 'K2', 'T1', 'E1', 'D3')]
        out['low' + q] = [C(x, s) for x in ('K1', 'K2', 'L2', 'L1')]
        out['lowfore' + q] = [C(x, s) for x in ('K1', 'N', 'B', 'L1')]
        out['lowhind' + q] = [C(x, s) for x in ('K2', 'T1', 'V', 'L2')]
    return out


def damage(a, model, vehicle):
    """The hit zones: every plate one; boxes for the three people, who are all to be seen."""
    pattern = h.load(os.path.join(a.game, 'DMla_kubelEv.4ds'))
    names = {f['name']: f for f in vehicle}
    world = dict(zip([f['name'] for f in vehicle], vehicle_check.VehicleChecker.matrices(vehicle)))
    F, index = [], {}

    def add(like, parent, name, params=None, mesh=None):
        """A frame of the vehicle again, or a mesh of ours that stands at its parent's place."""
        f = {k: v for k, v in like.items() if k != 'lods'}
        f.update(name=name, parent=index.get(parent, 0), params=like['params'] if params is None else params)
        if mesh:
            f.update(type=1, vtype=0, rflags=10752, instance=0, pos=(0.0, 0.0, 0.0), rot=STILL, scale=(1.0, 1.0, 1.0))
            f.pop('bbox', None)
            at = np.mean([v[:3] for v in mesh[0]], 0)
            axes, base = world[parent]
            f['pos'] = tuple(float(v) for v in at - np.array(base))
            f['lods'] = [as_lod(mesh, (np.eye(3), at))]
        F.append(f)
        index[name] = len(F)
    fuel, zone, people = 0, 1, 2                        # (the Kuebel's materials; one that the file does not have, and the game refuses the whole file)
    add(names['BODY'], None, 'BODY')
    add(names['HORT02'], 'BODY', 'HORT02')
    plates, foot, _ = shape.turret()
    top = [p * M for p in _]
    foot = [p * M for p in foot]
    n = 0
    # 30 mm in front, 8 mm and less elsewhere: materials 14 (20 to 40 mm) and 13 (6 to 20 mm). They take 450 and 300 off a hit; a 2 cm shell has 1400 and so destroys
    # the car with the second hit on a front plate, elsewhere with the first. A rifle's bullet has 380 to 490, a machine gun's 450 to 800.
    front, side = (1000, 14), (1050, 13)
    health = {'driver': front, 'glacis': front, 'nose': front, 'back': (900, 13), 'engine': (900, 13), 'floor': (700, 13), 'chin': (900, 13), 'deck': (900, 13)}
    for i, (hp, mat) in enumerate((side,) * 9 + (front,)):
        k = (i + 1) % 10
        add(names['telo'], 'HORT02', 'D_ZONE%02d' % n, 'HP%d,matid%d' % (hp, mat), polygons([[foot[i], foot[k], top[k], top[i]]], zone, (0, 1.6, TURRET[2])))
        n += 1
    for name, P in hull_plates().items():
        hp, mat = health.get(name, side)
        add(names['telo'], 'BODY', 'D_ZONE%02d' % n, 'HP%d,matid%d' % (hp, mat), polygons([P], zone, (0, 1.05, -0.2)))
        n += 1
    add(names['telo'], 'BODY', 'EXPL_D00', 'EXPL10,PARTID75', polygons(boxed((-0.36, 0.62, -1.75), (0.36, 1.20, -1.10)), fuel))
    man = lambda s, lo, hi: polygons(boxed([s[0] + lo[0], s[1] + lo[1], s[2] + lo[2]], [s[0] + hi[0], s[1] + hi[1], s[2] + hi[2]]), people)      # noqa: E731
    add(names['telo'], 'BODY', 'SEAT00', '', man(SEATS[0], (-0.26, -0.10, -0.32), (0.26, 0.88, 0.40)))
    add(names['telo'], 'HORT02', 'SEAT01', '', man(SEATS[1], (-0.24, -0.12, -0.32), (0.24, 0.92, 0.36)))
    add(names['telo'], 'HORT02', 'SEAT02', '', man(SEATS[2], (-0.24, -0.12, -0.32), (0.24, 0.92, 0.36)))
    spark = dict(names['SMOKE_MOTOR'], rot=(0.70710678, 0.0, 0.0, 0.70710678), pos=(0.0, 0.55, -1.40))
    add(spark, 'BODY', 'PARTICLE', 'SID20,PFIRE93,PSMOKE78')
    out = dict(pattern, frames=F)
    h.save(out, os.path.join(a.out, 'Models', 'DM%s.4ds' % model))


def shots(a, model, frames):
    """The guns jump back. The cannon's barrel and breech slide in their cradle; the sight does not move."""
    at = {f['name']: f['pos'] for f in frames}
    stamp = h5.load(os.path.join(a.game, 'la_puma_f02_00.5DS'))['raw'][6:14]

    def back(name, steps):
        x, y, z = at[name]
        return name, {'rot': [(t, STILL) for t, _ in (steps[0], steps[-1])], 'pos': [(t, (x, y, z - d)) for t, d in steps]}

    def ahead(name, steps):                             # what hangs on the barrel and must not move with it
        x, y, z = at[name]
        return name, {'pos': [(t, (x, y, z + d)) for t, d in steps]}
    kick = [(0, 0.0), (1, 0.050), (2, 0.030), (5, 0.0)]
    with open(os.path.join(a.out, 'Models', model + '_f02_00.5DS'), 'wb') as f:
        f.write(h5.build(5, [back('BARREL02_00', kick)], stamp))
    kick = [(0, 0.0), (1, 0.010), (2, 0.0)]
    with open(os.path.join(a.out, 'Models', model + '_f01_00.5DS'), 'wb') as f:
        f.write(h5.build(2, [back('BARREL01_00', kick)] + [ahead(n, kick) for n in ('CAMERAFPVMG', 'CAMERA3RDMG', 'LWS01', 'RWS01')], stamp))


def buckled(o):
    """What the fire leaves: thin sheet that has warped. Armour stays as it was."""
    if o['part'].split('__')[0].startswith(('wing', 'box', 'kanystr', 'sito', 'exhaust', 'bumper')):
        side = j.AWAY * o['level']
        P = np.array([v.co for v in o.data.vertices])
        P[:, 1] -= side
        P += np.stack([paint.noise(P, 3.2, 30 + i) - 0.5 for i in range(3)], 1) * 0.09 + np.stack([paint.noise(P, 9, 40 + i) - 0.5 for i in range(3)], 1) * 0.03
        P[:, 1] += side
        o.data.vertices.foreach_set('co', P.ravel())
    if o['part'].startswith('BARREL02_00'):             # the barrel hangs: its cradle has let go
        o.data.transform(Matrix.Translation((GUN[2], j.AWAY * o['level'], GUN[1])) @ Matrix.Rotation(math.radians(4), 4, 'Y') @ Matrix.Translation((-GUN[2], -j.AWAY * o['level'], -GUN[1])))


def on_texture(a, work, name, tex, how, parts, margin):
    """One texture: its pieces laid out, kept for the stage "model" and for --repaint, and painted."""
    file = os.path.join(os.path.abspath(work), name + '.blend')
    if a.repaint:
        bpy.ops.wm.open_mainfile(filepath=file)
        o = bpy.data.objects[name]
        for x in bpy.context.selected_objects:
            x.select_set(False)
        o.select_set(True)
        bpy.context.view_layer.objects.active = o
        names = json.loads(o['names'])
    else:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        o, names = j.together(parts(), name)
        flat_normals(o, names)
        j.layout(o, margin)
        np.save(os.path.join(work, name + '.npy'), [j.arrays(o, names)], allow_pickle=True)
        o['names'] = json.dumps(names)
        bpy.ops.wm.save_as_mainfile(filepath=file)
    j.texture(o, names, tex, a, how)


def burnt_out(a, work):
    """What is left after the fire, as parts."""
    lost = ('cover', 'wire', 'pole', 'ball', 'spadehandle', 'axehandle', 'roll', 'bag', 'rod', 'bottle', 'bottlefit', 'gunnerback', 'loaderback', 'driverback', 'fold0', 'blanket0', 'rope', 'nosestraps',
            'mirrorglass', 'lampglass', 'handle', 'ring')
    COVERED[0] = False
    left = []
    for o in [o for lv in (1, 2, 3) for o in parts_of(a, lv, work, 'w')]:
        if o['part'].split('__')[1] in lost and o['part'] not in ('telo__cover', 'telo__ring', 'WHEEL__ring') or o['part'].startswith(('antena', 'SPARE')):
            bpy.data.objects.remove(o)
        else:
            left.append(o)
    for o in left:
        buckled(o)
    return j.seen_only(left)


def wreck(a, model, donor, world, material, work):
    on_texture(a, work, 'wreck', j.BURNT, colours.burnt, lambda: burnt_out(a, work), 0.0022)
    if a.repaint:
        return
    arr = np.load(os.path.join(work, 'wreck.npy'), allow_pickle=True)[0]
    out = j.assembled(donor, [(arr, material)], world, (0, 18.0, 38.0, 0.0), ('antena', 'magazin'), 1.0)
    for f in out['frames']:
        if f['name'] in ('antena', 'magazin'):
            f['lods'] = [j.tiny(material)]
    out = j.meshes_only(h.without_unused_materials(out))
    j.report(out)
    h.save(out, os.path.join(a.out, 'Models', 'c%s.4ds' % model))


def smaller(src, dst):
    """The machine gun's texture at half its size."""
    im = bpy.data.images.load(src)
    w, t = im.size
    px = np.empty(w * t * 4, np.float32)
    im.pixels.foreach_get(px)
    px = px.reshape(t, w, 4)[..., :3].reshape(t // 2, 2, w // 2, 2, 3).mean((1, 3))
    b.save_bmp(px, dst)


def smaller_map(src, dst):
    """The same for one of its surface maps: the file without its largest level."""
    with open(src, 'rb') as f:
        data = f.read()
    w, t, levels, _ = surface_maps.about(data)
    head = bytearray(data[:128])
    for at, v in ((12, t // 2), (16, w // 2), (20, (w // 2) * (t // 2)), (28, levels - 1)):       # (16 bytes for 4 x 4 texels in both kinds)
        head[at:at + 4] = v.to_bytes(4, 'little')
    with open(dst, 'wb') as f:
        f.write(bytes(head) + data[128 + w * t:])


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--game', required=True)
    p.add_argument('--mg34', required=True)
    p.add_argument('--out', required=True)
    p.add_argument('--car', default='europe', choices=sorted(CARS))
    p.add_argument('--stage', default='body,turret,mech,far,wreck,model', help='all but the last can run at the same time')
    p.add_argument('--draft', action='store_true', help='textures of half the size')
    p.add_argument('--repaint', action='store_true', help='only paint again what an earlier run has laid out')
    a = p.parse_args(sys.argv[sys.argv.index('--') + 1:])
    a.stage = a.stage.split(',')
    model, look = CARS[a.car]
    COVERED[0] = a.car == 'grey'
    a.jeep = j.Jeep(model, model[3:], None, (), (), (), look, (None,) * 4, surface=True)
    a.jeep.maps[TURRET_MAP], a.jeep.bright[TURRET_MAP] = model + 't.bmp', None
    if a.draft:
        j.SIZES.update({k: v // 2 for k, v in j.SIZES.items()})
    work = os.path.join(a.out, 'work_' + a.car)
    for d in (work, os.path.join(a.out, 'Models'), os.path.join(a.out, 'Maps')):
        os.makedirs(d, exist_ok=True)
    pattern = h.load(os.path.join(a.game, 'la_puma.4ds'))
    plain = next(m for m in pattern['materials'] if not m['flags'] & 0xC0000000)          # solid paint: its first one is drawn as see-through
    donor = dict(pattern, frames=rig(model), materials=[plain] + [b.textured(plain, x) for x in [a.jeep.maps[k] for k in (j.BODY, TURRET_MAP, j.MECH, j.FAR, j.BURNT)] + ['la_kfz222g.bmp']])
    world = vehicle_check.VehicleChecker.matrices(donor['frames'])

    def one_of(o):
        frame = o['part'].split('__')[0]
        return TURRET_MAP if frame in TURNS else j.BODY if o['paint'] == 'Paint' and frame not in j.MOVING else j.MECH

    def near(name, tex):
        parts = parts_of(a, 0, work, name)
        mine = {o['part'].split('__')[0] for o in parts if one_of(o) == tex}
        return [o for o in j.seen_only([o for o in parts if o['part'].split('__')[0] in mine]) if one_of(o) == tex]      # (the others stay in the scene: they take light away)
    for tex, name in ((j.BODY, 'body'), (TURRET_MAP, 'turret'), (j.MECH, 'mech')):
        if name in a.stage:
            on_texture(a, work, name, tex, colours.painted, lambda: near(name, tex), 0.0016)
    if 'far' in a.stage:
        on_texture(a, work, 'far', j.FAR, colours.painted, lambda: j.seen_only([o for lv in (1, 2, 3) for o in parts_of(a, lv, work, 'f')]), 0.0022)
    if 'wreck' in a.stage:
        wreck(a, model, donor, world, 6, work)
    if 'model' in a.stage:
        sets = [(np.load(os.path.join(work, x + '.npy'), allow_pickle=True)[0], m) for x, m in (('body', 2), ('turret', 3), ('mech', 4), ('far', 5))]
        out = j.assembled(donor, sets, world, METRES, (), 1.0)
        for f in out['frames']:
            if f['name'] == 'BARREL01_00':
                f['lods'] = machine_gun(a, 7) + f['lods']
        out = h.without_unused_materials(out)
        j.report(out)
        h.save(out, os.path.join(a.out, 'Models', model + '.4ds'))
        damage(a, model, donor['frames'])
        own_shadow.write(out, os.path.join(a.out, 'Models', 's%s.6ds' % model))
        shots(a, model, donor['frames'])
        bpy.ops.wm.read_factory_settings(use_empty=True)
        smaller(os.path.join(a.mg34, 'Maps', 'w_mg34laf.bmp'), os.path.join(a.out, 'Maps', 'la_kfz222g.bmp'))
        for x in ('_normal.dds', '_specular.dds'):
            smaller_map(os.path.join(a.mg34, 'Maps', 'w_mg34laf' + x), os.path.join(a.out, 'Maps', 'la_kfz222g' + x))


if __name__ == '__main__':
    main()
