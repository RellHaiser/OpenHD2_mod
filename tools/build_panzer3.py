"""Builds the Panzerkampfwagen III Ausf. E: new meshes and textures on the frames of the game's Panzer III, in grey, for the desert and under whitewash, and their wrecks.

    SCULTA_EXE=.../sculta blender -b --factory-startup -P tools/build_panzer3.py -- --game MODELS --out DIR [--tank europe] [--stage body,turret,mech,far,wreck,model]
                                                                                    [--draft] [--shape] [--repaint]

--game    the unpacked game's models: la_Panzer III, la_Panzer IIIAf and what belongs to them. Names, seats and driving stay the game's
--tank    europe (la_Panzer III), desert (la_Panzer IIIAf) or winter (la_Panzer IIIW: the game has none, so that one is a new vehicle for new missions)
--out     gets Models/<model>.4ds, c<model>.4ds (wreck), s<model>.6ds (shadow), for the winter tank also its hit zones (DM) and shots (.5DS), and Maps/<name>.bmp (hull), ..t.bmp (turret),
          ..m.bmp (wheels, small things), ..l.bmp (levels 1 to 3), ..k.bmp and ..h.bmp (the tracks: solid, with holes), c<name>.bmp and cla_pz3ek/h.bmp; normal and specular maps
          (.dds) of the hull, the turret, the small things and the solid track
--shape   no textures, to look at the shape

The six road wheels move to the places they have on the real tank, the machine gun beside the driver to its place in the plate, and the crew's eyes to what they look
through here.
The shape is in panzer3_source.py, panzer3_parts.py and panzer3_tracks.py, the paint in panzer3_paint.py; the steps are those of build_tiger.py. docs/Vehicle_Pipeline.md explains them.
"""
import argparse
import math
import os
import re

import sys

import bpy
import numpy as np
from mathutils import Matrix

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_tiger as t             # noqa: E402  (first: it sets up the same tables of build_jeep)
import build_jeep as j              # noqa: E402
import build_mg34 as b              # noqa: E402
import build_shadows                # noqa: E402
import hd2_4ds as h                 # noqa: E402
import hd2_5ds as h5                # noqa: E402
import paint                        # noqa: E402
import panzer3_paint as colours     # noqa: E402
import panzer3_parts as plan        # noqa: E402
import panzer3_source as shape      # noqa: E402
import panzer3_tracks as tracks     # noqa: E402
import vehicle_check                # noqa: E402

# model, the game's one it is made from, textures, paint, kind
TANKS = {'europe': ('la_Panzer III', 'la_Panzer III', 'pz3e', colours.EUROPE, ''),
         'desert': ('la_Panzer IIIAf', 'la_Panzer IIIAf', 'pz3eaf', colours.DESERT, 'desert'),
         'winter': ('la_Panzer IIIW', 'la_Panzer III', 'pz3ew', colours.WINTER, 'winter')}
t.shape, t.tracks = shape, tracks
ABOVE = 26                                               # degrees: the backs of the visor are taken away up to the upper edge of the driver's opening
t.KEPT = ('VIEW00', 'VIEW01', 'Zamerovac01', 'VIEW02', 'Zamerovac010', 'Zamerovac02', 'VIEW03', 'ChamferBox03')
KEPT, STRIPS, TURRET = t.KEPT, t.STRIPS, t.TURRET
j.MOVING = ('ROA', 'SPR', 'IDL')
j.PACK = 'CONVEX'
TURNING = ('vez', 'Mesh01', 'Mesh04', 'Box04', 'Box19', 'poklop', 'Celo_veze01', 'BARREL02_00')
M = 1e-3
SURFACE = False                                          # normal and specular maps: a tank whose `painted` and `textures` take `keep` says True (this one below)
CLOSE = {}                                               # frame: pieces of the first far level in the wreck's near one (`lighter`); without any the wreck has three levels, with 20,000 vertices near
WRECK = 'cla_pz3e'                                        # the burnt tracks' textures
# These tables are the Ausf. E's; another tank sets its own after importing this file.
t.FLAT = ('upper', 'tub', 'overhang', 'walls', 'door', 'airboxes', 'gridframes', 'fender', 'flaps', 'lip', 'escape', 'visor', 'visorcheeks', 'apron', 'strip', 'case', 'caselid',
          'block', 'rack', 'far')
