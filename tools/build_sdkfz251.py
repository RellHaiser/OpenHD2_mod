"""Builds the game's two Sd.Kfz. 251: one new Ausf. C on the frames of la_hakl_Ev (grey, Europe) and la_hakl_Af (sand, Africa), their tracks, wrecks and shadows.

    SCULTA_EXE=.../sculta blender -b --factory-startup -P tools/build_sdkfz251.py -- --game MODELS --out DIR [--stage body,room,mech,far,wreck,model,zones] [--draft]

--game    the game's la_hakl_Ev.4ds and la_hakl_Af.4ds, and their DMla_hakl_?.4ds
--out     gets Models/la_hakl_?.4ds, cla_hakl_?.4ds, DMla_hakl_?.4ds (hit zones), sla_hakl_?.6ds and Maps/: la_sk51?b.bmp (hull), ?i (the crew's room), ?m (wheels, mechanics, tools), ?l (levels 1 to 3),
          ?k and ?h (the tracks, solid and with holes), cla_sk51?.bmp and cla_sk51?k, ?h (the wreck); ? is e (grey) or d (sand);
          _normal.dds and _specular.dds for ?b, ?i, ?m and ?k

The shape is in sdkfz251_source.py and sdkfz251_parts.py, the tracks in sdkfz251_tracks.py, the paint in sdkfz251_paint.py; the steps are those of build_jeep.py. All stages
but the last can run at once. Both cars' parts are modelled and laid out once; the desert car has its seats and its floor higher, as its crew sits higher, and no shield.
The frames stay the game's but for the headlamps' light, the seat at the rear left (it was 18 cm lower than the others) and the front axle. The hit zones keep the game's shape; their
armour is thinner (`zones`).
"""
import argparse
import json
import math
import os
import re
import sys

import bpy
import numpy as np
from mathutils import Matrix

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_kuebel as kb           # noqa: E402    (these three have settings of build_jeep of their own: all are replaced below)
import build_panzer3j as pz         # noqa: E402
import build_opel as opel           # noqa: E402
import build_jeep as j              # noqa: E402
import build_mg34 as b              # noqa: E402
import build_shadows                # noqa: E402
import build_tiger as t             # noqa: E402
import hd2_4ds as h                 # noqa: E402
import paint                        # noqa: E402
import sculta                       # noqa: E402
import sdkfz251_source as shape     # noqa: E402
import sdkfz251_tracks as tracks    # noqa: E402
import surf                         # noqa: E402
import surface_maps                 # noqa: E402
import vehicle_check                # noqa: E402
from sdkfz251_paint import LOOKS, burnt, painted      # noqa: E402
from sdkfz251_parts import PLAIN    # noqa: E402

CARS = {'la_hakl_Ev': 'e', 'la_hakl_Af': 'd'}
M = 1e-3
RISE = shape.RISE * M
# What the desert car calls the frames (the source has the names of la_hakl_Ev), what it has not
CALLED = {'e': {'kolecko': 'kolecko[14', 'FLOOR': 'telo', 'TELOE': 'telo', 'TELOA': None, 'SPARE': 'Object21'},
          'd': {'kolecko': 'kolecko[14', 'FLOOR': 'telo', 'TELOE': None, 'TELOA': 'telo', 'SPARE': 'Object21', 'Loft01': None, 'Mesh04': 'Mesh01', 'Mesh01': 'Line03', 'f_svetlo01': 'svetlo0', 'f_svetlo02': 'svetlo'}}
