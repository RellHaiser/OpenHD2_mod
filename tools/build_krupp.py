"""Builds the game's Krupp lorry, la_krupp: a new Krupp L 2 H 143 "Protze" (Kfz. 70) on the game's frames, its wreck, its shadow and its hit zones.

    SCULTA_EXE=.../sculta blender -b --factory-startup -P tools/build_krupp.py -- --game MODELS --out DIR [--stage body,bed,mech,far,wreck,model] [--draft] [--no-maps]

--game    the game's la_krupp.4ds (the one in Patch.dta: the game loads that) and DMla_krupp.4ds
--out     gets Models/la_krupp.4ds, cla_krupp.4ds, DMla_krupp.4ds, sla_krupp.6ds and Maps/: la_kruppb.bmp (cab, bonnet, wings, grille), la_kruppc.bmp (bed), la_kruppm.bmp (inside,
          wheels, mechanics), la_kruppl.bmp (levels 1 to 3), cla_kruppl.bmp (the wreck); the first three also with the normal and specular maps that OpenHD2 reads
          (_normal.dds, _specular.dds)

The shape is in krupp_source.py and krupp_parts.py, the paint in krupp_paint.py; the steps are those of build_jeep.py. All stages but the last can run at once.
Patch.dta's lorry stands 40 cm further ahead on its frames than the first one did, and nobody had moved the hit zones along: every shot met them too far back. They stand
right here, and the box of the front passenger, which had the name of one in the bed, has its own.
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
import krupp_source as shape      # noqa: E402
import hd2_4ds as h                 # noqa: E402
import paint                        # noqa: E402
import sculta                       # noqa: E402
import surf                         # noqa: E402
import vehicle_check                # noqa: E402
from krupp_paint import burnt, painted      # noqa: E402

MODEL = 'la_krupp'
SHEETS = tuple('telo__skin telo__bonnet Blatnik01__wing Blatnik02__wing Line05__guardL Line05__guardR'.split())      # those of the wreck that are finer
PANES = ('SKLO1', 'SKLO02')
CAB_UP, SHIFT = 0.060, 0.398                            # the seats in the cab; how far ahead of its first frames the lorry stands
UP = {'SEAT00': CAB_UP, 'SEAT01': CAB_UP}
LAMPS = {'LIGHTRE00': (-0.607, 0.892, 2.349), 'LIGHTRE01': (0.607, 0.892, 2.349), 'BILLBOARD00': (-0.607, 0.892, 2.446), 'BILLBOARD01': (0.607, 0.892, 2.446), 'EXHAUST00': (-0.476, 0.474, -2.590)}
METRES = (17.0, 38.0, 75.0, 0.0)                        # up to where each level is drawn
SETS = {'body': 'b', 'bed': 'c', 'mech': 'm', 'far': 'l'}
SIZES = {'body': 2048, 'bed': 2048, 'mech': 2048, 'far': 2048, 'wreck': 1024}
BRIGHT = {'body': 0.170, 'bed': 0.185, 'mech': 0.150, 'far': 0.170, 'wreck': 0.080}
BED = ('Box01', 'Box03', 'Mesh01')

j.MOVING = ('WHEEL', 'DRUM', 'SWHEEL')                  # these stand apart: they throw no shade on the rest
j.WHEELS = {'WH%s%02d' % (s, i): ('FWHEEL', t) for i in range(3) for s, t in (('L', 0), ('R', 180))}
SPARES = {'Circle06': (-1, 0), 'Circle07': (1, 180)}

# Thin rods and small things, by Blender's axis that they are flattened along; those of HALVES with their back beside their front
PRESSED = {1: 'WHEEL__nuts telo__catchL1500 telo__catchR1500 telo__catchL2080 telo__catchR2080 telo__gripL telo__gripR telo__edgelineL telo__edgelineR',
           0: 'Object01__screws Box02__bolts Box01__rimrivetsL Box01__rimrivetsR Mesh01__rivets Box03__rivets telo__cowlbead Line13__knobs', 2: 'telo__hinge'}
HALVES = {1: 'telo__edgeL telo__edgeR Line05__guardbeadL Line05__guardbeadR Blatnik01__bead Blatnik02__bead telo__springR telo__springL telo__shacklesR telo__shacklesL Box01__hooks Line09__springs '
             'Box01__axe Box01__clips Box01__helve Loft02__lever Loft03__lever Loft03__grip Box02__hooks telo__hooks telo__hitch pedals__pedal pedals1__pedal pedals2__pedal',
          0: 'Object01__latchL Object01__latchR Box07__wiperL Box07__wiperR Box07__mirrorL Box07__mirrorR telo__bows Mesh01__hinges Box03__hinges Mesh01__latch Blatnik01__rod Blatnik02__rod '
             'Object01__pipeL Object01__pipeR Box01__rollstraps telo__hoodstraps SWHEEL__spokes', 2: 'Box01__grips AXIS00__steering telo__exhaust Line13__grab'}
BACKED = 'telo__catchL1500 telo__catchR1500 telo__catchL2080 telo__catchR2080 telo__edgelineL telo__edgelineR'.split()       # nobody sees their backs
opel.BACKED = BACKED
opel.SHIFT = 0.0
j.LAYOUTS = {'SWHEEL__rim': lambda o: j.round_about(o, 0, 0.215), 'WHEEL__tire': lambda o: j.round_about(o, 1), 'WHEEL__rim': lambda o: j.round_about(o, 1),
             **{p: opel.pressed(k) for k, q in PRESSED.items() for p in q.split()}, **{p: halves(k) for k, q in HALVES.items() for p in q.split()}}
j.ROUND = ('WHEEL__lugs', 'WHEEL__tire') + tuple(p for q in (*PRESSED.values(), *HALVES.values()) for p in q.split()
                                                 if not p.startswith(('telo__spring', 'Box01__clips', 'Box01__axe', 'telo__hitch', 'pedals', 'Box01__roll', 'telo__hoodstraps')))
j.MIDDLE = 0.0
j.TEXELS = {'Object01__face': 1.5, 'Object01__slats': 1.1, 'Object01__shell': 1.2, 'Object01__boss': 1.3, 'Object01__dark': 0.2, 'Line13__dials': 3.4, 'Line13__dash': 1.2, 'Line13__data': 3.0, 'Mesh03__plate': 1.6,
            'WHEEL__tire': 1.15, 'WHEEL__disc': 1.3, 'WHEEL__hub': 1.2, 'WHEEL__nuts': 1.2, 'DRUM__drum': 0.35, 'telo__lining': 0.7, 'telo__firewall': 0.5, 'telo__floor': 0.8, 'telo__cabback': 0.35, 'telo__seatbox': 0.4,
            'telo__rearwall': 0.35, 'telo__tank': 0.6, 'telo__toolbox': 0.6, 'telo__straps': 0.5, 'Line11__hood': 1.3, 'Line11__under': 0.4,
            'Blatnik01__apron': 0.4, 'Blatnik02__apron': 0.4, 'Blatnik01__stay': 0.4, 'Blatnik02__stay': 0.4, 'Line05__ironsL': 0.4, 'Line05__ironsR': 0.4, 'telo__stubL': 0.4, 'telo__stubR': 0.4,
            'Box01__plate': 1.5, 'Box01__joints': 0.25, 'Box01__cornerjointsL': 0.25, 'Box01__cornerjointsR': 0.25, 'Box03__joints': 0.25, 'Mesh01__joints': 0.25, 'Box01__runners': 0.35,
            'Box01__bearers': 0.35, 'Box01__wellL': 0.4, 'Box01__wellR': 0.4, 'Box01__nook': 0.5, 'Box01__spade': 1.3, 'Box01__hooks': 0.8, 'Box01__roll': 0.8, 'telo__hood': 0.8,
            **{'%s__%s' % (f, q): 0.45 for f, qs in (('telo', 'railR railL cross engine exhaust silencer springL springR shacklesL shacklesR hitch hooks'), ('Prism02', 'shaft'), ('AXIS00', 'beam steering'),
                                                    ('Osy01', 'tube arm case'), ('Osy02', 'tube arm case'), ('Osy03', 'tube arm'), ('Osy04', 'tube arm'), ('Line09', 'springs brackets')) for q in qs.split()}}
INSIDE_OUT = {'telo__skin': -1, 'telo__lining': 1}
FLAT = ('skin', 'bonnet', 'wing', 'lining', 'floor', 'apron', 'disc', 'plate', 'guardL', 'guardR', 'archL', 'archR', 'dash', 'spade', 'nook', 'benches', 'backs')
CURVED = {'telo__skin': 'body', 'telo__bonnet': 'body', 'Blatnik02__wing': 'L', 'Blatnik01__wing': 'R'}
opel.CURVED = CURVED
METAL = np.array((0.001, 0.001, 0.001))
_SKIN = {}


def source_of(frame):
    if frame in j.WHEELS:
        return j.WHEELS[frame][0], j.half_turn(j.WHEELS[frame][1]), None
    if frame in SPARES:
        side, turn = SPARES[frame]
        return 'SPARE', j.half_turn(turn), tuple(v / 1e3 * k for v, k in zip(shape.SPARE, (side, 1, 1)))
    return frame, np.eye(3), None if frame == 'SWHEEL' else 'vehicle'


j.source_of = source_of


def direction(name):
    """A tree of the true surface's points and their normals (Blender's axes): the skin of cowl and bonnet, or a wing."""
    if name not in _SKIN:
        G = shape.skin(shape.BACK, shape.FRONT_Z, 260, 90) if name == 'body' else shape.wing(110, 60) * np.array((1 if name == 'R' else -1, 1, 1))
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

    def seen(c):                                        # its inside is seen behind the windscreen and at the openings
        return part == 'telo__skin' and lv < 2 and (c.x < 1.135 or c.z < 0.75)
    gone = [f for f in bm.faces if which * f.normal.dot(Vector(N[tree.find(f.calc_center_median())[1]])) > 0.6 and not (which < 0 and seen(f.calc_center_median()))]
    bmesh.ops.delete(bm, geom=gone, context='FACES')
    bm.to_mesh(o.data)
    bm.free()


def lugs(name):
    """The bars of the tread on both shoulders, eight points each: Sculta makes closed solids only."""
    V, F, UV = [], [], []
    count, half = 22, 0.0260
    for s in (1, -1):
        for i in range(count):
            t = 2 * math.pi * (i + (0.5 if s > 0 else 0)) / count
            u, v = np.array((math.cos(t), math.sin(t))), np.array((-math.sin(t), math.cos(t)))
            k = len(V)
            for q, (r, w, lean) in enumerate(((0.4280, 0.1035, 0.0), (0.4636, 0.0880, 0.006), (0.4640, 0.0060, 0.032), (0.4500, 0.0040, 0.032))):
                for e in (-1, 1):
                    z, y = u * r + v * (e * half * (1.12, 1.0, 0.85, 0.85)[q] + s * lean)
                    z, y = z * r / math.hypot(z, y), y * r / math.hypot(z, y)      # on the circle: the game takes the wheel's size from its highest corner
                    V.append((z, s * w, y))             # the wheel's outside is Blender's +y
                    UV.append((q * 0.075, e * half + s * lean))
            F += [(k, k + 1, k + 3, k + 2), (k + 2, k + 3, k + 5, k + 4), (k + 4, k + 5, k + 7, k + 6), (k, k + 2, k + 4, k + 6), (k + 1, k + 7, k + 5, k + 3)]
    return opel.solid_blocks(name, V, F, UV, 8)


def parts_of(a, lv, folder, tag=''):
    """The parts of one level as Blender objects, x ahead, y left, z up, in metres; the moving ones beside the vehicle, the levels side by side."""
    glb = os.path.join(folder, '%s_%d.glb' % (tag or 'krupp', lv))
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
    name = 'cla_kruppl' if which == 'wreck' else 'la_krupp' + SETS[which]
    px = j.finish(px, have, have, name, BRIGHT[which])
    b.save_bmp(px, os.path.join(a.out, 'Maps', name + '.bmp'))
    if a.maps and more == 1:
        surface(o, used, keep, os.path.join(a.out, 'Maps', name))


def buckled(o):
    """What the fire leaves: sheets that have warped, the bonnet sprung, the windscreen's frame bent, the boards out of line."""
    frame = o['part'].split('__')[0]
    if frame in j.MOVING:
        return
    side = j.AWAY * o['level']
    P = np.array([v.co for v in o.data.vertices])
    P[:, 1] -= side
    up = np.clip((P[:, 2] - 0.55) / 0.4, 0, 1)
    d = np.stack([paint.noise(P, 2.4, 30 + i) - 0.5 for i in range(3)], 1) * 0.12 + np.stack([paint.noise(P, 7, 40 + i) - 0.5 for i in range(3)], 1) * 0.04
    P += d * up[:, None] * (0.55 if frame in BED else 1.0)                    # (boards that part let the light through)
    hood = np.clip((P[:, 2] - 1.05) / 0.1, 0, 1) * np.exp(-((P[:, 0] - 1.75) / 0.35) ** 2 - (P[:, 1] / 0.35) ** 2)
    P[:, 2] += 0.035 * hood
    if frame == 'Box07':
        P[:, 0] -= 0.42 * (P[:, 2] - 1.47) + 0.10 * np.clip(P[:, 2] - 1.47, 0, 1) * np.sin(P[:, 1] * 3)
    P[:, 1] += side
    o.data.vertices.foreach_set('co', P.ravel())