ROLLERS = ('Cylinder46', 'Cylinder47', 'Cylinder48', 'Cylinder21', 'Cylinder22', 'Cylinder04')
FENDERS = ('Loft04', 'Loft05')
j.ROUND = (*('telo__' + x for x in ('gearbolts', 'drivebolts', 'escapebolts', 'rearbolts', 'padbolts', 'visorbolts', 'mgbolts', 'nosebolts', 'shacklebolts', 'gridbolts', 'aerialbolts', 'wires', 'hatchlocks', 'decklocks', 'deckholes', 'scopeholes')),
           *('%s__%s' % (x, y) for x in FENDERS for y in ('hingescrews', 'anglebolts', 'staybolts')), *(x + '__bolts' for x in (*ROLLERS, 'SPR', 'IDL', 'Box01', 'Line04', 'poklop')), 'Mesh03__strapbolts', 'Krabice01__legbolts', 'SPR__rims',
           'Celo_veze01__platebolts', 'Box19__portbolts', 'Box04__portbolts', 'vez__visorbolts', 'vez__drumbolts', 'vez__cheekbolts', 'vez__roofbolts', 'vez__cones', 'Mesh01__cones', 'Mesh04__cones',
           'vez__pistolnut')                             # small enough to share their corners' normals: a third of the vertices
j.SHARP = 61                                             # bevels run softly into the big faces beside them; the plates in t.FLAT stay flat
SMALL = ('pins', 'shacklebolts', 'brackets', 'shackles', 'rearhooks', 'welds', 'driveribs', 'drivebolts', 'escapehinges', 'escapebolts', 'escapelock', 'arms', 'bumps', 'dampers', 'gearbolts', 'idlerarms',
         'hinge', 'hingeleaves', 'hingescrews', 'stays', 'staybolts', 'angle', 'anglebolts', 'notek', 'notekhead', 'lamps', 'rearlamp', 'padbolts', 'visorbolts', 'mgbolts', 'hatchlocks', 'pads', 'glacisbars', 'raingutter',
         'deckpads', 'decklocks', 'gridbolts', 'lifts', 'rearbolts', 'nosebolts', 'strapbolts', 'bolts', 'candles', 'aerialbolts', 'legs', 'jackfeet', 'jackstraps', 'sparenut', 'caselocks', 'blockbands', 'bottlestraps', 'clamps',
         'cancaps', 'horn')                              # painted pieces that go to the texture of the small things
LOST = ('lampglass', 'glass', 'rearlampglass', 'visorglass', 'spadehandle', 'axehandle', 'cutters', 'aerial', 'aerialfoot', 'trough', 'troughfar', 'log', 'straps', 'bottle', 'crowbar', 'cancaps', 'cable', 'block',
        'blockbands')                                    # what the fire takes
ZONES = (0.0, 0.038, -0.010)                             # how far the winter tank's hit zones stand from the game's: its hull is a little higher and shorter in front


def points_of(me):
    P = np.empty(len(me.vertices) * 3)
    me.vertices.foreach_get('co', P)
    return P.reshape(-1, 3)


def across(n):
    """Two directions at right angles to n."""
    a = np.cross(n, (0, 0, 1) if abs(n[2]) < 0.8 else (1, 0, 0))
    a /= np.linalg.norm(a)
    return a, np.cross(n, a)