HIGHER = {'e': {}, 'd': {'FLOOR': RISE, 'AXIS00': 0.079, **{'Rectangle' + n: RISE for n in '01 13 14 15 16 17 18 19'.split()}}}      # metres
LAMPS = {'LIGHTRE01': (0.718, 0.993, 2.113), 'LIGHTRE00': (-0.694, 0.993, 2.113)}
SEATS = {'e': {n: 0.674 for n in ('SEAT02', 'SEAT03', 'SEAT04', 'SEAT05')}, 'd': {}}      # heights
KEPT = ('VIEW00', 'VIEW01')
GONE = ('Stojan',)                                      # a picture of a gun's mount inside the closed cab
STRIPS = {'STRIPR00': 1, 'STRIPL00': -1}
METRES = (15.0, 32.0, 62.0, 0.0)                        # up to where each level is drawn
SETS = {'body': 'b', 'room': 'i', 'mech': 'm', 'far': 'l'}
SURFACES = 'body', 'room', 'mech'                          # these get a normal and a specular map, the second of half the size
j.SMALLER = 1
SIZES = {'body': 2048, 'room': 2048, 'mech': 2048, 'far': 2048, 'wreck': 1024}
BRIGHT = {'e': (0.205, 0.235, 0.165, 0.190, 0.085), 'd': (0.330, 0.300, 0.215, 0.270, 0.090)}


def side_by_side(o):
    """A layout for one or two tyres or rims on the same axle."""
    j.round_about(o, 1)
    me = o.data
    y = np.array([v.co.y for v in me.vertices])
    if np.ptp(y) > 0.06:
        for p in me.polygons:
            if p.center.y > (y.min() + y.max()) / 2:
                for l in p.loop_indices:
                    me.uv_layers.active.data[l].uv[0] += 10


t.shape, t.tracks, t.KEPT, t.STRIPS = shape, tracks, KEPT, STRIPS
opel.BACKED = ()
j.AWAY = 10.0
j.MOVING = ('FWHEEL', 'WHEELO', 'WHEELI', 'SPROCKET', 'SPARE', 'TELOA', 'Loft01')      # these stand apart: they throw no shade on the rest
j.MIDDLE, j.SHARP, j.PACK = 0.0, 40, 'CONCAVE'
TURNED = tuple(w + q for w in ('WHEELO', 'WHEELI', 'SPROCKET', 'SPARE') for q in ('__tires', '__tire', '__rims', '__rim'))
j.ROUND = tuple(PLAIN) + ('FWHEEL__lugs', 'FWHEEL__tire') + TURNED
j.LAYOUTS = {**{p: pz.face_on for p in PLAIN}, 'FWHEEL__tire': lambda o: j.round_about(o, 1), **{p: side_by_side for p in TURNED}}
j.TEXELS = {'telo__nose': 1.35, 'telo__plate': 1.7, 'Line03__plate': 1.5, 'zaddver1__leaf': 1.15, 'zaddvere__leaf': 1.15, 'telo__glacis': 1.1, 'telo__bonnetsideR': 1.6, 'telo__bonnetsideL': 1.6,
            'Object21__roll': 1.2, 'Object21__ropes': 0.9, 'telo__radiofront': 1.6, 'FWHEEL__disc': 1.2, 'WHEELO__discs': 1.0, 'telo__visors': 1.2,
            **{'telo__' + q: 0.45 for q in 'tub chassis struts drives idlerarms bumper underL underR'.split()}, **{q: 0.45 for q in ('kolecko__bars', 'kolecko__arms', 'kolecko__axles', 'AXIS00__beam', 'AXIS00__steering')},
            'FWHEEL__back': 0.4, 'FWHEEL__tire': 1.0, 'WHEELO__tires': 0.7, 'WHEELI__tires': 0.7, 'SPROCKET__tires': 0.7, 'telo__lining': 0.9, 'FLOOR__floor': 1.0, 'FLOOR__lockers': 0.6,
            'telo__bolts': 0.8, 'telo__inbolts': 0.7, 'telo__hooks': 0.7, 'telo__welds': 0.5, 'telo__posts': 0.6, 'telo__frames': 0.8}