def for_lorry(arrays):
    """The arrays under the names of the source's frames: one wheel for six places and the two spares, which have no drum."""
    out = {}
    for (frame, lv), (V, F) in arrays.items():
        for to in {'WHEEL': ('FWHEEL', 'SPARE'), 'DRUM': ('FWHEEL',)}.get(frame, (frame,)):
            if (to, lv) in out:
                V0, F0 = out[to, lv]
                out[to, lv] = np.concatenate((V0, V)), np.concatenate((F0, F + len(V0)))
            else:
                out[to, lv] = V, F
    return out


def donor_of(a):
    donor = h.load(os.path.join(a.game, MODEL + '.4ds'))
    world = vehicle_check.VehicleChecker.matrices(donor['frames'])
    moved = {f['name']: np.array(LAMPS[f['name']]) for f in donor['frames'] if f['name'] in LAMPS}
    for i, f in enumerate(donor['frames']):
        x, y, z = f['pos']
        if f['name'] in moved:                          # (the projector that the headlamps hang on looks down by a few degrees)
            above = donor['frames'][f['parent'] - 1]['name']
            axes, at = np.array(world[f['parent'] - 1][0]), moved.get(above, np.array(world[f['parent'] - 1][1]))
            f['pos'] = tuple(float(v) for v in (moved[f['name']] - at) @ np.linalg.inv(axes))
        if f['name'] in UP:
            f['pos'] = (x, y + UP[f['name']], z)
        if f['name'] == 'SWHEEL':
            f['pos'] = tuple(float(q + new / 1e3 - old) for q, new, old in zip(f['pos'], shape.WHEEL_AT, world[i][1]))
            f['rot'] = (-math.sin(shape.WHEEL_TILT / 2), 0.0, 0.0, math.cos(shape.WHEEL_TILT / 2))
        if f['name'] == 'SPECCOLL01':                   # what shots and soldiers meet: the windscreen is higher than the game's
            (y0, z0), (y1, z1), w = shape.SCREEN
            f['pos'], f['scale'] = (x, (y0 + y1) / 2e3, (z0 + z1) / 2e3), (w / 1e3, (y1 - y0) / 2e3, f['scale'][2])
    # A whole axle is put at the right wheel and stretched to the left one as soon as the game runs (C_Vehicle::UpdateStruts). Placed so here, the mesh, which is made
    # for its place, fits then too.
    world = vehicle_check.VehicleChecker.matrices(donor['frames'])
    at = {f['name']: world[i][1] for i, f in enumerate(donor['frames']) if f['name'] in j.WHEELS}
    for f in donor['frames']:
        if f['name'] == 'AXIS00':
            assert '[' not in f['params']                # (an offset would count too)
            left, right = at['WHL00'], at['WHR00']
            f['pos'], f['scale'] = tuple(float(v) for v in right), (1.0, 1.0, math.dist(left, right))
    return donor, vehicle_check.VehicleChecker.matrices(donor['frames'])