def face_on(o):
    """A layout for bolts and other small things: each one seen from its head, a closed one from its broadest side; what looks the other way is a piece of its own.
    What lies deeper is drawn wider, so that the sides have room too."""
    me = o.data
    P = points_of(me)
    of = np.arange(len(P))
    while True:                                          # which vertices belong together
        old = of.copy()
        for p in me.polygons:
            of[list(p.vertices)] = of[list(p.vertices)].min()
        if (old == of).all():
            break
    way, area = np.zeros((len(P), 3)), np.zeros(len(P))
    for p in me.polygons:
        way[of[p.vertices[0]]] += np.array(p.normal) * p.area
        area[of[p.vertices[0]]] += p.area
    uv = me.uv_layers.active.data
    at = {}
    for i in set(of):
        mine = of == i
        mid = (P[mine].min(0) + P[mine].max(0)) / 2
        n = way[i]
        if np.linalg.norm(n) < 0.12 * area[i] or not area[i]:
            Q = P[mine] - P[mine].mean(0)
            n = np.linalg.eigh(Q.T @ Q)[1][:, 0]
            n = n if n @ (0.1 * P[i][0], P[i][1], 1.0) > 0 else -n      # (up, or away from the hull)
        n = n / np.linalg.norm(n)
        axes = np.array((*across(n), n))
        at[i] = mid, axes, np.maximum(np.abs((P[mine] - mid) @ axes.T).max(0), 1e-5)
    for p in me.polygons:
        mid, axes, big = at[of[p.vertices[0]]]
        away = np.dot(p.normal, axes[2]) < -0.25 and o['part'] not in j.ROUND
        for i in p.loop_indices:
            u, v, w = axes @ (P[me.loops[i].vertex_index] - mid)
            deep = 0.5 * (big[2] + (w if away else -w))
            uv[i].uv = (u * (1 + deep / big[0]) + (50.0 if away else 0.0), v * (1 + deep / big[1]))


def planes(o):
    """A layout for plates: every plane as it is."""
    me = o.data
    P = points_of(me)
    uv = me.uv_layers.active.data
    seen = []
    for p in me.polygons:
        n = np.array(p.normal)
        d = n @ np.array(p.center)
        k = next((k for k, (m, e) in enumerate(seen) if m @ n > 0.9995 and abs(d - e) < 0.002), None)
        if k is None:
            k = len(seen)
            seen.append((n, d))
        a, b_ = across(seen[k][0])
        for i in p.loop_indices:
            v = P[me.loops[i].vertex_index]
            uv[i].uv = (v @ a + 20.0 * k, v @ b_)


def dome(axis, at=None):
    """A layout for what turns about an axis (0 ahead, 1 across, 2 up): one round piece seen along it, wider by the depth of what steps back. The side turned away is a piece of its own."""
    def do(o):
        me = o.data
        uv = me.uv_layers.active.data
        P = points_of(me)
        e, f = [i for i in range(3) if i != axis]
        half = np.where((axis == 1) & (P[:, 1] < 0), -1.0, 1.0)            # (what is there twice, on the left and on the right)
        mids = {s: np.zeros(3) if at else (P[half == s].min(0) + P[half == s].max(0)) / 2 for s in set(half)}
        ends = {s: (P[half == s, axis] * s).max() for s in set(half)}
        for p in me.polygons:
            side = half[p.vertices[0]]
            mid, far = mids[side], ends[side]
            c, n = np.array(p.center) - mid, p.normal
            away = n[axis] * side < -0.3
            in_ = n[e] * c[e] + n[f] * c[f] < -0.3 * math.hypot(c[e], c[f])
            for i in p.loop_indices:
                v = P[me.loops[i].vertex_index]
                x, y = v[e] - mid[e], v[f] - mid[f]
                r = math.hypot(x, y)
                k = 1.0 if away else (r + (-0.6 if in_ else 0.6) * (far - v[axis] * side)) / max(r, 1e-6)
                uv[i].uv = (x * k + (5.0 if away else 0.0) + (10.0 if side < 0 else 0.0), y * k)
    return do

