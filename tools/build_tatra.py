"""Builds the Tatra 57 A roadster, la_tatra_c: a new model on the frames of the game's own, its wreck, its shadow and its hit zones.

    SCULTA_EXE=.../sculta blender -b --factory-startup -P tools/build_tatra.py -- --game MODELS --out DIR [--stage body,inside,mech,far,wreck,model] [--draft] [--no-maps]

--game    the game's la_tatra_c.4ds and DMla_tatra_c.4ds (models.dta has them)
--out     gets Models/la_tatra_c.4ds, cla_tatra_c.4ds, DMla_tatra_c.4ds, sla_tatra_c.6ds and Maps/: la_tatra57b.bmp (body, wings, plates, lamps), la_tatra57i.bmp (cabin, seats, hood),
          la_tatra57m.bmp (chrome, wheels, mechanics), la_tatra57l.bmp (levels 1 to 3), cla_tatra57.bmp (the wreck); the first three also with the normal and specular maps
          that OpenHD2 reads (_normal.dds, _specular.dds)

The shape is in tatra_source.py, tatra_parts.py and tatra_inside.py, the paint in tatra_paint.py; the steps are those of build_admiral.py. All stages but the last can run
at once. The game's car has the rig and the names but not the real one's measures: axles, seats, controls, lamps and boxes stand where this car has them (donor_of, zones).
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
import hd2_4ds as h                 # noqa: E402
import paint                        # noqa: E402
import sculta                       # noqa: E402
import surf                         # noqa: E402
import tatra_source as shape        # noqa: E402
import vehicle_check                # noqa: E402
from tatra_paint import burnt, painted      # noqa: E402

MODEL, NAME = 'la_tatra_c', 'la_tatra57'
PANES = ('Object05',)
DOORS = ('DOOR00', 'DOOR01')
WINGS = ('Loft01', 'Loft02', 'Loft05', 'Loft06')
CABIN = ('Mesh06', 'Mesh08', 'Mesh09', 'Object04', 'SWHEEL', 'Prism01', 'pedal00')

# ---- where the frames stand, in metres in the car
_A, _R, _Y = shape.AXLE / 1e3, shape.REAR_AXLE / 1e3, shape.RADIUS / 1e3
PLACED = {'AI00': (0, 0.217, 1.82), 'AI01': (0, 0.220, -2.30), 'EXHAUST0': (-0.336, 0.246, -2.145), 'SMOKE_MOTOR': (0, 0.960, 1.20), 'PROJECTOR00': (0, 0.745, 0.975),
          'LIGHTRE01': (0.400, 0.884, 1.440), 'LIGHTRE00': (-0.400, 0.884, 1.440), 'LIGHTIN01': (0.645, 0.668, 1.530), 'LIGHTIN00': (-0.645, 0.668, 1.530),
          'LIGHTBI01': (0.662, 0.580, -1.715), 'LIGHTBI00': (-0.662, 0.580, -1.715), 'SEAT00': (0.300, 0.515, -0.170), 'SEAT01': (-0.300, 0.515, -0.170), 'SEAT02': (0, 0.535, -1.050),
          'SWHEEL': (0.300, 0.985, 0.180), 'DOOR00': (0.604, 0.640, -0.354), 'DOOR01': (-0.604, 0.640, -0.354),
          'Loft06': (0.60, 0.50, 1.10), 'Loft01': (-0.60, 0.50, 1.10), 'Loft05': (0.60, 0.50, -1.30), 'Loft02': (-0.60, 0.50, -1.30), 'Object14': (0.646, 0.649, 1.589), 'Object13': (-0.646, 0.649, 1.589),
          'Object07': (0.654, 0.561, -1.774), 'Object12': (-0.654, 0.561, -1.774), 'Cylinder02': (0.400, 0.884, 1.400), 'Cylinder03': (-0.400, 0.884, 1.400), 'Object01': (0, 0.318, 1.797), 'Object03': (0, 0.322, -2.273),
          'Rectangle03': (0, 0.318, 1.823), 'Rectangle04': (0, 0.425, -2.187), 'ram': (0, 1.00, 0.35), 'Object05': (0, 1.10, 0.32), 'Mesh05': (0, 0.918, -1.415), 'Mesh06': (0, 0.60, 0.10), 'Mesh08': (0, 0.60, -0.15),
          'Mesh09': (0, 0.40, 0.10), 'Object04': (0, 0.55, -1.05), 'Prism01': (0.008, 0.45, 0.475), 'pedal00': (0.308, 0.56, 0.700), 'Mesh07': (0, 0.60, 0), 'Dummy16': (0, 0.57, -1.70),
          'DWHL00': (-0.520, _Y, _A), 'DWHR00': (0.520, _Y, _A), 'DWHL01': (-0.520, _Y, _R), 'DWHR01': (0.520, _Y, _R),
          'WHL00': (-0.600, _Y, _A), 'WHR00': (0.600, _Y, _A), 'WHL01': (-0.600, _Y, _R), 'WHR01': (0.600, _Y, _R)}
# What soldiers, shots and other vehicles meet: (left, right), (lower, upper), (rear, front); the last two are the windscreen and the open lid
BOXES = {'CENTRE': ((-0.77, 0.77), (0.15, 1.48), (-2.27, 1.80)), 'SPECCOLL00': ((-0.74, 0.74), (0.20, 1.02), (-2.16, 1.70)), 'BODYCOLB00': ((-0.74, 0.74), (0.20, 1.02), (-2.16, 1.70)),
         'SPECCOLL01': ((-0.57, 0.57), (1.02, 1.32), (0.23, 0.36)), 'SPECCOLL02': ((-0.45, 0.45), (0.92, 1.45), (-1.60, -1.40))}
WHEEL_TURN = math.degrees(math.atan2(0.32, 0.947))
HANDS = {'LWC': (-0.184, 0.051, 0.007), 'RWC': (0.179, 0.051, 0.007)}     # on the steering wheel's rim, about its own frame
# The corners of the game's hit zones from the side (z, y) and where this car has them, with the half width there
CORNERS = (((2.10, 0.18), (1.72, 0.24), 0.30), ((1.79, 0.93), (1.52, 0.96), 0.30), ((0.46, 0.17), (0.45, 0.24), 0.68), ((0.43, 1.00), (0.30, 1.08), 0.62), ((-1.61, 0.16), (-1.75, 0.24), 0.70),
           ((-1.07, 0.83), (-0.95, 1.03), 0.62), ((-1.82, 0.16), (-2.16, 0.24), 0.48), ((-1.56, 0.69), (-2.05, 0.60), 0.46))
SEATED = {'SEAT00': (0.300, 0.815, -0.190), 'SEAT01': (-0.300, 0.815, -0.190), 'SEAT02': (0, 1.005, -1.085)}        # (the game's file has the front two swapped: a shot at one hit the other)
METRES = (14.0, 28.0, 55.0, 0.0)                        # up to where each level is drawn
SETS = {'body': 'b', 'inside': 'i', 'mech': 'm', 'far': 'l'}
SIZES = {'body': 2048, 'inside': 2048, 'mech': 2048, 'far': 2048, 'wreck': 1024}
BRIGHT = {'body': None, 'inside': None, 'mech': None, 'far': None, 'wreck': 0.080}

j.MENDED = True
j.MOVING = ('WHEEL', 'SWHEEL')                          # these stand apart: they throw no shade on the rest
j.WHEELS = {'WHL00': 0, 'WHL01': 0, 'WHR00': 180, 'WHR01': 180}
j.MIDDLE = 0.0
j.SHARP = 62

EDGELESS = ('Mesh07__skin', *['%s__panel' % f for f in DOORS])


def about(mid, out, go):
    """The layout `go`, for a thing that turns about Blender's y axis, on one that stands at `mid` and looks towards `out` (the game's axes)."""
    turn = Vector((out[2], -out[0], out[1])).rotation_difference(Vector((0, 1, 0))).to_matrix().to_4x4()
    place = turn @ Matrix.Translation(-Vector((mid[2], -mid[0], mid[1])) / 1e3)

    def done(o):
        o.data.transform(place)
        go(o)
        o.data.transform(place.inverted())
    return done


def lathe(o):
    """A layout for a turned part about Blender's y axis: what looks along it flat, the walls unrolled at their own size."""
    me = o.data
    uv = me.uv_layers.active.data
    wall = [p for p in me.polygons if abs(p.normal.y) < 0.62]
    size = sum(math.hypot(p.center.x, p.center.z) for p in wall) / max(len(wall), 1)
    for p in me.polygons:
        c, n = p.center, p.normal
        mid = math.atan2(c.x, c.z)
        side = 2 if n.y > 0 else 4 if n.y < 0 else 0
        out = n.x * c.x + n.z * c.z > 0
        for l in p.loop_indices:
            v = me.vertices[me.loops[l].vertex_index].co
            if abs(n.y) >= 0.62:
                uv[l].uv = (v.x * (1 if side == 2 else -1) + side, v.z)
            else:
                t = mid + (math.atan2(v.x, v.z) - mid + math.pi) % (2 * math.pi) - math.pi
                uv[l].uv = (t * size, v.y + (7 if out else 9))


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
LAMPS, SIGNALS = ('Cylinder02', 'Cylinder03'), ('Object13', 'Object14', 'Object07', 'Object12')
HALVES = {1: _ALL('handle boss hinges lock inside strap hem', DOORS) + _ALL('roll trim', WINGS) + 'Mesh07__ribs Mesh07__fin Mesh07__pipingL Mesh07__pipingR Mesh07__irons WHEEL__disc '
             'Mesh06__lipR Mesh06__lipL Mesh06__pockets Mesh08__rails Prism01__lever Prism01__knob Prism01__brake pedal00__arma pedal00__armb pedal00__armc ram__brackets Mesh05__arms',
          0: _ALL('lens stalk fit', LAMPS) + _ALL('lens', SIGNALS) + _ALL('bolts', ('Object01', 'Object03')) + _ALL('rim stays', ('Rectangle03', 'Rectangle04')) +
             'Mesh07__frame Mesh07__middle Mesh07__badge Mesh07__point ram__mirrors ram__glasses Mesh06__ledge Mesh06__gloverim Mesh06__boxrim Mesh06__knobs Mesh06__switches '
             'Mesh06__tell Mesh06__clamp Mesh06__collar SWHEEL__spokes SWHEEL__hub SWHEEL__button pedal00__treada pedal00__treadb pedal00__treadc',
          2: 'Mesh07__rim DOOR00__rim DOOR01__rim Mesh05__grip Mesh05__welt Object01__irons Object03__irons Object04__frame Mesh07__springs Mesh07__brakes Mesh07__sills'}