OPENED = ('roll', 'pad', 'wing', 'flap', 'coverR', 'coverL', 'hood', 'spade')
FLAT = tuple(q for q in 'sideR sideL lowR lowL cornerR cornerL bonnetsideR bonnetsideL underR underL glacis roof bonnet nose tub chassis leaf boxesR boxesL shield wall lining'.split())
LOST = ('lens', 'lensR', 'lensL', 'cover', 'hood', 'roll', 'ropes', 'shaft', 'shaftclips', 'spadeshaft', 'hammershaft', 'axehandle', 'pad', 'straps', 'cans', 'canteens', 'cantops', 'extinguisher', 'battens')
WHEEL_X = 0.770, 0.745                                  # the tracks' middle, the front wheels'


def source_of(world, called):
    """j.source_of for one car: height and place along of a wheel are its frame's, X is from the car's middle (the game's stand a centimetre to the right)."""
    def f(frame):
        m = re.match(r'WH([LR])0(\d)$', frame)
        if not m:
            return frame, np.eye(3), 'vehicle'
        k, i = 1 if m.group(1) == 'R' else -1, int(m.group(2))
        _, y, z = world[frame][1]
        turn = j.half_turn(0 if k > 0 else 180)
        if i == 0:
            turn = turn * (called['radius'] / (shape.FWHEEL * M))
        return {0: 'FWHEEL', 1: 'SPROCKET', 8: 'WHEELI'}.get(i, 'WHEELO' if i % 2 else 'WHEELI'), turn, (k * WHEEL_X[i == 0], y, z)
    return f


def lugs(name):
    """The blocks on the shoulders of the front tyres, six points each: Sculta makes closed solids only."""
    V, F, UV = [], [], []
    count, half, r = 36, 0.0172, shape.FWHEEL * M
    for s in (1, -1):
        for i in range(count):
            a = 2 * math.pi * (i + (0.5 if s > 0 else 0)) / count
            u, v = np.array((math.cos(a), math.sin(a))), np.array((-math.sin(a), math.cos(a)))
            k = len(V)
            for q, (e_, w) in enumerate(((r - 0.032, 0.0800), (r, 0.0560), (r, 0.0320))):
                for e in (-1, 1):
                    z, y = u * e_ + v * e * half * (1.0 if q else 1.15)
                    V.append((z, s * w, y))
                    UV.append((q * 0.026, e * half))
            F += [(k, k + 1, k + 3, k + 2), (k + 2, k + 3, k + 5, k + 4), (k, k + 2, k + 4), (k + 1, k + 5, k + 3)]
    return opel.solid_blocks(name, V, F, UV)


def parts_of(a, lv, folder, tag):
    """The parts of one level as Blender objects, x ahead, y left, z up, in metres; the moving ones beside the vehicle, the levels side by side."""
    glb = os.path.join(folder, '%s_%d.glb' % (tag, lv))
    if os.path.exists(glb):
        os.remove(glb)
    code, said = sculta.run(shape.text(lv), glb)
    if code or not os.path.exists(glb):
        raise SystemExit(said)
    bpy.ops.import_scene.gltf(filepath=glb)
    if lv == 0:
        lugs('FWHEEL__lugs')
    out = []
    bpy.context.view_layer.update()
    for o in [o for o in bpy.data.objects if o.type == 'MESH' and 'part' not in o]:
        part = o.name.split('.')[0]
        frame, piece = part.split('__')
        place = o.matrix_world.copy()
        o.data = o.data.copy()
        o.data.transform(place)
        o.matrix_world = Matrix()
        o.parent = None
        o['part'], o['paint'], o['level'] = part, o.data.materials[0].name.split('.')[0], lv
        if not o.data.uv_layers:
            o.data.uv_layers.new(name='UVMap')
        if piece in OPENED:
            opel.opened(o)
        if frame in j.MOVING:
            o.data.transform(Matrix.Translation((j.AWAY * (1 + j.MOVING.index(frame)), 0, 0)))
        o.data.transform(Matrix.Translation((0, j.AWAY * lv, 0)))
        out.append(o)
    return out