j.LAYOUTS = {x: face_on for x in j.ROUND}
j.LAYOUTS.update({'telo__' + x: face_on for x in ('lifts', 'driveribs', 'escapehinges', 'escapelock', 'bottlestraps', 'pads', 'deckpads', 'glacisbars', 'raingutter', 'clamps', 'welds', 'mgframe', 'arms', 'bumps', 'dampers', 'buffers',
                                                  'noselinks', 'rearhooks', 'shackles', 'brackets', 'pins', 'idlerarms', 'roofstrips', 'sidevisors')})
j.LAYOUTS.update({'%s__%s' % (f, x): face_on for f in FENDERS for x in ('stays', 'hinge', 'hingeleaves')})
j.LAYOUTS.update({x: face_on for x in ('vez__rails', 'vez__gutter', 'vez__hinges', 'vez__knuckles', 'Mesh01__knuckles', 'Mesh04__knuckles', 'Krabice03__caselocks', 'Krabice03__blockbands', 'Mesh03__piperings',
                                       'poklop__lidhinges', 'vez__pistol', 'vez__flapball', 'Mesh01__flapball', 'vez__doorstop', 'vez__catch', 'Mesh04__catch', 'vez__straps', 'Mesh01__straps', 'Mesh04__straps', 'vez__portpin',
                                       'Mesh04__portpin', 'vez__lugs', 'vez__roofplate', 'Box19__porthinge', 'Box04__porthinge', 'Celo_veze01__mgcheeks', 'Line04__candles', 'Cylinder06__foot', 'Cylinder51__foot')})
j.LAYOUTS.update({x: dome(1, True) for x in ('ROA__cap', 'ROA__dish', 'ROA__tyres', 'ROA__inner', 'SPR__hub', 'SPR__disc', 'SPR__ring', 'SPR__drum', 'IDL__hub', 'IDL__rings', 'IDL__spokes')})
j.LAYOUTS.update({'%s__%s' % (n, x): dome(1) for n in ROLLERS for x in ('tyres', 'dish')})
j.LAYOUTS.update({x: dome(1) for x in ('telo__drives', 'Mesh03__muffler', 'Mesh03__straps')})
j.LAYOUTS.update({'%s__%s' % (f, x): planes for f in ('telo', 'vez', 'Mesh01', 'Mesh04', *FENDERS, 'Krabice03', 'Box01', 'Line04')
                  for x in ('upper', 'tub', 'overhang', 'strip', 'walls', 'airboxes', 'fender', 'flaps', 'lip', 'visor', 'visorcheeks', 'apron', 'rack', 'case', 'caselid', 'block')})
j.LAYOUTS.update({x: dome(0) for x in ('Celo_veze01__collar', 'telo__bottle', 'telo__horn', 'telo__aerialbase', 'Cylinder06__lamp', 'Cylinder51__lamp', 'Cylinder06__glass', 'Cylinder51__glass')})
j.LAYOUTS.update({x: dome(2) for x in ('poklop__drum', 'Box19__port', 'Box04__port', 'Krabice01__spare', 'Krabice01__sparedisc')})
j.TEXELS = {'telo__tub': 0.62, 'telo__drives': 0.7, 'telo__bumps': 0.5, 'telo__dampers': 0.5, 'telo__arms': 0.45, 'telo__gearbolts': 0.4, 'telo__drivebolts': 0.4, 'telo__driveribs': 0.4, 'telo__idlerarms': 0.45, 'telo__wires': 0.35,
            'telo__noselinks': 0.7, 'telo__intakes': 0.9, 'telo__buffers': 0.4, 'ROA__inner': 0.35, 'ROA__drum': 0.4, 'ROA__tyres': 0.7, 'ROA__dish': 1.2, 'SPR__drum': 0.45, 'SPR__ring': 0.55, 'SPR__rims': 0.7, 'SPR__hub': 1.1,
            'SPR__disc': 1.0, 'IDL__rings': 0.8, 'IDL__innerspokes': 0.4, 'vez__walls': 1.1, 'vez__ring': 0.35, 'BARREL02_00__tube': 0.9, 'Mesh03__muffler': 0.7,
            **{'%s__%s' % (n, p): 0.45 for n in FENDERS for p in ('angle', 'anglebolts', 'hinge', 'staybolts')}, **{'%s__%s' % (n, p): 0.45 for n in ROLLERS for p in ('tyres', 'drum', 'arm')}}


