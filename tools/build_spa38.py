"""Builds the Autocannone da 20/65 su FIAT-SPA 38R, la_Spa38Breda: an Italian lorry with a 2 cm Breda Mod. 35 on its bed, on the frames of the game's Opel with a Flak 38.

    SCULTA_EXE=.../sculta blender -b --factory-startup -P tools/build_spa38.py -- --game MODELS --flak mods/Flak38/Models --out DIR
                                                                               [--stage body,bed,mech,gun,far,wreck,model] [--draft] [--no-maps]

--game    the game's la_OpelFAf.4ds, DMla_OpelFAf.4ds and DMla_OpelAf.4ds
--flak    our Flak 38, whose frames the gun hangs on (tools/opel_flak.py); none of its meshes is used
--out     gets Models/la_Spa38Breda.4ds, cla_Spa38Breda.4ds, DMla_Spa38Breda.4ds, sla_Spa38Breda.6ds, la_Spa38Breda_f02_00.5DS (the gun's recoil) and Maps/: la_spa38bb.bmp
          (cab, bonnet, wings), la_spa38bc.bmp (bed), la_spa38bm.bmp (inside, wheels, mechanics), la_spa38bg.bmp (the gun), la_spa38bl.bmp (levels 1 to 3), cla_spa38.bmp
          (the wreck), la_spa38r.bmp and la_spa38ro.bmp (the lines on the sight's glass); the first four also with the normal and specular maps that OpenHD2 reads

The shape is in spa38_source.py, spa38_parts.py and breda20_parts.py, the paint in spa38_paint.py; the steps are those of build_jeep.py. All stages but the last can run at once.
The game has no such lorry, so nothing of it is replaced. Frames and seats keep the names they have on the Opel: a mission that drives la_OpelFAf needs only another model's
name. The gun is the game's item 46, the Flak 38, until it gets one of its own: 20 rounds and the Flak's sound. The driver sits on the right, as in the real lorry.
"""
import argparse
import copy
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
import build_flak38 as flak         # noqa: E402    (its sight's lines and its empty level)
import build_pak40 as pak           # noqa: E402
import build_shadows                # noqa: E402
import breda20_parts as gun         # noqa: E402
import hd2_4ds as h                 # noqa: E402
import hd2_5ds as h5                # noqa: E402
import opel_flak                    # noqa: E402
import paint                        # noqa: E402
import sculta                       # noqa: E402
import spa38_source as shape        # noqa: E402
import surf                         # noqa: E402
import vehicle_check                # noqa: E402
from spa38_paint import burnt, painted      # noqa: E402