LEANS = 'ram__posts ram__top ram__foot ram__wiperarms ram__wipers'        # as the windscreen does
LATHED = {'WHEEL__cap': ((0, 0, 0), (-1, 0, 0)), 'Mesh06__dialring': ((66, 952, _A * 1e3 - 1000), (0, 0, -1)), 'Mesh07__badgering': ((0, 972, 1410), (0, 0.347, 0.938)),
          **{'%s__%s' % (f, x): ((s * 400, 884, _A * 1e3 + 176), (0, 0, 1)) for f, s in zip(LAMPS, (1, -1)) for x in ('case', 'ring')},
          **{'%s__case' % f: (1e3 * np.array(PLACED[f]), q) for f, q in zip(SIGNALS, ((0.03, 0.36, 0.93), (-0.03, 0.36, 0.93), (0.25, 0.45, -0.85), (-0.25, 0.45, -0.85)))}}      # where they stand and look to
SPARE = 'sparehub sparenut sparedisc'
TURNED = ('WHEEL__tire', 'WHEEL__rim', 'Mesh07__sparetire', 'Mesh07__sparerim')
_spare = lambda go: about(shape.SPARE_AT, shape.SPARE_OUT, go)              # noqa: E731
j.LAYOUTS = {'SWHEEL__rim': lambda o: j.round_about(o, 0, 0.196), **{p: lambda o: j.round_about(o, 1) for p in TURNED[:2]}, **{p: _spare(lambda o: j.round_about(o, 1)) for p in TURNED[2:]},
             **{p: halves(k) for k, q in HALVES.items() for p in q.split()}, **{p: sloped(18.7) for p in LEANS.split()}, **{'Mesh07__' + p: _spare(halves(1)) for p in SPARE.split()},
             **{p: about(mid, out, lathe) for p, (mid, out) in LATHED.items()}, 'Mesh07__bars': halves(0)}