def textures(o, names, which, a, how):
    """build_jeep's texture(), with the slow part (places, shade, edges) done once for both paints."""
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
    noise = kb.kept(surf.par(paint.noise))
    known = surface_maps.frames(o, size) if which in SURFACES else None
    for paint_ in a.paints:
        keep = {} if known else None
        colour = how(p, nrm[used].astype(float), ids[used], names, ao, d.astype(float), noise, j.letters, LOOKS[paint_], *(() if keep is None else (keep,)))
        px = np.zeros((size, size, 3))
        px[used] = np.clip(colour / 255, 0, 1)
        have = used
        if more > 1:
            k = size // more
            weight = used.reshape(k, more, k, more).sum((1, 3))
            px, have = px.reshape(k, more, k, more, 3).sum((1, 3)) / np.maximum(weight, 1)[..., None], weight > 0
        name = 'cla_sk51%s.bmp' % paint_ if which == 'wreck' else 'la_sk51%s%s.bmp' % (paint_, SETS[which])
        px = j.finish(px, have, have, name, BRIGHT[paint_][tuple(SIZES).index(which)])
        b.save_bmp(px, os.path.join(a.out, 'Maps', name))
        if keep:
            j.surface(o, used, keep, os.path.join(a.out, 'Maps', name[:-4]), known)


def group_of(o):
    frame, piece = o['part'].split('__')
    if frame in ('FLOOR', 'TELOE', 'TELOA') or frame.startswith('Rectangle') or o['paint'] in ('Inside', 'Seat', 'Dial', 'Can', 'Wool') or piece in (
            'extinguisher', 'extfit', 'straps', 'cantops', 'radiofit', 'wallfit', 'bar'):
        return 'room'
    return 'body' if o['paint'] in ('Paint', 'Plate') and (frame == 'Loft01' or frame not in j.MOVING) else 'mech'


def buckled(o):
    """What the fire leaves: thin sheet that has warped. The armour stays as it was."""
    frame, piece = o['part'].split('__')
    if not (frame in ('Mesh01', 'Line03', 'Mesh04', 'Line01', 'Vyfuk01', 'FLOOR') or frame.startswith('Rectangle') or piece.startswith(('cover', 'boxes', 'boxlids'))) or piece == 'tread':
        return
    side = j.AWAY * o['level']
    P = np.array([v.co for v in o.data.vertices]) - (0, side, 0)
    P += np.stack([paint.noise(P, 2.4, 30 + i) - 0.5 for i in range(3)], 1) * 0.10 + np.stack([paint.noise(P, 8, 40 + i) - 0.5 for i in range(3)], 1) * 0.03
    o.data.vertices.foreach_set('co', (P + (0, side, 0)).ravel())


def for_car(arrays, paint_):
    """The arrays of what this car has, under the names of its frames."""
    out = {}
    called, higher = CALLED[paint_], HIGHER[paint_]
    n = shape.PLATES['bonnet'].n                         # the spare wheel lies on the bonnet, its outside up
    ahead = np.array((0, -n[2], n[1]))
    turn = np.array((n, ahead, np.cross(n, ahead)))
    at = shape.PLATES['bonnet'].at(x=0, z=1447, h=44) * M
    for (frame, lv), (V, F) in arrays.items():
        name = called.get(frame, frame)
        if name is None:
            continue
        V = V + np.array((0, higher.get(frame, 0), 0, 0, 0, 0, 0, 0))
        if frame == 'SPARE':
            V[:, :3], V[:, 3:6] = V[:, :3] @ turn + at, V[:, 3:6] @ turn
        key = name, lv
        out[key] = kb.joined(out[key], (V, F)) if key in out else (V, F)
    return out