DONOR, MODEL = 'la_OpelFAf', 'la_Spa38Breda'
SHEETS = tuple('telo__cowl telo__bonnet Loft16__wing Loft17__wing DOORR00__panel DOORL00__panel'.split())      # those of the wreck that are finer
PANES = ('sklo00', 'sklo01')
EMPTY = ('Sklo02', 'Sklo03', 'Mesh03', 'Mesh04')        # its doors have no windows, and their inside is one with them
M = lambda *v: tuple(x / 1e3 for x in v)                # noqa: E731
CAB = (shape.UP / 1e3, shape.BACK / 1e3)                # how far the cab's people sit higher and farther back than in the Opel
AXIS, PIN, EYE = (np.array(M(*v)) for v in (gun.AXIS, gun.PIN, gun.EYE))
FAR_SHOT, NEAR = 80.0, 0.60                             # the shots meet the middle of the sight this far ahead; what is nearer to the player's eye than NEAR he does not see
_X, _B, _F = shape.WIDE / 1e3, M(*shape.BED), M(shape.FLOOR - 90, shape.TOP)
_L = M(shape.LAMP[0], shape.LAMP[1], shape.LAMP[2] + 24)
# Where frames stand, in the lorry; the others stay where the Opel has them, or beside what they hang on
WORLD = {'SEAT00': (0.375, 1.023 + CAB[0], 1.065 + CAB[1]), 'CAMERA3RD': (0, 3.954, -5.405), 'SEAT01': (-0.400, 1.023 + CAB[0], 1.065 + CAB[1]), 'SEAT03': (0.706, 1.050, 0.170),
         'AI01': (0, 0.942, -3.000), 'SMOKE_MOTOR': (0, 1.480, 2.350), 'DOORR00': (0.775, 1.150, 1.462), 'DOORL00': (-0.775, 1.150, 1.462), 'SWHEEL': M(*shape.WHEEL_AT),
         'light01': (-_L[0], _L[1], _L[2] - 0.05), 'light04': (_L[0], _L[1], _L[2] - 0.05), 'PROJECTOR00': (0, 1.050, 2.520), 'LIGHTRE00': (-_L[0], *_L[1:]), 'LIGHTRE01': _L,
         'Box30': (-0.767, 0.880, -2.931), 'Box45': (0.767, 0.880, -2.931), 'Loft02': (0, 0.900, 2.740), 'SPZtka00': M(*shape.PLATE, shape.GUARD[0] + 17), 'Cylinder02': (0, 1.510, 2.618),
         'kolo06': M(*shape.SPARE), 'EXHAUST00': (-0.745, 0.440, -0.720), 'palubka': (0, 1.400, 1.480), 'Line02': (0, 1.340, 0.590), 'Line03': (0, 1.110, 0.770),
         'DWHL00': M(-shape.TRACK[0], 465, shape.FRONT_AXLE), 'DWHR00': M(shape.TRACK[0], 465, shape.FRONT_AXLE), 'DWHL01': M(-shape.TRACK[1], 465, shape.REAR_AXLE),
         'DWHR01': M(shape.TRACK[1], 465, shape.REAR_AXLE),
         'Box02': (0, 1.060, AXIS[2]), 'HORT02': AXIS, 'VERT02': PIN, 'SHDUM00': M(0, gun.BORE, gun.MUZZLE), 'CARDUM00': M(*gun.CASES), 'VIEW02': EYE, 'cameraFPVM': EYE, 'SEAT02': M(*gun.SEAT),
         'LWS': M(*gun.GRIPS['LWS']), 'RWS': M(*gun.GRIPS['RWS']), 'Rameno': PIN + (0, 1.050, 0), 'camera3RD': PIN + (0, 1.050, -3.400),
         'BODYCOL04': PIN + (0, 0.100, 0.600)}
# What soldiers, shots and other vehicles meet, in metres: (left, right), (lower, upper), (rear, front)
_MOUNT = (-0.45, 0.60), (1.20, 2.10), (-2.25, -0.98)
BOXES = {'SPECCOLL00': ((-0.95, 0.95), (0.42, 1.50), (1.60, 2.78)), 'SPECCOLL01': ((-0.99, 0.99), (0.41, 2.30), (_B[1], 1.60)), 'SPECCOLL02': ((-_X, _X), _F, _B),
         'SPECCOLL03': _MOUNT, 'SPECCOLL04': ((-0.06, 0.06), (1.95, 2.08), (PIN[2] + 0.15, PIN[2] + 1.317)), 'SPECCOLL05': ((-0.52, 0.52), (0.28, 0.50), (-1.53, -1.27)),
         'BODYCOLB00': ((-0.95, 0.95), (0.42, 1.50), (1.60, 2.78)), 'BODYCOLB01': ((-0.99, 0.99), (0.41, 2.25), (_B[1], 1.60)), 'BODYCOLB02': ((-_X, _X), (0.47, _F[1]), _B),
         'BODYCOLB03': _MOUNT}
METRES = (17.0, 38.0, 75.0, 0.0)                        # up to where each level is drawn
SETS = {'body': 'b', 'bed': 'c', 'mech': 'm', 'gun': 'g', 'far': 'l'}
SIZES = {'body': 2048, 'bed': 2048, 'mech': 2048, 'gun': 2048, 'far': 2048, 'wreck': 1024}
BRIGHT = {'body': 0.262, 'bed': 0.262, 'mech': 0.190, 'gun': 0.150, 'far': 0.235, 'wreck': 0.085}
BED = ('Box06', 'Box46')
TURNS = ('Cylinder03', 'Tube01', 'Loft23', 'BARREL02_00')      # with VIEW02 what moves of the gun: a stage of its own, so that it throws no shade on the bed
GUN = ('Box02',) + TURNS + ('VIEW02',)
TILTS = ('Loft23', 'BARREL02_00')

