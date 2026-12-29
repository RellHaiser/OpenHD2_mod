"""Builds the Panzerkampfwagen III Ausf. J: new vehicles on the frames of the game's Panzer III, in grey, for the desert and under whitewash, and their wrecks.

    SCULTA_EXE=.../sculta blender -b --factory-startup -P tools/build_panzer3j.py -- --game MODELS --out DIR [--tank europe] [--stage body,turret,mech,far,wreck,model]
                                                                                     [--draft] [--shape] [--repaint]

--game    the unpacked game's models: la_Panzer III and what belongs to it
--tank    europe (la_Panzer3J_E, the 5 cm gun L/42), desert (la_Panzer3J_A, the long gun L/60) or winter (la_Panzer3J_W, L/42)
--out     gets Models/<model>.4ds, c<model>.4ds (wreck), DM<model>.4ds (hit zones), s<model>.6ds (shadow), <model>_f01_00.5DS and _f02_00.5DS (shots), and
          Maps/la_pz3je.bmp (hull), ..t.bmp (turret), ..m.bmp (wheels, small things), ..l.bmp (levels 1 to 3), ..k.bmp and ..h.bmp (the tracks), cla_pz3je.bmp and cla_pz3jk/h.bmp;
          pz3ja and pz3jw for the other two
The other options are those of build_panzer3.py, which does the work: here are only the J's names, the places of its frames and its hit zones.

The hull is 98 mm higher than the Ausf. E's, the gun 57 mm. So the turret, the cupola, both machine guns, the driver's eye and the zones that are hit move with it. The idler stands 11 cm further ahead.
The shape is in panzer3j_source.py, panzer3j_parts.py and panzer3j_tracks.py, the paint in panzer3j_paint.py. docs/Vehicle_Pipeline.md explains the steps.
"""
import math
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np                  # noqa: E402

import build_panzer3 as e           # noqa: E402  (first: it sets up the tables of build_tiger and build_jeep)
import build_jeep as j              # noqa: E402
import build_tiger as t             # noqa: E402
import hd2_4ds as h                 # noqa: E402
import panzer3j_paint as colours    # noqa: E402
import panzer3j_parts as plan       # noqa: E402
import panzer3j_source as shape     # noqa: E402
import panzer3j_tracks as tracks    # noqa: E402

M = 1e-3
e.shape, e.plan, e.tracks, e.colours = shape, plan, tracks, colours
t.shape, t.tracks = shape, tracks
e.WRECK = 'cla_pz3j'
e.TANKS = {'europe': ('la_Panzer3J_E', 'la_Panzer III', 'pz3je', colours.EUROPE, ''),
           'desert': ('la_Panzer3J_A', 'la_Panzer III', 'pz3ja', colours.DESERT, 'desert'),
           'winter': ('la_Panzer3J_W', 'la_Panzer III', 'pz3jw', colours.WINTER, 'winter')}
t.FLAT = ('upper', 'tub', 'overhang', 'walls', 'door', 'airboxes', 'fender', 'flaps', 'hatches', 'deckhatches', 'escape', 'visor', 'visorblock', 'plate', 'case', 'caselid', 'bin', 'binlid', 'rack', 'far', 'covers', 'coverskirts', 'hoods', 'housing', 'visors', 'scooptops', 'noserack', 'inner')
j.ROUND = ('telo__gearbolts', 'telo__rollerbolts', 'telo__drivebolts', 'telo__escapebolts', 'telo__rearbolts', 'telo__padbolts', 'telo__visorbolts',
           'telo__scoopbolts', 'telo__aerialbolts', 'telo__wires', 'telo__hatchlocks', 'telo__decklocks', 'Loft04__hingescrews', 'Loft05__hingescrews',
           'Loft04__anglebolts', 'Loft05__anglebolts', 'Cylinder05__hitchbolts', 'Line04__bolts', 'Krabice01__legbolts', 'Celo_veze01__platebolts',
           'Celo_veze01__sleevebolts', 'Box19__portbolts', 'vez__visorbolts', 'vez__cones', 'Mesh01__cones', 'Mesh04__cones', 'vez__pistolnut', 'poklop__bolts',
           'ROA__bolts', 'SPR__ringbolts', 'IDL__bolts', 'Cylinder46__bolts', 'Cylinder47__bolts', 'Cylinder48__bolts', 'Cylinder21__bolts', 'Cylinder22__bolts',
           'Cylinder04__bolts')      # small enough to share their corners' normals: a third of the vertices
j.SHARP = 61                                             # bevels run softly into the big faces beside them; the plates in t.FLAT stay flat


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
j.LAYOUTS.update({'telo__' + x: face_on for x in ('cable', 'lifts', 'clips', 'driveribs', 'escapehinges', 'bottlestraps', 'hoodlocks', 'covercatches', 'scoopflanges', 'deckhandles', 'pads', 'deckpads', 'clamps',
                                                  'eyerings', 'welds', 'mgframe', 'mginner', 'escapelock', 'arms', 'bumps', 'dampers', 'buffers', 'noselinks', 'glacislinks', 'aerialbase', 'rearhooks',
                                                  'rearpins', 'idlerarms')})