j.ROUND = TURNED + tuple(p for q in (*HALVES.values(), LEANS) for p in q.split() if p.split('__')[1] not in
                         ('ribs', 'irons', 'fit', 'blade', 'ring', 'lens', 'disc', 'glasses', 'lock', 'rails', 'sills', 'springs', 'arms', 'treada', 'clamp', 'pockets', 'lipR', 'lipL')) + ('Mesh07__bars', 'Mesh07__sparehub', 'Mesh07__sparenut', *[p for p in LATHED if p.split('__')[1] != 'ring'])
LOW = 'pan wellR wellL splash tube exhaust silencer springs engine brakes sills tank'
j.TEXELS = {**{'Mesh07__' + x: 0.35 for x in LOW.split()}, 'Object01__irons': 0.35, 'Object03__irons': 0.35, 'AXIS00__beam': 0.35, 'AXIS01__beam': 0.35, 'AXIS01__diff': 0.35,
            'Mesh07__grilleback': 0.3, 'Mesh07__bars': 0.7, 'Mesh07__badge': 4.0, 'WHEEL__drum': 0.3, 'WHEEL__disc': 1.3, 'WHEEL__tire': 1.3, 'WHEEL__cap': 1.6, 'Mesh07__hollow': 0.5,
            'Rectangle03__plate': 1.8, 'Rectangle04__plate': 1.8, **{f + '__lens': 1.6 for f in LAMPS}, 'Mesh06__dial': 5.0, 'Mesh06__dash': 1.3, 'Mesh06__lining': 0.7, 'Mesh06__wall': 0.6, 'Mesh06__kick': 0.7,
            'Mesh06__scuttle': 0.4, 'Mesh06__floor': 0.7, 'Object04__well': 0.5, 'Mesh06__lipR': 0.3, 'Mesh06__lipL': 0.3}