j.MENDED = True
j.MOVING = ('FWHEEL', 'RWHEEL', 'DRUM', 'SWHEEL', 'VIEW02')       # these stand apart: they throw no shade on the rest
j.WHEELS = {'WHL00': ('FWHEEL', 0), 'WHR00': ('FWHEEL', 180), 'WHL01': ('RWHEEL', 0), 'WHR01': ('RWHEEL', 180)}

# Thin rods and small things, by Blender's axis that they are flattened along; those of HALVES with their back beside their front
_BOTH = lambda *q: ' '.join(x % s for x in q for s in 'LR')      # noqa: E731
PRESSED = {1: 'FWHEEL__nuts RWHEEL__nuts telo__louvres telo__gutter telo__sillbead DOORR00__leaves DOORL00__leaves telo__crease ' + _BOTH('Cylinder03__bolts%s'),
           0: 'palubka__knobs telo__cowlbead telo__grillebars', 2: 'telo__hinge Box02__frame_bolts Box06__clips'}
HALVES = {1: 'Loft16__bead Loft17__bead Loft07__bead Loft18__bead telo__catches DOORR00__handle DOORL00__handle DOORR00__hinges DOORL00__hinges DOORR00__latch DOORL00__latch '
             'DOORR00__rail DOORL00__rail Box06__irons Box06__ribs Box06__hooks Box06__sockets Box07__latches Box53__latches Box07__cradle Box53__cradle Box44__hooks Box44__crank Box04__hitch '
             'pedals__arm pedals03__arm pedals04__arm sajtr__lever BARREL02_00__cocking BARREL02_00__studs Tube01__spokesR Tube01__wheelR Tube01__bead Loft23__teeth '
             + _BOTH('Box44__shackles%s', 'Box25__shackles%s', 'telo__spotarm%s', 'Cylinder03__catch%s', 'Cylinder03__clamp%s', 'Cylinder03__handle%s'),
          0: 'telo__wipers SWHEEL__spokes Box06__tailirons Box06__taillatches Box25__straps telo__rearribs telo__rearframe BARREL02_00__trigger Loft07__stays Loft18__stays Box06__hoop '
             + _BOTH('telo__discarm%s'),
          2: 'AXIS00__steering Box04__exhaust palubka__grab Loft16__brackets Loft17__brackets Tube01__spokesL Tube01__wheelL Box02__footpina Box02__footpinb Box02__footpinc Cylinder03__treads'}
BACKED = 'DOORR00__leaves DOORL00__leaves telo__louvres telo__gutter telo__crease telo__grillebars telo__cowlbead'.split()       # nobody sees their backs
opel.BACKED = BACKED
opel.SHIFT = 0.0
TYRES = ('FWHEEL__tire', 'FWHEEL__rim', 'RWHEEL__tireo', 'RWHEEL__tirei', 'RWHEEL__rimo', 'RWHEEL__rimi')
j.LAYOUTS = {'SWHEEL__rim': lambda o: j.round_about(o, 0, 0.200), **{p: lambda o: j.round_about(o, 1) for p in TYRES},
             **{p: opel.pressed(k) for k, q in PRESSED.items() for p in q.split()}, **{p: halves(k) for k, q in HALVES.items() for p in q.split()}}
j.ROUND = ('FWHEEL__lugs', 'RWHEEL__lugs') + TYRES + tuple(p for q in (*PRESSED.values(), *HALVES.values()) for p in q.split()
                                                          if not p.startswith(('DOORR00__leaves', 'DOORL00__leaves', 'Box06__ribs', 'Box06__irons', 'Box06__tailirons', 'telo__rearribs', 'telo__grillebars', 'Box07__latches', 'Box53__latches', 'Loft23__teeth')))