j.LAYOUTS.update({x: face_on for x in ('vez__rails', 'vez__gutter', 'vez__hinges', 'vez__knuckles', 'Mesh01__knuckles', 'Mesh04__knuckles', 'Loft04__stays', 'Loft05__stays', 'Loft04__hinge', 'Loft05__hinge',
                                       'Loft04__hingeleaves', 'Loft05__hingeleaves', 'Krabice03__caselocks', 'Mesh03__piperings', 'poklop__lidhinges', 'vez__binlatches', 'vez__pistol', 'Celo_veze01__flaphinges', 'vez__flapball', 'Mesh01__flapball', 'vez__doorstop',
                                       'vez__catch', 'Mesh04__catch', 'vez__straps', 'Mesh01__straps', 'Mesh04__straps', 'vez__portpin', 'Mesh04__portpin', 'vez__lugs', 'Line04__candles')})
j.LAYOUTS.update({x: dome(1, True) for x in ('ROA__cap', 'ROA__dish', 'ROA__tyres', 'ROA__inner', 'SPR__hub', 'SPR__disc', 'SPR__ring', 'SPR__drum', 'IDL__hub', 'IDL__rings', 'IDL__spokes')})
j.LAYOUTS.update({'Cylinder%s__%s' % (n, x): dome(1) for n in ('46', '47', '48', '21', '22', '04') for x in ('tyres', 'dish')})
j.LAYOUTS['telo__drives'] = dome(1)
j.LAYOUTS.update({'%s__%s' % (f, x): planes for f in ('telo', 'vez', 'Mesh01', 'Mesh04', 'Loft04', 'Loft05', 'Krabice03', 'Box01', 'Celo_veze01', 'Line04')
                  for x in ('upper', 'tub', 'overhang', 'strip', 'walls', 'airboxes', 'covers', 'coverskirts', 'hoods', 'fender', 'flaps', 'lip', 'visor', 'visorblock', 'housing', 'bin', 'binlid', 'rack', 'racklid',
                            'case', 'caselid', 'noserack', 'inner')})
j.LAYOUTS.update({x: dome(0) for x in ('Celo_veze01__sleeve', 'Celo_veze01__mgboss', 'Cylinder06__lamp', 'Cylinder51__lamp', 'Cylinder06__glass', 'Cylinder51__glass')})
j.LAYOUTS.update({x: dome(2) for x in ('poklop__drum', 'Box19__port', 'Box04__port', 'Krabice03__spare', 'Krabice03__sparedisc')})
e.SMALL = ('rearhooks', 'eyerings', 'welds', 'driveribs', 'drivebolts', 'escapehinges', 'escapebolts', 'escapelock', 'arms', 'bumps', 'dampers', 'gearbolts', 'rearpins', 'idlerarms',
           'hinge', 'hingeleaves', 'hingescrews', 'stays', 'angle', 'anglebolts', 'notek', 'notekhead', 'lamps', 'padbolts', 'rearlamp', 'visorbolts', 'hatchlocks', 'pads', 'scoopflanges', 'scoopbolts',
           'deckpads', 'covercatches', 'deckhandles', 'decklocks', 'hoodfeet', 'hoodlocks', 'lifts', 'clips', 'rearbolts', 'hitchbolts', 'bolts', 'aerialbolts', 'legs', 'jackfeet', 'jackstraps',
           'sparenut', 'caselocks', 'bottlestraps', 'clamps', 'cancaps', 'rollerbolts', 'noserack')
e.LOST = ('lampglass', 'glass', 'rearlampglass', 'visorglass', 'spadehandle', 'axehandle', 'cutters', 'aerial', 'aerialfoot', 'trough', 'troughfar', 'log', 'straps', 'bottle', 'crowbar', 'cancaps', 'cable')
j.TEXELS = {'telo__tub': 0.62, 'telo__drives': 0.7, 'telo__bumps': 0.5, 'telo__dampers': 0.5, 'telo__arms': 0.45, 'telo__gearbolts': 0.4, 'telo__rollerbolts': 0.35, 'telo__drivebolts': 0.4,
            'telo__driveribs': 0.4, 'telo__idlerarms': 0.45, 'telo__cable': 0.45, 'telo__wires': 0.35, 'telo__noselinks': 0.7, 'telo__glacislinks': 0.8, 'telo__intakes': 0.9,
            'telo__buffers': 0.4, 'ROA__inner': 0.35, 'ROA__drum': 0.4, 'ROA__tyres': 0.7, 'ROA__dish': 1.2, 'ROA__bolts': 0.7, 'SPR__drum': 0.45, 'SPR__ring': 0.55, 'SPR__rims': 0.5,
            'SPR__hub': 1.1, 'SPR__disc': 1.0, 'IDL__rings': 0.8, 'IDL__innerspokes': 0.4, 'vez__walls': 1.1, 'vez__ring': 0.35, 'vez__bin': 0.85, 'BARREL02_00__tube': 0.9, 'Mesh03__muffler': 0.7,
            **{'Loft0%d__%s' % (n, p): 0.45 for n in (4, 5) for p in ('angle', 'anglebolts', 'hinge')},
            **{'Cylinder%s__%s' % (n, p): 0.45 for n in ('46', '47', '48', '21', '22', '04') for p in ('tyres', 'drum', 'arm')}}