# Sides of a skin that nothing sees: the inside of the body behind its lining, the outside of the lining
INSIDE_OUT = {'Mesh07__skin': -1, 'Mesh06__lining': 1, 'Mesh06__kick': 1, 'Mesh06__cowl': 1, **{'%s__card' % f: 1 for f in DOORS}}
FLAT = ('skin', 'panel', 'wing', 'lining', 'card', 'kick', 'floor', 'dash', 'face', 'wall', 'scuttle', 'grilleback', 'plate', 'pocket', 'board', 'hood', 'lid', 'rest', 'well', 'cushion', 'back', 'rcushion', 'rback', 'lcushion', 'lback')
CURVED = {'Mesh07__skin': 'body', **{'%s__panel' % f: 'body' for f in DOORS}, **{'%s__wing' % f: f for f in WINGS}}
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
            G = (shape.net(shape.front(), 130, 60) if name in ('Loft01', 'Loft06') else shape.wing(shape.rear(), 90, 60)) * np.array((1 if name in ('Loft05', 'Loft06') else -1, 1, 1))
        N = shape.pushed(G, 1.0) - G
        P, N = opel.turned(G) * METAL, opel.turned(N)
        t = KDTree(len(P))
        for i, p in enumerate(P):
            t.insert(p, i)
        t.balance()
        _SKIN[name] = t, N
    return _SKIN[name]


opel.direction = direction


def without(o, which):
    """Takes away the faces that `which` names."""
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if which(f)], context='FACES')
    bm.to_mesh(o.data)
    bm.free()


def bare(o):
    """Takes away what closes a sheet behind its visible face: the edges in the doors' 3 mm gaps. Those of the rumble seat's hatch and of the
    spare wheel's hollow stay, and the one round the grille."""
    tree, N = direction('body')

    def hidden(f):
        p = f.calc_center_median()
        top = f.normal.z > 0.5 and p.x < 0.45 and p.z > 0.60 and o['level'] < 2       # below the cockpit's piping it closes the gap to the lining
        return f.normal.dot(Vector(N[tree.find(p)[1]])) < 0.5 and not (top or p.x < -0.80 and p.z > 0.45 and abs(p.y) < 0.52 or p.x > 1.45)
    without(o, hidden)


def one_side(o, which):
    """Takes away the faces that look inwards (-1) or outwards (1)."""
    import bmesh
    tree, N = direction(CURVED.get(o['part'], 'body'))
    without(o, lambda f: which * f.normal.dot(Vector(N[tree.find(f.calc_center_median())[1]])) > 0.6)