j.TEXELS = {'telo__grille': 1.6, 'telo__shell': 1.3, 'telo__badge': 3.0, 'palubka__cluster': 3.4, 'palubka__panel': 1.2, 'SPZtka00__plate': 1.8, 'SPZtka01__plate': 1.8, 'telo__rearwall': 0.7,
            'telo__wallR': 1.5, 'telo__wallL': 1.5, 'telo__firewall': 0.35, 'telo__floor': 0.8, 'telo__postsR': 0.5, 'telo__postsL': 0.5, 'telo__roof': 0.8,
            'FWHEEL__tire': 1.15, 'RWHEEL__tireo': 1.15, 'RWHEEL__tirei': 0.4, 'RWHEEL__rimi': 0.35, 'RWHEEL__disci': 0.4, 'FWHEEL__disc': 1.3, 'RWHEEL__disco': 1.3, 'FWHEEL__hub': 1.2, 'RWHEEL__hub': 1.2,
            'FWHEEL__nuts': 1.2, 'RWHEEL__nuts': 1.2, 'DRUM__drum': 0.35, 'RWHEEL__drum': 0.35, 'Box08__tunnel': 0.6, 'Line03__box': 0.4, 'Loft16__apron': 0.8, 'Loft17__apron': 0.8,
            'Loft16__inner': 0.3, 'Loft17__inner': 0.3, 'Loft16__stepriser': 0.6, 'Loft17__stepriser': 0.6, 'Box06__joints': 0.3, 'Box06__boards': 1.15, 'Box06__floor': 0.9,
            'Box46__bearers': 0.35, 'Box46__clamps': 0.35, 'Box25__cross': 0.35, 'Box25__straps': 0.4, 'BARREL02_00__body': 1.3, 'BARREL02_00__lid': 1.2, 'VIEW02__hood': 2.0, 'VIEW02__stalk': 1.6,
            'Box02__beams': 0.6, 'Cylinder03__table': 0.8,
            **{'%s__%s' % (f, q): 0.45 for f, qs in (('Box04', 'railR railL cross engine block exhaust silencer hitch head tank tankstraps'), ('Prism02', 'shaft hanger'), ('AXIS00', 'beam steering'),
                                                    ('AXIS01', 'tube case'), ('Box25', 'springR springL shacklesR shacklesL'), ('Box44', 'springR springL shacklesR shacklesL hooks crank'),
                                                    ('Loft16', 'brackets steprim'), ('Loft17', 'brackets steprim'), ('Loft07', 'stays'), ('Loft18', 'stays'),
                                                    ('Box07', 'hangers cradle'), ('Box53', 'hangers cradle')) for q in qs.split()}}
INSIDE_OUT = {'telo__bonnet': -1}
FLAT = ('bonnet', 'cowl', 'panel', 'wing', 'card', 'floor', 'back', 'rearwall', 'roof', 'wallR', 'wallL', 'apron', 'inner', 'disc', 'disco', 'disci', 'plate', 'board', 'grille', 'firewall', 'stepriser', 'seat', 'rest')
CURVED = {'telo__cowl': 'body', 'telo__bonnet': 'body', 'Loft16__wing': 'L', 'Loft17__wing': 'R', 'Loft07__wing': 'RL', 'Loft18__wing': 'RR'}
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
    """A tree of the true surface's points and their normals (Blender's axes): the skin of cowl and bonnet, or a wing."""
    if name not in _SKIN:
        m = np.array((1 if name[-1] == 'R' else -1, 1, 1))
        G = shape.skin(1540, shape.FRONT_Z + 2, 200, 90) if name == 'body' else shape.wing(110, 60) * m if len(name) == 1 else shape.rear_wing(150, 50) * m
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
    tree, N = direction(CURVED[o['part']])
    bm = bmesh.new()
    bm.from_mesh(o.data)
    gone = [f for f in bm.faces if which * f.normal.dot(Vector(N[tree.find(f.calc_center_median())[1]])) > 0.6]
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