def assembled(a):
    donor, world = donor_of(a)
    n, plain = len(donor['materials']), opel.solid(donor)
    donor['materials'] += [b.textured(plain, 'la_krupp%s.bmp' % s) for s in SETS.values()]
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
    donor['materials'].append(b.textured(opel.solid(donor), 'cla_kruppl.bmp'))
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
    """The game's own hit zones, moved ahead to where the lorry is, the cab's up to this one's height; the seats' boxes where the seats are, under their own names."""
    m = h.load(os.path.join(a.game, 'DM%s.4ds' % MODEL))
    donor, places = donor_of(a)
    seats = {f['name']: np.array(places[i][1]) for i, f in enumerate(donor['frames']) if f['name'].startswith('SEAT')}
    old = {'SEAT00': (-0.463, 0.866, 0.423), 'SEAT01': (0.494, 0.866, 0.423), 'SEAT02': (0.707, 1.168, -1.218), 'SEAT03': (-0.720, 1.168, -0.441), 'SEAT04': (0.707, 1.168, -2.198), 'SEAT05': (-0.720, 1.168, -1.932)}
    names = {'SEAT02': 'SEAT01', 'SEAT020': 'SEAT02'}
    world = vehicle_check.VehicleChecker.matrices(m['frames'])
    root = next(i for i, f in enumerate(m['frames']) if f['name'] == 'BODY')
    for i, f in enumerate(m['frames']):
        name = f['name'] = names.get(f['name'], f['name'])
        x, y, z = f['pos']
        if i == root:
            f['pos'] = (x, y, z + SHIFT)
        if name in seats:                               # (the box round a sitting man: with his middle and its height above the seat as they were)
            axes, at = np.array(world[f['parent'] - 1][0]), np.array(world[f['parent'] - 1][1]) + (0, 0, SHIFT)
            was = np.array(world[i][1]) + (0, 0, SHIFT)
            to = np.array((seats[name][0], was[1] + seats[name][1] - old[name][1], seats[name][2] if name > 'SEAT01' else was[2]))
            f['pos'] = tuple(float(v) for v in (to - at) @ np.linalg.inv(axes))
        if name.startswith('D_ZONE') and int(name[6:]) in (1, 2, 3, 4, 9, 10, 11, 17) or name == 'EXPL_D00':
            for l in f['lods']:                         # (the corners themselves are moved: the frames stay)
                V = np.frombuffer(l['vertices'], '<f4').reshape(-1, 8).copy()
                axes, place = np.array(world[i][0]), np.array(world[i][1])
                Q = V[:, :3] @ axes + place
                Q[:, 1] = np.interp(Q[:, 1], (0.40, 0.95, 1.40, 1.45), (0.42, 1.01, 1.47, 1.48))
                V[:, :3] = (Q - place) @ np.linalg.inv(axes)
                l['vertices'] = V.astype('<f4').tobytes()
    h.save(m, os.path.join(a.out, 'Models', 'DM%s.4ds' % MODEL))


def group_of(o):
    frame = o['part'].split('__')[0]
    if frame in BED:
        return 'bed'
    return 'body' if o['paint'] in ('Paint', 'Plate', 'Lens') and frame not in j.MOVING else 'mech'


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
        lost = tuple('lens lensL lensR bead beadL beadR cowlbead edgeL edgeR pane slit under foot rod wiperL wiperR mirrorL mirrorR glassL glassR winkerL winkerR sashL sashR steering bearers runners irons ironsL ironsR stay cushions rests '
                     'backs roll posts seal hood helve spade axe caps inner cross springs springL springR hooks hitch exhaust toolbox lamp tail reflector column lever knob grip pipeL pipeR nook doors'.split())
        left = []                                       # near by the big sheets of level 1, and the rest of level 2: 8,000 vertices
        for lv, take in ((1, lambda p: p in SHEETS), (2, lambda p: p not in SHEETS), (2, None), (3, None)):
            for o in parts_of(a, lv, work, 'w'):
                part = o['part']
                if o['paint'] == 'Glass' or part.split('__')[1] in lost or take and not take(part):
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