def idler():
    """The last axle's number: the Panzer III's is 7, a tank with more wheels says so in its shape (LAST)."""
    return getattr(shape, 'LAST', 7)


def frames_of(world):
    """j.source_of for this tank: X of a wheel is from the tank's middle, height and place along come from its frame."""
    def source_of(frame):
        m = re.match(r'WH([LR])(\d\d)$', frame)
        if not m:
            return frame, np.eye(3), 'vehicle'
        _, y, z = world[frame][1]
        return {0: 'SPR', idler(): 'IDL'}.get(int(m.group(2)), 'ROA'), j.half_turn(180 if m.group(1) == 'L' else 0), (0.0, y, z)
    return source_of


def rebuilt(model):
    """The wheels' places, the bow machine gun's, the eyes of those who look out, the exhausts'."""
    for f in model['frames']:
        x, y, z = f['pos']
        name = f['name']
        m = re.match(r'DWH([LR])0([0-7])$', name)
        if m:
            i = int(m.group(2))
            assert not f['parent'], name
            f['pos'] = (math.copysign(1.220, x), *((shape.DRIVE[0] * M + 0.050, shape.DRIVE[1] * M) if i == 0 else (0.696, shape.IDLE * M)))      # (5 cm higher than on the springs)
            if 0 < i < 7:
                f['pos'] = (f['pos'][0], shape.AXLE * M, (shape.FIRST + (shape.SHIFT if m.group(1) == 'R' else 0) - (i - 1) * shape.STEP) * M)
        if name in ('EXHAUST00', 'EXHAUST01'):           # (seen from BODY, which stands at 0, 0.573, 0.358)
            f['pos'] = (plan.PIPE[0] * M * (1 if name == 'EXHAUST00' else -1), plan.PIPE[1] * M - 0.573 - 0.03, plan.PIPE[2] * M - 0.358 - 0.02)
        if name == 'HORT01':                             # the bow gun: its barrel turns in the ball
            f['pos'] = (x + shape.MG[0] * M - 0.446, y + shape.MG[1] * M - 1.297, z + shape.MG[2] * M - 1.682)
        if name in ('CAMERAFPVDriver', 'VIEW00'):
            f['pos'] = (x + shape.DRIVER * M + 0.557, y - 0.027, z)
        if name in ('CAMERAFPVMain', 'VIEW02'):          # the gunner's eye stands ahead of his sight's port
            f['pos'] = (x - 0.067, y + 0.007, z + 0.065)
        if name in ('CAMERAFPVSed', 'CAMERAFPVSed3', 'VIEW03'):          # the commander looks out over the cupola
            f['pos'] = (x, y + 0.036, z + 0.043)
        if name == 'SHDUM0':                             # the bow gun's muzzle
            f['pos'] = (x, y, z + 0.024)
        if name == 'SMOKE_MOTOR':
            f['pos'] = (x, y + 0.038, z)