def parts_of(a, lv, folder, tag=''):
    """The parts of one level as Blender objects, x ahead, y left, z up, in metres; the moving ones beside the vehicle, the levels side by side."""
    glb = os.path.join(folder, '%s_%d.glb' % (tag or 'spa38', lv))
    if os.path.exists(glb):
        os.remove(glb)
    code, said = sculta.run(shape.text(lv), glb)
    if code or not os.path.exists(glb):
        raise SystemExit(said)
    bpy.ops.import_scene.gltf(filepath=glb)
    if lv == 0:
        lugs('FWHEEL__lugs', ((0, 1), (0, -1)))
        lugs('RWHEEL__lugs', ((0.135, 1), (-0.135, -1)))      # (nobody looks between the twins)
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
    name = 'cla_spa38' if which == 'wreck' else 'la_spa38b' + SETS[which]
    px = j.finish(px, have, have, name, BRIGHT[which])
    b.save_bmp(px, os.path.join(a.out, 'Maps', name + '.bmp'))
    if a.maps and more == 1:
        surface(o, used, keep, os.path.join(a.out, 'Maps', name))


def buckled(o):
    """What the fire leaves: sheets that have warped, the roof sunk in, the bonnet sprung, the boards out of line."""
    frame = o['part'].split('__')[0]
    if frame in j.MOVING or frame in GUN:
        return
    side = j.AWAY * o['level']
    P = np.array([v.co for v in o.data.vertices])
    P[:, 1] -= side
    up = np.clip((P[:, 2] - 0.55) / 0.4, 0, 1)
    d = np.stack([paint.noise(P, 2.4, 30 + i) - 0.5 for i in range(3)], 1) * 0.13 + np.stack([paint.noise(P, 7, 40 + i) - 0.5 for i in range(3)], 1) * 0.04
    P += d * up[:, None] * (0.60 if frame in BED else 1.0)                    # (boards that part let the light through)
    roof = np.clip((P[:, 2] - 2.16) / 0.12, 0, 1) * np.exp(-((P[:, 0] - 0.95) / 0.42) ** 2 - (P[:, 1] / 0.55) ** 2)
    P[:, 2] -= 0.12 * roof
    hood = np.clip((P[:, 2] - 1.40) / 0.1, 0, 1) * np.exp(-((P[:, 0] - 2.15) / 0.35) ** 2 - (P[:, 1] / 0.35) ** 2)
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


def put(f, world, at=None, turn=None):
    """Stands a frame at a place in the lorry, whatever it hangs on."""
    axes, origin = (np.array(v) for v in world[f['parent'] - 1]) if f['parent'] else (np.eye(3), np.zeros(3))
    if at is not None:
        f['pos'] = tuple(float(v) for v in (np.array(at, float) - origin) @ np.linalg.inv(axes))
    if turn is not None:
        f['rot'] = turn


def donor_of(a):
    donor = opel_flak.prepared(a.flak, h.load(os.path.join(a.game, DONOR + '.4ds')))
    frames = donor['frames']
    ahead = np.array((0, gun.BORE / 1e3, PIN[2] + FAR_SHOT)) - EYE
    look = pak.quat(pak.onto((0, 0, 1), ahead / np.linalg.norm(ahead)))
    turns = {'VERT02': (0.0, 0.0, 0.0, 1.0), 'VIEW02': look, 'cameraFPVM': look}
    for f in frames:                                    # (what a frame hangs on comes before it)
        name = f['name']
        f.pop('kept', None)
        world = vehicle_check.VehicleChecker.matrices(frames)
        if name in turns:
            f['rot'] = type(f['rot'])(float(v) for v in turns[name])
        if name in WORLD:
            put(f, world, WORLD[name])
        if name in BOXES:
            size = abs(np.frombuffer(f['bbox'], '<f4')[0])
            put(f, world, [sum(q) / 2 for q in BOXES[name]], (0.0, 0.0, 0.0, 1.0))
            f['scale'] = tuple(float((q[1] - q[0]) / 2 / size) for q in BOXES[name])
        # The game's own words, but for one it has misspelt: "[DEFORM WING[" never dents
        f['params'] = f['params'].replace('[DEFORM WING[', '[DEFORM WING]')
    # A whole axle is put at the right wheel and stretched to the left one as soon as the game runs (C_Vehicle::UpdateStruts). Placed so here, the mesh, which is made
    # for its place, fits then too.
    at = {f['name']: frames[f['parent'] - 1]['pos'] for f in frames if f['name'] in j.WHEELS}
    for f in frames:
        if f['name'] in ('AXIS00', 'AXIS01'):
            assert '[' not in f['params']                # (an offset would count too)
            left, right = at['WHL' + f['name'][4:]], at['WHR' + f['name'][4:]]
            f['pos'], f['scale'] = tuple(right), (1.0, 1.0, math.dist(left, right))
    return donor, vehicle_check.VehicleChecker.matrices(frames)