def parts_of(a, lv, folder, tag=''):
    """The parts of one level as Blender objects, x ahead, y left, z up, in metres; the moving ones beside the car, the levels side by side."""
    glb = os.path.join(folder, '%s_%d.glb' % (tag or 'tatra', lv))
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
        if part in INSIDE_OUT or part in CURVED and lv > (2 if frame in WINGS else 1):
            one_side(o, INSIDE_OUT.get(part, -1))
        if part in EDGELESS:
            bare(o)
        if part == 'WHEEL__disc':                       # its back is behind the drum
            without(o, lambda f: f.normal.y < -0.3)
        if part == 'Mesh07__hollow':                    # its outside is in the tail
            at, way = (Vector((q[2], -q[0], q[1])) for q in (shape.SPARE_AT / 1e3, shape.SPARE_OUT))
            without(o, lambda f: f.normal.dot(way) < -0.3 or abs(f.normal.dot(way)) < 0.5 and f.normal.dot(f.calc_center_median() - at) > 0)
        if part == 'Mesh07__bars':
            without(o, lambda f: f.normal.x < -0.2)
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
    """What the fire leaves: sheets that have warped, the bonnet sunk and sprung, the windscreen bent."""
    if o['part'].split('__')[0] in j.MOVING:
        return
    side = j.AWAY * o['level']
    P = np.array([v.co for v in o.data.vertices])
    P[:, 1] -= side
    up = np.clip((P[:, 2] - 0.34) / 0.4, 0, 1)
    d = np.stack([paint.noise(P, 3.0, 30 + i) - 0.5 for i in range(3)], 1) * 0.10 + np.stack([paint.noise(P, 8, 40 + i) - 0.5 for i in range(3)], 1) * 0.032
    P += d * up[:, None]
    hood = np.clip((P[:, 2] - 0.95) / 0.1, 0, 1) * np.exp(-((P[:, 0] - 0.95) / 0.32) ** 2 - (P[:, 1] / 0.28) ** 2)
    P[:, 2] += 0.035 * hood
    glass = np.clip((P[:, 2] - 1.05) / 0.25, 0, 1) * (P[:, 0] > 0)         # the posts lean out of the upright
    P[:, 0] -= 0.10 * glass
    P[:, 1] += 0.05 * glass
    P[:, 1] += side
    o.data.vertices.foreach_set('co', P.ravel())


def leaning(degrees):
    """A turn about the axis to the right, as the file has it, that leans what is upright backwards."""
    return (math.sin(math.radians(degrees / 2)), 0.0, 0.0, math.cos(math.radians(degrees / 2)))


def donor_of(a):
    donor = h.load(os.path.join(a.game, MODEL + '.4ds'))
    F = donor['frames']
    names = {f['name'] for f in F}
    missing = [f for f in (*PLACED, *BOXES, *HANDS) if f not in names]
    assert not missing, (missing, 'this is not the la_tatra_c of models.dta')
    for f in F:                                         # (a frame comes after the one it hangs on)
        name = f['name']
        if name in HANDS:
            f['pos'] = HANDS[name]
        elif name in PLACED or name in BOXES:
            world = vehicle_check.VehicleChecker.matrices(F)
            axes, at = (np.array(v) for v in world[f['parent'] - 1]) if f['parent'] else (np.eye(3), np.zeros(3))
            to = np.array(PLACED[name]) if name in PLACED else np.array(BOXES[name]).mean(1)
            f['pos'] = tuple(float(v) for v in (to - at) @ np.linalg.inv(axes))
        if name in BOXES:
            size = abs(np.frombuffer(f['bbox'], '<f4')[0])
            f['scale'] = tuple(float((q[1] - q[0]) / 2 / size) for q in BOXES[name])
            f['rot'] = (0.0, 0.0, 0.0, 1.0)               # (the game leaves such a box along the car's axes, turned or not)
        if name == 'SWHEEL':
            f['rot'] = leaning(-WHEEL_TURN)
    # A whole axle is put at the right wheel and stretched to the left one as soon as the game runs (C_Vehicle::UpdateStruts). Placed so here, the mesh, which is made
    # for its place, fits then too.
    at = {f['name']: F[f['parent'] - 1]['pos'] for f in F if f['name'] in j.WHEELS}
    for f in F:
        if f['name'] in ('AXIS00', 'AXIS01'):
            assert '[' not in f['params']                # (an offset would count too)
            left, right = at['WHL' + f['name'][4:]], at['WHR' + f['name'][4:]]
            f['pos'], f['scale'] = tuple(right), (1.0, 1.0, math.dist(left, right))
    lamps = [f['name'] for f in F if f['parent'] and F[f['parent'] - 1]['name'] == 'PROJECTOR00']
    assert len(lamps) == 2, lamps                        # (the game makes a beam only for one with exactly two lamps below it)
    return donor, vehicle_check.VehicleChecker.matrices(F)