def beaten(o):
    """What the fire leaves: thin sheet that has warped, and the gun hanging down. Armour stays as it was."""
    frame, piece = o['part'].split('__')
    side = j.AWAY * o['level']
    if frame.startswith(('Loft', 'Krabice', 'Mesh03', 'Line04')) and piece not in ('spare', 'sparedisc', 'sparefar') or piece in ('airboxes', 'gridframes', 'intakes'):
        P = np.array([v.co for v in o.data.vertices])
        P[:, 1] -= side
        P += np.stack([paint.noise(P, 2.6, 30 + i) - 0.5 for i in range(3)], 1) * 0.09 + np.stack([paint.noise(P, 8, 40 + i) - 0.5 for i in range(3)], 1) * 0.03
        P[:, 1] += side
        o.data.vertices.foreach_set('co', P.ravel())
    if frame == 'BARREL02_00':
        _, y, z = (v * M for v in shape.GUN)
        o.data.transform(Matrix.Translation((z, side, y)) @ Matrix.Rotation(math.radians(6), 4, 'Y') @ Matrix.Translation((-z, -side, -y)))


def lighter(a, work):
    """The wreck's parts for two levels within 8,000 vertices: near the second far level, with what CLOSE names from the first one; beyond 45 m the third."""
    left = []
    for lv in (1, 2, 3):
        shape.FEW = lv == 1
        for o in t.parts_of(a, lv, work, 'w'):
            frame, piece = o['part'].split('__')
            mine = piece in CLOSE.get(frame, ())
            if piece in LOST or (lv == 1 and not mine) or (lv == 2 and frame in CLOSE and (frame in j.MOVING or mine)):
                bpy.data.objects.remove(o)
                continue
            if lv == 1:
                o.data.transform(Matrix.Translation((0, j.AWAY, 0)))
                o['level'] = 2
            left.append(o)
            beaten(o)
    shape.FEW = False
    return left


def wreck(a, donor, world, wheels, old, numbers, work):
    def parts():
        if CLOSE:
            return lighter(a, work)
        left = []
        for o in [o for lv in (1, 2, 3) for o in t.parts_of(a, lv, work, 'w')]:
            if o['part'].split('__')[1] in LOST:
                bpy.data.objects.remove(o)
            else:
                left.append(o)
                beaten(o)
        return left
    arr = t.laid_out(a, work, j.BURNT, parts, 0.0022, colours.burnt)
    if not a.shape:
        t.track_maps(a, WRECK, None, 0.3, True)
        if CLOSE:
            os.remove(os.path.join(a.out, 'Maps', WRECK + 'h.bmp'))         # the bars', which this wreck does not have
    material, solid, keyed = numbers
    out = j.assembled(donor, [(arr, material)], [world[f['name']] for f in donor['frames']], (0, 20.0, 45.0, 0.0), KEPT + tuple(STRIPS), 1.0)
    t.put_tracks(out, world, wheels, solid, keyed)
    for f in out['frames'] if CLOSE else ():
        if f['name'] in STRIPS:                          # the bars are only painted; of their vertices those stay that the game moves
            (V, _), (W, _) = tracks.mesh(wheels, STRIPS[f['name']])
            l = f['lods'][0]
            l['vertices'] = l['vertices'][:32 * (len(V) + int(tracks.moved(W, wheels[STRIPS[f['name']]]).sum()))]
            l['groups'] = l['groups'][:1]
    t.specks(out, world, old)
    out = j.meshes_only(h.without_unused_materials(out), KEPT)
    j.report(out)
    h.save(out, os.path.join(a.out, 'Models', 'c%s.4ds' % a.model))


def zones(a):
    """The winter tank's hit zones: the game's, moved a little to this tank's walls. It takes as many hits as the other two, which keep the game's file."""
    m = h.load(os.path.join(a.game, 'DM%s.4ds' % a.like))
    for f in m['frames']:
        if f['name'].startswith(('D_ZONE', 'EXPL')):
            f['pos'] = tuple(p + d for p, d in zip(f['pos'], ZONES))
    h.save(m, os.path.join(a.out, 'Models', 'DM%s.4ds' % a.model))