def donor_of(a, model):
    paint_ = CARS[model]
    donor = h.load(os.path.join(a.game, model + '.4ds'))
    frames = donor['frames']
    world = vehicle_check.VehicleChecker.matrices(frames)
    for i, f in enumerate(frames):
        old, new = world[i][1], None
        if f['name'] in LAMPS:
            new = LAMPS[f['name']]
        if f['name'] in SEATS[paint_]:
            new = (old[0], SEATS[paint_][f['name']], old[2])
        if new:                                         # (what they hang on is not turned)
            f['pos'] = tuple(float(q + v - w) for q, v, w in zip(f['pos'], new, old))
    # A whole axle is put at the right wheel and stretched to the left one as soon as the game runs (C_Vehicle::UpdateStruts). Placed so here, the mesh, which is made
    # for its place, fits then too.
    at = {f['name']: frames[f['parent'] - 1]['pos'] for f in frames if re.match(r'WH[LR]00$', f['name'])}
    for f in frames:
        if f['name'] == 'AXIS00':
            assert '[' not in f['params']                # (an offset would count too)
            f['pos'], f['scale'] = tuple(at['WHR00']), (1.0, 1.0, math.dist(at['WHL00'], at['WHR00']))
    places = vehicle_check.VehicleChecker.matrices(frames)
    world = {f['name']: q for f, q in zip(frames, places)}
    old, wheels = {}, {1: {}, -1: {}}
    for f in frames:
        m = re.match(r'WH([LR])0(\d)$', f['name'])
        if m:
            y = [q[1] for q in vehicle_check.VehicleChecker.points(f, world[f['name']])]
            old[f['name']] = min(y), max(y)
            at_ = world[f['name']][1]
            wheels[1 if m.group(1) == 'R' else -1][int(m.group(2))] = (at_[2], at_[1], (max(y) - min(y)) / 2)
    j.source_of = source_of(world, {'radius': wheels[1][0][2]})
    return donor, places, world, old, wheels


def outfit(model, places, world, old, wheels, solid, keyed):
    t.put_tracks(model, world, wheels, solid, keyed)
    t.specks(model, world, old)


def holes_of(donor):
    return next(m for m in donor['materials'] if m['flags'] & 0x20000000 and m['diffuse_map'])


def assembled(a, model):
    paint_ = CARS[model]
    donor, places, world, old, wheels = donor_of(a, model)
    n, plain = len(donor['materials']), opel.solid(donor)
    donor['materials'] += [b.textured(plain, 'la_sk51%s%s.bmp' % (paint_, s)) for s in (*SETS.values(), 'k')]
    donor['materials'].append(dict(b.textured(holes_of(donor), 'la_sk51%sh.bmp' % paint_), flags=0x30048001))
    work = os.path.join(a.out, 'work')
    sets = [(for_car(np.load(os.path.join(work, s + '.npy'), allow_pickle=True)[0], paint_), n + 1 + i) for i, s in enumerate(SETS)]
    out = j.assembled(donor, sets, places, METRES, KEPT + GONE + tuple(STRIPS), 1.0)
    outfit(out, places, world, old, wheels, n + 5, n + 6)
    for f in out['frames']:
        if f['name'] in GONE:
            f['lods'] = [j.tiny(n + 1)]
    for eye in ('CAMERAFPV', 'CAMERAFPV0'):
        t.see_through(out, places, eye=eye, wide=40, high=16, reach=0.6, lean=-0.3)          # (the front plate and its visors, not what is on the bonnet)
    clear_view(out, places)
    out = h.without_unused_materials(out)
    print(model)
    j.report(out)
    h.save(out, os.path.join(a.out, 'Models', model + '.4ds'))
    shadow(a, model, out, world, wheels)


def clear_view(model, places):
    """The rest of what the two in front would see of their own front plate: the backs of the visors' fittings, bolts and welds on its outside. Only faces that look at their eyes go."""
    at = {f['name']: q for f, q in zip(model['frames'], places)}
    eyes = [np.array(at[n][1]) for n in ('CAMERAFPV', 'CAMERAFPV0')]
    plate, n = shape.PLATES['glacis'], 0
    for i, f in enumerate(model['frames']):
        if f['name'] != 'telo':
            continue
        q = np.array(list(vehicle_check.VehicleChecker.points(f, places[i])))
        off = (q - plate.at(x=0, z=520) * M) @ plate.n
        there = (np.abs(off - 0.02) < 0.07) & (np.abs(q[:, 0]) < 0.70) & (q[:, 1] > 1.422) & (q[:, 1] < 1.652)
        for g in f['lods'][0]['groups']:
            t_ = np.frombuffer(g['faces'], '<u2').reshape(-1, 3)
            way = np.cross(q[t_[:, 1]] - q[t_[:, 0]], q[t_[:, 2]] - q[t_[:, 0]])
            hit = there[t_].all(1) & np.any([((e - q[t_[:, 0]]) * way).sum(1) > 0 for e in eyes], 0)
            n += int(hit.sum())
            g['faces'] = t_[~hit].astype('<u2').tobytes()
    print('  and without %d faces of fittings on it' % n)