def solid(donor):
    """A material for paint: opaque, no opacity map, lit like most of the car (the first of the file is darker)."""
    return next(m for m in donor['materials'] if m['flags'] == 0x00840001 and m['diffuse_map'] and m['ambient'][0] > 0.45)


def assembled(a):
    donor, world = donor_of(a)
    n, plain = len(donor['materials']), solid(donor)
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
    donor['materials'].append(b.textured(solid(donor), 'c%s.bmp' % NAME))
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
    """The game's hit zones with their corners moved to where this car has them (CORNERS); the seats' boxes with the seats, the front two on the right sides; the fire's
    effects named as the later vehicles have them."""
    m = h.load(os.path.join(a.game, 'DM%s.4ds' % MODEL))
    world = vehicle_check.VehicleChecker.matrices(m['frames'])
    old = np.array([q[0] for q in CORNERS])
    for i, f in enumerate(m['frames']):
        name = f['name']
        up = np.array(world[f['parent'] - 1][1]) if f['parent'] else np.zeros(3)        # (BODY is not turned)
        if name in SEATED:
            f['pos'] = tuple(float(v) for v in np.array(SEATED[name]) - up)
        if name == 'PARTICLE':
            assert f['params'] == 'PARTID93,SOUNDID20', f['params']
            f['params'] = 'SID20,PFIRE93,PSMOKE78'
            f['pos'] = tuple(float(v) for v in np.array((0, 0.78, 1.05)) - up)
        if name.startswith('D_ZONE') or name == 'EXPL_D00':
            for l in f.get('lods') or []:               # (the corners themselves are moved: the frames stay)
                V = np.frombuffer(l['vertices'], '<f4').reshape(-1, 8).copy()
                axes, place = np.array(world[i][0]), np.array(world[i][1])
                Q = V[:, :3] @ axes + place
                if name == 'EXPL_D00':
                    Q = np.stack([np.interp(Q[:, k], (Q[:, k].min(), Q[:, k].max()), q) for k, q in enumerate(((-0.42, 0.42), (0.28, 1.05), (0.42, 1.62)))], 1)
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
    if frame in CABIN and not piece.startswith('lip') or frame in DOORS and piece in ('card', 'rim', 'lock', 'inside', 'strap', 'pocket', 'hem') \
            or frame == 'Mesh05' and piece in ('rest', 'welt') or frame == 'Mesh07' and piece in ('rim', 'hood', 'straps'):
        return 'inside'
    return 'body' if o['paint'] in ('Paint', 'Plate', 'Lens', 'Red', 'Amber') and frame not in j.MOVING else 'mech'


SHEETS = ('Mesh07__skin', *['%s__panel' % f for f in DOORS], *['%s__wing' % f for f in WINGS])      # those of the wreck that are finer
LEFT = SHEETS + tuple(('Mesh08__rcushion Mesh08__rback Mesh08__lcushion Mesh08__lback Object04__well Object04__cushion Object04__back Mesh07__face Mesh07__frame Mesh07__middle Mesh07__grilleback '
                       'Mesh07__hollow Mesh07__sparetire Mesh07__sparedisc Mesh07__pan Mesh07__wellR Mesh07__wellL Mesh07__tube Mesh05__lid Mesh06__floor Mesh06__scuttle Mesh06__cowl Mesh06__wall Mesh06__dash Mesh06__kick Mesh06__lining '
                       'ram__posts ram__top Object01__blade Object03__blade Rectangle04__plate Cylinder02__case Cylinder03__case Cylinder02__stalk Cylinder03__stalk '
                       'SWHEEL__rim SWHEEL__spokes SWHEEL__hub AXIS00__beam AXIS01__beam WHEEL__disc WHEEL__tire').split())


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
        parts = j.seen_only(parts)
        # the others stay for the shade they throw
        o, names = j.together([o for o in parts if group_of(o) == which], which)
        opel.true_normals(o, names)
        j.layout(o, 0.0016)
        laid_out(a, o, names, which)
        textures(o, names, which, a, painted)
    if 'far' in a.stage:
        j.TEXELS.update({'Mesh07__grilleback': 2.0})     # the bars are only paint there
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