def shadow(a, model, world, wheels):
    """What casts the shadow: the far level's meshes, each under the name of the frame it follows, and a belt round the wheels."""
    parts = []
    for f in model['frames']:
        if f['name'] in STRIPS:
            side = STRIPS[f['name']]
            P, _ = tracks.path(wheels[side], side)
            V, F = tracks.t.ribbon(P, *tracks.t.rows(P), tracks.X0, tracks.OUT, tracks.X1, tracks.OUT, 0, 1, (0, 1))
            if side < 0:
                V, F = V * (-1, 1, 1, -1, 1, 1, 1, 1), F[:, ::-1]
            v, q = j.packed(V, F, place=world[f['name']])
            parts.append(dict(f, lods=[{'vertices': v, 'groups': [{'faces': q}]}]))
        elif f.get('lods') and f['name'] not in KEPT and not f['name'].startswith('BILLBOARD') and f['name'] != 'BARREL01_00':
            full = [l for l in f['lods'] if len(l['vertices']) > 32 * 4]
            parts.append(dict(f, lods=[full[-1]]))
    data = build_shadows.convert(dict(model, frames=parts))
    with open(os.path.join(a.out, 'Models', 's%s.6ds' % a.model), 'wb') as f:
        f.write(data)
    print('  shadow: %d parts, %d bytes' % (len(parts), len(data)))