def glass_lines(a, donor):
    """The stock Flak's sight glass, a square with a picture, and a material with our lines on it."""
    model = h.load(os.path.join(a.game, 'la_flak.4ds'))
    f = next(f for f in model['frames'] if f['name'] == 'zamerovac')
    g = f['lods'][0]['groups'][0]
    lines = dict(model['materials'][g['material'] - 1], diffuse_map='LA_SPA38R.BMP', alpha_map='LA_SPA38RO.BMP', ambient=(1.0, 1.0, 1.0, 0.0), diffuse=(1.0, 1.0, 1.0, 0.0), emission=(.55, .55, .55, 0.0))
    donor['materials'].append(lines)
    p = np.frombuffer(f['lods'][0]['vertices'], '<f4').reshape(-1, 8).copy()
    ahead, half = flak.RETICLE
    p[:, :3] = p[:, :3] * half / abs(p[:, 0]).max() + (0, 0, ahead)
    return p, np.frombuffer(g['faces'], '<u2'), len(donor['materials'])


def assembled(a):
    donor, world = donor_of(a)
    n, plain = len(donor['materials']), opel.solid(donor)
    donor['materials'] += [b.textured(plain, 'la_spa38b%s.bmp' % s) for s in SETS.values()]
    work = os.path.join(a.out, 'work')
    sets = [(for_lorry(np.load(os.path.join(work, s + '.npy'), allow_pickle=True)[0]), n + 1 + i) for i, s in enumerate(SETS)]
    m = j.assembled(donor, sets, world, METRES, PANES + EMPTY, 1.0)
    panes = np.load(os.path.join(work, 'panes.npy'), allow_pickle=True)[0]
    P, F, lines = glass_lines(a, m)
    for i, (f, old) in enumerate(zip(m['frames'], donor['frames'])):
        if f['name'] in PANES:
            V, T = panes[f['name']]
            v, q = j.packed(V, T, place=world[i])
            f['lods'] = [{'distance': 0.0, 'unk': 0, 'vertices': v, 'groups': [{'faces': q, 'material': old['lods'][0]['groups'][0]['material']}]}]
        if f['name'] in EMPTY:
            f['lods'] = [j.tiny(old['lods'][0]['groups'][0]['material'])]
        if f['name'] == 'Tube01':
            f['lods'] = [flak.nothing(f['lods'][0], NEAR)] + f['lods']
        if f['name'] == 'VIEW02':                       # the player's own sight, with the lines on its glass; the game shows it to nobody else
            l = f['lods'][0]
            l['groups'].append({'faces': (F + len(l['vertices']) // 32).astype('<u2').tobytes(), 'material': lines})
            f['lods'] = [dict(l, distance=0.0, vertices=l['vertices'] + P.astype('<f4').tobytes())]
    m = h.without_unused_materials(m)
    print(MODEL)
    j.report(m)
    of_gun = sum(len(next(l for l in f['lods'] if len(l['vertices']) > 96)['vertices']) // 32 for f in m['frames'] if f['name'] in GUN)
    print('  of these the gun has', of_gun, 'at the nearest level, its sight included')
    h.save(m, os.path.join(a.out, 'Models', MODEL + '.4ds'))
    colour, solid = flak.reticle()
    b.save_bmp(colour, os.path.join(a.out, 'Maps', 'la_spa38r.bmp'))
    b.save_bmp(solid, os.path.join(a.out, 'Maps', 'la_spa38ro.bmp'))
    still, eye = pak.quat(np.eye(3)), tuple(float(v) for v in EYE - PIN)
    LOOK = pak.onto((0, 0, 1), (lambda q: q / np.linalg.norm(q))(np.array((0, gun.BORE / 1e3, PIN[2] + FAR_SHOT)) - EYE))
    shot = [('BARREL02_00', {'rot': [(0, still), (flak.FRAMES, still)], 'pos': [(t, (0.0, 0.0, -d)) for t, d in flak.RUN]}),
            ('cameraFPVM', {'rot': [(t, tuple(pak.quat(pak.pitch(u) @ pak.yaw(s) @ LOOK))) for t, u, s in flak.SHAKE], 'pos': [(0, eye), (flak.FRAMES, eye)]})]
    with open(os.path.join(a.out, 'Models', MODEL + '_f02_00.5DS'), 'wb') as f:
        f.write(h5.build(flak.FRAMES, shot))
    parts = []                                          # the shadow: the farthest level, each mesh under the name of the frame it follows
    for f in m['frames']:
        if f.get('lods') and f['name'] not in PANES + EMPTY + ('VIEW02',) and not f['name'].startswith('BILLBOARD'):
            full = [l for l in f['lods'] if len(l['vertices']) > 32 * 4]
            if full:
                parts.append(dict(f, lods=[full[-1]]))
    data = build_shadows.convert(dict(m, frames=parts))
    with open(os.path.join(a.out, 'Models', 's' + MODEL + '.6ds'), 'wb') as f:
        f.write(data)
    print('  shadow: %d parts, %d vertices, %d bytes' % (len(parts), sum(len(f['lods'][0]['vertices']) // 32 for f in parts), len(data)))


def wreck(a):
    donor, world = donor_of(a)
    donor['materials'].append(b.textured(opel.solid(donor), 'cla_spa38.bmp'))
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
    """The hit zones: the gun's and the seats' boxes of the Opel with the Flak, and of the open Opel, which has boards about its bed as this lorry has, the rest. Their
    corners are moved to where this lorry has cab, bonnet, bed, tank and chest."""
    m, other = (h.load(os.path.join(a.game, 'DM%s.4ds' % n)) for n in (DONOR, 'La_OpelAf'))
    seats = {'SEAT00': (0.777, CAB[0], CAB[1]), 'SEAT01': (-0.773, CAB[0], CAB[1]), 'SEAT02': (0.346, -0.05, 0.10), 'SEAT03': (0.05, 0.055, -0.076)}
    base = {f['name']: f for f in m['frames']}
    m['frames'] = [copy.deepcopy(f) for f in m['frames'] if not f['name'].startswith(('D_ZONE', 'EXPL', 'PARTICLE'))]
    names = [f['name'] for f in m['frames']]
    first = len(m['materials'])
    m['materials'] += copy.deepcopy(other['materials'])
    shift = np.array(other['frames'][0]['pos']) - np.array(m['frames'][0]['pos'])
    for f in copy.deepcopy(other['frames']):
        if f['name'].startswith(('D_ZONE', 'EXPL', 'PARTICLE')):
            assert other['frames'][f['parent'] - 1]['name'] == 'BODY'
            f['parent'] = names.index('BODY') + 1
            f['pos'] = tuple(float(v) for v in np.array(f['pos']) + shift)
            if f['name'].startswith('EXPL'):
                f['params'] = base[f['name']]['params']
            for l in f.get('lods') or []:
                for g in l['groups']:
                    g['material'] += first if g['material'] else 0
            m['frames'].append(f)
    world = vehicle_check.VehicleChecker.matrices(m['frames'])
    for i, f in enumerate(m['frames']):
        name = f['name']
        if name == 'HORT02':
            put(f, world, AXIS)
        elif name == 'PARTICLE':
            put(f, world, (0, 1.20, 2.20))
        elif name in seats:
            put(f, world, np.array(world[i][1]) + seats[name])
            world = vehicle_check.VehicleChecker.matrices(m['frames'])
    world = vehicle_check.VehicleChecker.matrices(m['frames'])
    Z = (-3.08, -3.05, 0.70, 0.72, 0.73, 1.45, 1.65, 2.92, 3.00), (-2.975, -2.955, 0.430, 0.447, 0.495, 1.545, 1.620, 2.645, 2.660)
    bed, cab = ((0.38, 0.98, 1.66), (0.52, 1.045, 1.712)), ((0.42, 0.49, 1.44, 1.51, 2.08), (0.43, 0.585, 1.400, 1.505, 2.230))
    chest, tank = (-1.020, -0.600, 0.716, 1.000, -0.340, 0.400), (-0.855, -0.425, 0.390, 0.722, -0.560, 0.060)      # left, right, lower, upper, rear, front
    for i, f in enumerate(m['frames']):
        name = f['name']
        if name.startswith('D_ZONE') or name in ('EXPL_D00', 'EXPL_D01', 'EXPL_D02'):
            k = int(name[6:])
            for l in f['lods']:                         # (the corners themselves are moved: the frames stay)
                V = np.frombuffer(l['vertices'], '<f4').reshape(-1, 8).copy()
                axes, place = np.array(world[i][0]), np.array(world[i][1])
                Q = V[:, :3] @ axes + place
                if name in ('EXPL_D01', 'EXPL_D02'):    # the petrol tank on the left; on the right, in the chest, cans
                    to = tank if k == 1 else (-chest[1], -chest[0], *chest[2:])
                    for d in range(3):
                        Q[:, d] = np.interp(Q[:, d], (Q[:, d].min(), Q[:, d].max()), to[2 * d:2 * d + 2])
                else:
                    on_bed = not name.startswith('EXPL') and (k in (1, 3) or 8 <= k <= 16)
                    z = Q[:, 2].copy()
                    Q[:, 1] = np.interp(Q[:, 1], *(bed if on_bed else cab))
                    Q[:, 2] = np.interp(Q[:, 2], *Z)
                    Q[:, 0] *= shape.WIDE / 1160 if on_bed and k in (3, 8, 9, 10, 11) else 1.0 if on_bed else np.interp(z, (1.45, 1.65, 2.92), (0.835, 0.80, 0.84))
                V[:, :3] = (Q - place) @ np.linalg.inv(axes)
                l['vertices'] = V.astype('<f4').tobytes()
    h.save(m, os.path.join(a.out, 'Models', 'DM%s.4ds' % MODEL))


def group_of(o):
    frame = o['part'].split('__')[0]
    if frame in GUN:
        return 'gun'
    if frame in BED or o['part'] in ('Box25__cross', 'Box25__straps'):
        return 'bed'
    return 'body' if o['paint'] in ('Paint', 'Plate', 'Lens', 'Mesh') and frame not in j.MOVING else 'mech'


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--game', required=True)
    p.add_argument('--flak', required=True)
    p.add_argument('--out', required=True)
    p.add_argument('--stage', default='body,bed,mech,gun,far,wreck,model')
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

    for which in ('body', 'bed', 'mech', 'gun'):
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
        for o in [o for o in parts if (o['part'].split('__')[0] in TURNS + ('VIEW02',)) != (which == 'gun') and o['part'].split('__')[0] != 'Box02']:
            parts.remove(o)                             # the gun turns: it and the lorry throw no shade on each other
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
        lost = tuple('lens light slit hood stalk bead pane handle boss hinges leaves inside pocket frame gutter crease hinge cowlbead wipers backrim crank cap mask block rim hub nuts sill lip kick fuses '
                     'steprim brackets stays tail lamp flap mirrorL mirrorR semaphoreL semaphoreR hooks shacklesL shacklesR springL springR exhaust hanger steering hitch joints irons ribs '
                     'bearers clamps cross straps step hangers latches box cradle sillbead screensill card latch leaves rail cushiona cushionb backa backb panel_ plate_ column lever knob arm inner disci tunnel sockets clips cratea crateb cratec crateirona crateironb crateironc cana canb cannecka canneckb cases shells strip spotL spotR spotarmL spotarmR discL discR discarmL discarmR tailirons taillatches reflectors chestlid rearframe rearribs rearbar rooflip badge back beads posts tankstraps shaftL shaftR spokesL spokesR rearsight trigger'.split())
        keep = ('Loft16__step', 'Loft17__step', 'Tube01__crank', 'BARREL02_00__gripyoke')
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