# what the hull's and the turret's plates stand, against the game's Panzer III: 50 mm of steel in front and behind, not 30 (the sides have 30 as before)
HITS = {'D_ZONE11': 2900, 'D_ZONE07': 1300, 'D_ZONE03': 1700, 'D_ZONE04': 1000}
RISE, LIFT = 0.098, 0.057                                # the hull's roof and the turret's guns against the Ausf. E's


def rebuilt(model):
    """The wheels' places, the bow machine gun's, the turret's, the seats' eyes and the exhausts'."""
    muzzle = shape.LONG[0 if 'desert' in sys.argv else 1]        # (the desert tank has the long gun)
    for f in model['frames']:
        x, y, z = f['pos']
        name = f['name']
        m = re.match(r'DWH([LR])0([0-7])$', name)
        if m:
            i = int(m.group(2))
            assert not f['parent'], name
            f['pos'] = (math.copysign(1.225, x), 0.696, z)
            if i == 7:
                f['pos'] = (f['pos'][0], 0.696, shape.IDLE * M)
            elif i:
                f['pos'] = (f['pos'][0], shape.AXLE * M, (shape.FIRST + (shape.SHIFT if m.group(1) == 'R' else 0) - (i - 1) * shape.STEP) * M)
        if name in ('EXHAUST00', 'EXHAUST01'):           # (seen from BODY, which stands at 0, 0.573, 0.358)
            f['pos'] = (plan.PIPE[0] * M * (1 if name == 'EXHAUST00' else -1), plan.PIPE[1] * M - 0.573 - 0.02, plan.PIPE[2] * M - 0.358 - 0.09)
        if name == 'HORT01':                             # the bow gun: its barrel turns in the ball
            f['pos'] = (x + shape.MG[0] * M - 0.446, y + shape.MG[1] * M - 1.297, z + shape.MG[2] * M - 1.682)
        if name == 'HORT02':                             # everything that turns with the turret
            f['pos'] = (x, y + LIFT, z)
        if name in ('CAMERAFPVDriver', 'VIEW00'):
            f['pos'] = (x + shape.DRIVER * M + 0.557, y + 0.060, z)
        if name in ('CAMERAFPVMain', 'VIEW02'):           # the gunner's eye goes to the sight's opening in the mantlet, past the gun's housing
            f['pos'] = (x - 0.051, y + 0.027, z + 0.100)
        if name in ('CAMERAFPVSed', 'VIEW03'):           # the commander looks out over the higher cupola
            f['pos'] = (x, y + 0.104, z + 0.043)
        if name == 'SHDUM0':                             # where the shell leaves: seen from the barrel's frame, 1.259 m along
            f['pos'] = (x, y, muzzle * M - 1.259)
        if name == 'SMOKE_MOTOR':
            f['pos'] = (x, y + RISE, z)
        if name == 'BARREL02_00':                        # 5 cm guns of its own, not the game's 3.7 cm (tools/add_kwk5cm.py)
            assert 'itemid51,' in f['params'], f['params']
            f['params'] = f['params'].replace('itemid51,', 'itemid%d,' % (366 if 'desert' in sys.argv else 365))


def zones(a):
    """The hit zones: the game's boxes, as high as this hull and as far ahead as this turret; the front and the rear stand more."""
    m = h.load(os.path.join(a.game, 'DM%s.4ds' % a.like))
    for f in m['frames']:
        name = f['name']
        x, y, z = f['pos']
        if name == 'HORT02':
            f['pos'] = (x, y + LIFT, z)
        if name.startswith(('D_ZONE', 'EXPL')):
            hull = m['frames'][f['parent'] - 1]['name'] == 'BODY'
            f['pos'] = (x, y + (0.050 if hull else 0.010), z + (0.0 if hull else 0.050))
            if hull:
                sx, sy, sz = f['scale']
                f['scale'] = (sx, sy * 1.083, sz)
        if name in HITS:
            f['params'] = re.sub(rb'HP\d+', b'HP%d' % HITS[name], f['params']) if isinstance(f['params'], bytes) else re.sub(r'HP\d+', 'HP%d' % HITS[name], f['params'])
    h.save(m, os.path.join(a.out, 'Models', 'DM%s.4ds' % a.model))


e.rebuilt, e.zones = rebuilt, zones

if __name__ == '__main__':
    e.main()