def shots(a, model):
    """The guns jump back, as the game's do."""
    at = {f['name']: (f['pos'], tuple(f['rot'])) for f in model['frames']}
    stamp = h5.load(os.path.join(a.game, a.like + '_f02_00.5DS'))['raw'][6:14]
    for file, name, last, steps in (('_f02_00', 'BARREL02_00', 20, ((0, 0.0), (1, 0.16), (3, 0.13), (12, 0.02), (20, 0.0))), ('_f01_00', 'BARREL01_00', 5, ((0, 0.0), (1, 0.012), (3, 0.0), (5, 0.0)))):
        if name not in at:                               # (the StuG has no machine gun)
            continue
        (x, y, z), still = at[name]                       # (the Panther's barrel is a frame that is itself turned: the shot must keep that)
        keys = {'rot': [(0, still), (last, still)], 'pos': [(k, (x, y, z - d)) for k, d in steps]}
        with open(os.path.join(a.out, 'Models', a.model + file + '.5DS'), 'wb') as f:
            f.write(h5.build(last, [(name, keys)], stamp))


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--game', required=True)
    p.add_argument('--out', required=True)
    p.add_argument('--tank', default='europe', choices=sorted(TANKS))
    p.add_argument('--stage', default='body,turret,mech,far,wreck,model', help="all but the last can run at the same time; mech makes the tracks' textures too, and tracks only these")
    p.add_argument('--draft', action='store_true', help='textures of half the size')
    p.add_argument('--shape', action='store_true', help='no textures')
    p.add_argument('--repaint', action='store_true', help='only the textures again, on the last layout')
    a = p.parse_args(sys.argv[sys.argv.index('--') + 1:])
    a.stage = a.stage.split(',')
    if a.shape:
        j.layout = lambda o, margin: None
    a.model, a.like, maps, look, a.early = TANKS[a.tank]     # (parts_of hands a.early on to shape.text)
    a.jeep = j.Jeep(a.model, maps, None, (), (), (), look, (None,) * 4, surface=SURFACE)
    a.jeep.maps[TURRET], a.jeep.bright[TURRET] = 'la_%st.bmp' % maps, None
    if a.draft:
        j.SIZES.update({k: v // 2 for k, v in j.SIZES.items()})
    work = os.path.join(a.out, 'work_' + a.tank)
    for d in (work, os.path.join(a.out, 'Models'), os.path.join(a.out, 'Maps')):
        os.makedirs(d, exist_ok=True)
    donor = h.load(os.path.join(a.game, a.like + '.4ds'))
    rebuilt(donor)
    check = vehicle_check.VehicleChecker
    places = check.matrices(donor['frames'])
    world = {f['name']: q for f, q in zip(donor['frames'], places)}
    old, wheels = {}, {1: {}, -1: {}}
    for f in donor['frames']:
        m = re.match(r'WH([LR])(\d\d)$', f['name'])
        if m:
            y = [q[1] for q in check.points(f, world[f['name']])]
            old[f['name']] = min(y), max(y)
            axle, at = int(m.group(2)), world[f['name']][1]
            r = {0: shape.SPROCKET * M, idler(): max(shape.IDLER * M, (max(y) - min(y)) / 2)}.get(axle, shape.WHEEL * M)
            wheels[1 if m.group(1) == 'R' else -1][axle] = (at[2], at[1], r)
    j.source_of = frames_of(world)
    plain = next(m for m in donor['materials'] if m['flags'] == 0x840001)
    holes = next(m for m in donor['materials'] if m['flags'] == 0x20048001)
    n = len(donor['materials'])
    names = [a.jeep.maps[k] for k in (j.BODY, TURRET, j.MECH, j.FAR, j.BURNT)] + ['la_%sk.bmp' % maps, WRECK + 'k.bmp']
    donor['materials'] += [b.textured(plain, x) for x in names] + [dict(b.textured(holes, x), flags=holes['flags'] | 0x10000000) for x in ('la_%sh.bmp' % maps, WRECK + 'h.bmp')]
    body, turret, mech, far_, burnt, solid, burnt_solid, keyed, burnt_keyed = range(n + 1, n + 10)

    def which(o):
        frame, piece = o['part'].split('__')
        if frame in TURNING:
            return TURRET
        return j.BODY if o['paint'] == 'Paint' and not frame.startswith('Cylinder') and piece not in SMALL else j.MECH
    for tex in (j.BODY, TURRET, j.MECH):
        if tex in a.stage:
            t.laid_out(a, work, tex, lambda: [o for o in t.parts_of(a, 0, work, tex) if which(o) == tex], 0.0014, colours.painted)      # noqa: B023
    if 'far' in a.stage:
        t.laid_out(a, work, j.FAR, lambda: [o for lv in (1, 2, 3) for o in t.parts_of(a, lv, work, 'f')], 0.0022, colours.painted)
    if (j.MECH in a.stage or 'tracks' in a.stage) and not a.shape:
        t.track_maps(a, 'la_' + maps, look.dust, look.dusty)
    if 'wreck' in a.stage:
        wreck(a, donor, world, wheels, old, (burnt, burnt_solid, burnt_keyed), work)
    if 'model' in a.stage:
        sets = [(np.load(os.path.join(work, x + '.npy'), allow_pickle=True)[0], m) for x, m in ((j.BODY, body), (TURRET, turret), (j.MECH, mech), (j.FAR, far_))]
        out = j.assembled(donor, sets, places, t.METRES, KEPT + tuple(STRIPS), 1.0)
        t.put_tracks(out, world, wheels, solid, keyed)
        t.specks(out, world, old)
        t.see_through(out, places, high=14, reach=0.55, lean=0.35)           # (the plate and its visor, not the lamps)
        if ABOVE:
            t.see_through(out, places, wide=40, high=ABOVE, reach=0.42, lean=-0.4)
        out = h.without_unused_materials(out)
        j.report(out)
        h.save(out, os.path.join(a.out, 'Models', a.model + '.4ds'))
        shadow(a, out, world, wheels)
        if a.model != a.like:
            zones(a)
            shots(a, out)


if __name__ == '__main__':
    CLOSE = {'ROA': ('tyres', 'inner', 'dish'), 'SPR': ('disc', 'hub'), 'IDL': ('rings', 'spokes', 'hub'), 'poklop': ('drum',),
             'Celo_veze01': ('shield', 'collar', 'mgs')}
    SURFACE, j.SMALLER = True, 1                         # (the specular maps are half as large as the pictures)
    j.SURFACES = j.BODY, TURRET, j.MECH
    main()