def shadow(a, model, m, world, wheels):
    """What throws the shadow: the farthest level, each mesh under the name of the frame it follows, and a belt round the wheels."""
    parts = []
    for f in m['frames']:
        if f['name'] in STRIPS:
            side = STRIPS[f['name']]
            P, _ = tracks.path(wheels[side])
            V, F = t.tracks.t.ribbon(P, *tracks.t.rows(P), tracks.X0, tracks.OUT, tracks.X1, tracks.OUT, 0, 1, (0, 1))
            if side < 0:
                V, F = V * (-1, 1, 1, -1, 1, 1, 1, 1), F[:, ::-1]
            v, q = j.packed(V, F, place=world[f['name']])
            parts.append(dict(f, lods=[{'vertices': v, 'groups': [{'faces': q}]}]))
        elif f.get('lods') and f['name'] not in KEPT and not f['name'].startswith('BILLBOARD'):
            full = [l for l in f['lods'] if len(l['vertices']) > 32 * 4]
            if full:
                parts.append(dict(f, lods=[full[-1]]))
    data = build_shadows.convert(dict(m, frames=parts))
    with open(os.path.join(a.out, 'Models', 's' + model + '.6ds'), 'wb') as f:
        f.write(data)
    print('  shadow: %d parts, %d vertices, %d bytes' % (len(parts), sum(len(f['lods'][0]['vertices']) // 32 for f in parts), len(data)))


def wreck(a, model):
    paint_ = CARS[model]
    donor, places, world, old, wheels = donor_of(a, model)
    n, plain = len(donor['materials']), opel.solid(donor)
    donor['materials'] += [b.textured(plain, 'cla_sk51%s%s.bmp' % (paint_, s)) for s in ('', 'k')]
    donor['materials'].append(dict(b.textured(holes_of(donor), 'cla_sk51%sh.bmp' % paint_), flags=0x30048001))
    mine = for_car(np.load(os.path.join(a.out, 'work', 'wreck.npy'), allow_pickle=True)[0], paint_)
    have = {k[0] for k in mine}
    gone = [f['name'] for f in donor['frames'] if f.get('lods') and j.source_of(f['name'])[0] not in have and f['name'] not in KEPT + tuple(STRIPS) and not f['name'].startswith('BILLBOARD')]
    m = j.assembled(donor, [(mine, n + 1)], places, (0, 26.0, 55.0, 0.0), KEPT + tuple(STRIPS) + tuple(gone), 1.0)
    outfit(m, places, world, old, wheels, n + 2, n + 3)
    for f in m['frames']:
        if f['name'] in gone:
            f['lods'] = [j.tiny(n + 1)]
    m = h.without_unused_materials(j.meshes_only(m, KEPT))
    print('c' + model, 'gone:', gone)
    j.report(m)
    h.save(m, os.path.join(a.out, 'Models', 'c' + model + '.4ds'))


def track_maps(a, name, look, burnt_=False):
    keep = None if burnt_ else {}
    solid, keyed, full = tracks.textures(surf.par(paint.noise), look.dust, (0.30 if look.camo else 0.0) + 0.42 * look.dusty, burnt_, keep)
    b.save_bmp(solid[::-1] / 255, os.path.join(a.out, 'Maps', name + 'k.bmp'))
    tracks.save_keyed(keyed, full, os.path.join(a.out, 'Maps', name + 'h.bmp'))
    if keep:
        t.track_surface(keep, os.path.join(a.out, 'Maps', name + 'k'))


def zones(a, model):
    """The game's hit zones with thinner armour. In the game the nose, the bonnet and the glacis take 1,750 off a hit (material 16): a 2 cm shell, which has 1,400, could never do anything there, and the desert
    car's sides have 1,500 HP. Here every plate takes 800 (15) and has 1,000 HP: two hits of 2 cm on one plate, and still nothing for rifles and machine guns. The floor stays as it is, for mines."""
    m = h.load(os.path.join(a.game, 'DM%s.4ds' % model))
    plates = [f for f in m['frames'] if f['name'].startswith('D_ZONE') and f['name'] != 'D_ZONE00']
    for f in plates:
        f['params'] = re.sub(r'matid\d+', 'matid15', re.sub(r'HP\d+', 'HP1000', f['params']))
    if len(plates) != 14 or any(f['params'] != 'HP1000,matid15' for f in plates):
        raise ValueError('other hit zones than expected')
    h.save(m, os.path.join(a.out, 'Models', 'DM%s.4ds' % model))


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--game', required=True)
    p.add_argument('--out', required=True)
    p.add_argument('--stage', default='body,room,mech,far,wreck,model,zones')
    p.add_argument('--paints', default='e,d')
    p.add_argument('--draft', action='store_true', help='textures of half the size, less tightly packed')
    p.add_argument('--repaint', action='store_true', help='only paint again what an earlier run has laid out')
    a = p.parse_args(sys.argv[sys.argv.index('--') + 1:])
    a.stage, a.paints = a.stage.split(','), a.paints.split(',')
    work = os.path.join(a.out, 'work')
    for d in (work, os.path.join(a.out, 'Models'), os.path.join(a.out, 'Maps')):
        os.makedirs(d, exist_ok=True)
    if a.draft:
        j.PACK = 'AABB'                                 # (the close packing takes a minute)
    if 'mech' in a.stage:
        for paint_ in a.paints:
            track_maps(a, 'la_sk51' + paint_, LOOKS[paint_])
            track_maps(a, 'cla_sk51' + paint_, LOOKS[paint_], True)
    for which in [s for s in a.stage if s in SIZES]:
        how = burnt if which == 'wreck' else painted
        if a.repaint:
            bpy.ops.wm.open_mainfile(filepath=os.path.join(os.path.abspath(work), which + '.blend'))
            o = bpy.data.objects[which]
            for x in bpy.context.selected_objects:
                x.select_set(False)
            o.select_set(True)
            bpy.context.view_layer.objects.active = o
            names = json.loads(o['names'])
        else:
            bpy.ops.wm.read_factory_settings(use_empty=True)
            parts = [o for lv in ((0,) if which in ('body', 'room', 'mech') else (1, 2, 3)) for o in parts_of(a, lv, work, which)]
            if which == 'wreck':
                for o in [o for o in parts if (o['part'].split('__')[1] in LOST or re.match(r'Rectangle\d+__rim', o['part'])) and not o['part'].startswith('SPARE')]:
                    parts.remove(o)
                    bpy.data.objects.remove(o)
                for o in parts:
                    buckled(o)
            parts = j.seen_only(parts)                  # (the other groups stay for the shade they throw)
            o, names = j.together([o for o in parts if which in ('far', 'wreck') or group_of(o) == which], which)
            t.FLAT = FLAT
            t.flat_normals(o, names)
            j.layout(o, 0.0022 if which == 'wreck' else 0.0016)
            kb.laid_out(a, o, names, which)
        textures(o, names, which, a, how)
    if 'model' in a.stage:
        for model, paint_ in CARS.items():
            if paint_ in a.paints:
                assembled(a, model)
                wreck(a, model)
    if 'zones' in a.stage:
        for model, paint_ in CARS.items():
            if paint_ in a.paints:
                zones(a, model)


if __name__ == '__main__':
    main()
