"""Builds the Medium Tank M4A1 "Sherman": new meshes and textures on the frames of the game's three Shermans, and their wrecks.

    SCULTA_EXE=.../sculta blender -b --factory-startup -P tools/build_sherman.py -- --game MODELS --out DIR [--tank europe] [--stage body,turret,mech,far,wreck,model]
                                                                                    [--draft] [--shape] [--repaint]

--game    the unpacked game's models: la_sherman, la_shermanAf, la_shermanW and what belongs to them. Names, seats and driving stay the game's
--tank    europe (la_sherman, olive drab), africa (la_shermanAf, earth brown) or winter (la_shermanW, whitewash)
--out     gets Models/<model>.4ds, c<model>.4ds (wreck), DM<model>.4ds (hit zones), s<model>.6ds (shadow), <model>_f01_00.5DS and _f02_00.5DS (shots), and
          Maps/la_m4e.bmp (hull), ..t.bmp (turret), ..m.bmp (running gear, small things), ..l.bmp (levels 1 to 3), ..k.bmp and ..h.bmp (the tracks), cla_m4e.bmp and cla_m4k/h.bmp;
          m4a and m4w for the others; _normal.dds for hull, turret, m and k, _specular.dds of half their size for the same
The other options are those of build_panzer3.py, which does the work: here are only this tank's names, the places of its frames and its hit zones.

The game's Sherman is 0.6 m longer than a real one: its wheels, its boxes and hit zones move with the new hull.
The shape is in sherman_source.py, sherman_parts.py and sherman_tracks.py, the paint in sherman_paint.py. docs/Vehicle_Pipeline.md explains the steps.
"""
import math
import os
import sys

import bmesh
import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np                  # noqa: E402
from mathutils import Matrix        # noqa: E402

import build_panzer3 as e           # noqa: E402  (first: it sets up the tables of build_tiger and build_jeep)
import build_jeep as j              # noqa: E402
import build_tiger as t             # noqa: E402
import hd2_4ds as h                 # noqa: E402
import paint                        # noqa: E402
import sherman_paint as colours     # noqa: E402
import sherman_parts as plan        # noqa: E402
import sherman_source as shape      # noqa: E402
import sherman_tracks as tracks     # noqa: E402
import vehicle_check                # noqa: E402
from build_panzer3j import dome, face_on, planes      # noqa: E402  (what else that file sets, this one sets anew)
from build_panzer4g import grown, moved               # noqa: E402  (the same)

M = 1e-3
e.shape, e.plan, e.tracks, e.colours = shape, plan, tracks, colours
t.shape, t.tracks = shape, tracks
e.WRECK = 'cla_m4'
e.TANKS = {'europe': ('la_sherman', 'la_sherman', 'm4e', colours.EUROPE, ''),
           'africa': ('la_shermanAf', 'la_shermanAf', 'm4a', colours.AFRICA, 'africa'),
           'winter': ('la_shermanW', 'la_shermanW', 'm4w', colours.WINTER, 'winter')}
t.KEPT = e.KEPT = ('VIEW00', 'VIEW01', 'Zamerovac01', 'VIEW02', 'Zamerovac02', 'Zamerovac010', 'VIEW03', 'ChamferBox01')
e.TURNING = colours.TURRET
e.SURFACE, j.SMALLER = True, 1
j.SURFACES = j.BODY, t.TURRET, j.MECH
BOGIES = colours.BOGIES                                # their springs, wheels' arms and return rollers


def each(frames, pieces):
    return ['%s__%s' % (f, p) for f in (frames.split() if isinstance(frames, str) else frames) for p in pieces.split()]


t.FLAT = ('strip', 'fender', 'guards', 'doors', 'deckdoors', 'sideflaps', 'crates', 'crateboards', 'grille', 'ears', 'frontplate')
# small enough to share their corners' normals: a third of the vertices
j.ROUND = tuple(each('telo', 'stripbolts drivebolts idlerbolts sidebolts ringbolts nosebolts flangebolts coverbolts deckbolts doorbolts clamps linkpins knots lockfeet slats cleanerclips') + ['Line02__fenderbolts', 'Line02__plug']
                + each('vez', 'frontbolts hatchbolts scopebolts knots hooks loops hatchcatch') + each('predek', 'collarbolts shieldscrews') + each(BOGIES, 'gearbolts') + ['SPR__bolts', 'SPR__ringbolts', 'IDL__bolts'])
j.SHARP = 61                                             # bevels run softly into the big faces beside them; the plates in t.FLAT stay flat


def cast(o):
    """A layout for a casting: seen from above, from both sides, from before and behind and from below; what bends away is drawn wider there."""
    me = o.data
    if o['part'] == 'vez__cast':                         # what lies on the hull needs no room in the texture; `floor` closes it again
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.normal.z < -0.7 and all(v.co.x > -0.97 and v.co.z < low(shape.RING) + 0.002 for v in f.verts)], context='FACES')
        bm.to_mesh(me)
        bm.free()
    P = np.array([v.co for v in me.vertices])
    uv = me.uv_layers.active.data
    lo, hi = P.min(0), P.max(0)
    for p in me.polygons:
        n = np.array([me.vertices[i].normal for i in p.vertices]).mean(0)      # (the vertices': the borders are smoother)
        n = n if n @ np.array(p.normal) > 0.5 else np.array(p.normal)
        k = 2 if abs(n[2]) > 0.52 else 1 if abs(n[1]) > 0.62 * math.hypot(n[0], n[1]) else 0
        if abs(p.normal[k]) < 0.4:                       # (at a sharp edge the corners look elsewhere than the face: it would be pressed to a line)
            n = np.array(p.normal)
            k = int(np.argmax(np.abs(n)))
        s = 1.0 if n[k] > 0 else -1.0
        a, b_ = [i for i in range(3) if i != k]
        for l in p.loop_indices:
            v = P[me.loops[l].vertex_index]
            deep = (hi[k] - v[k]) if s > 0 else (v[k] - lo[k])
            q = [v[a], v[b_]]
            if k == 2 and s > 0:                         # (only outwards: to the sides)
                q[1] += math.copysign(0.45 * deep, v[1]) if abs(v[1]) > 0.5 else 0.0
            elif k < 2:
                q[1] -= 0.45 * deep
            uv[l].uv = (q[0] + 10.0 * k, q[1] + (5.0 if s > 0 else 0.0))


j.LAYOUTS = {x: face_on for x in j.ROUND}
j.LAYOUTS.update({x: face_on for x in each('telo', 'weldbead shackles towlugs lifts liftfeet lockfeet lockpins lock lockrail castmark hinges lidhandles vents ventfeet capbars deckhinges deckhandles rearguard doorhinges doorhandle '
                                           'clamps wrench wrenchpin hammerhead crank cableeyes cable ropes blades crowbar handles cancaps canstraps links idlerarms splash')
                  + each('Line02', 'guard chain cables horn hornslits lamps lampslit fenderlip') + each('vez', 'lifts liftfeet pintle porthinge ropes spotguard spotlight vane aerialfoot aerial scopes scopeglass')
                  + each('Cylinder04', 'lidhinges lidhandles periscope periscopeglass') + each('predek', 'eye coax coaxgun') + ['BARREL01_00__sleeve'] + each(BOGIES, 'levers hoses hubs slots rollerarms arms ribs')})
j.LAYOUTS.update({x: dome(1, True) for x in each('ROA', 'tyres rim spokes hub ribs far') + each('SPR', 'disc ring drum hub') + each('IDL', 'disc hub ribs')})
j.LAYOUTS.update({x: dome(1) for x in ('telo__drives', 'telo__housings')})
j.LAYOUTS.update({x: dome(0) for x in ('Line02__lampglass', 'telo__rearlamps', 'telo__rearglass', 'vez__spotglass', 'predek__scope', 'predek__scoperim')})
j.LAYOUTS.update({x: dome(2) for x in ('telo__caps', 'vez__hatchring', 'vez__scopebases', 'vez__vent')})
j.LAYOUTS.update({x: planes for x in each('telo', 'strip doors doorstrap deckdoors grille sideflaps flange applique') + each('Line02', 'fender guards') + ['vez__frontplate', 'telo__crates', 'telo__crateboards'] + each(BOGIES, 'brackets')})
j.LAYOUTS.update({x: cast for x in ('telo__cast', 'telo__nose', 'vez__cast')})
e.SMALL = tuple('brackets ribs arms levers hubs rollerarms gearbolts slots drivebolts idlerarms idlerbolts sidebolts stripbolts ringbolts nosebolts flangebolts shackles towlugs lifts liftfeet lock lockfeet lockrail castmark hinges '
                'lidhandles periscopes capbars splash deckhinges deckhandles deckbolts coverbolts rearlamps rearguard doorhinges doorbolts doorhandle cleaners clamps wrenchpin guard lamps horn plug fenderbolts cans cancaps '
                'weldbead mgball mgcollar'.split())
e.LOST = tuple('lampglass periscopeglass rearglass handles hammer aerial aerialfoot ropes knots roll crates crateboards cans cancaps canstraps hoses cables chain scopeglass spotglass spotlight spotguard'.split())
j.TEXELS = {**{x: 0.45 for x in each('telo', 'drivebolts idlerbolts sidebolts stripbolts cable cableeyes ventfeet flangebolts ringbolts rearguard idlerarms towlugs shackles crowbar crank') + each('Line02', 'cables chain guard')
               + each(BOGIES, 'springs hoses gearbolts') + ['SPR__drum', 'vez__hatchfloor', 'predek__inner']},
            **{x: 0.6 for x in each(BOGIES, 'brackets ribs arms levers hubs rollers rollerarms')}, 'telo__nose': 1.2, 'telo__tub': 0.55, 'telo__drives': 0.45, 'telo__housings': 0.85, 'telo__strip': 0.6, 'telo__slats': 0.5,
            'telo__cover': 0.8, 'telo__cleaners': 0.6, 'telo__pipes': 0.6, 'telo__links': 0.8, 'ROA__tyres': 0.7, 'ROA__spokes': 1.0, 'SPR__ring': 0.6, 'SPR__hub': 1.1, 'IDL__disc': 0.9, 'vez__cast': 1.15,
            'BARREL02_00__tube': 0.9, 'vez__aerial': 0.4, 'vez__ring': 0.15, 'Line02__fender': 0.8}

# ---- the frames ------------------------------------------------------------------------------------------------
low = lambda y: (y - shape.DOWN) * M                                          # noqa: E731  (a height above the ground as the model has it)
TURN = (0.0, low(shape.RING), shape.AXIS * M)                                 # where the turret turns
HULL, OLD_HULL = (-0.115, 2.865), (-0.062, 3.177)                             # the middle and half the length of what stands in the way: this tank's, the game's


def rebuilt(model):
    """All places of this tank: wheels, eyes, turret, guns, exhausts, the boxes that meet the world."""
    want = {}
    for side, k in (('L', -1), ('R', 1)):
        for i in range(8):
            z, y = shape.place(i)
            want['DWH%s%02d' % (side, i)] = want['WH%s%02d' % (side, i)] = (k * shape.MIDDLE * M, y * M, z * M)
    _, gy, gz = shape.GUN
    gun, end, eye = low(gy), shape.LONG * M, low(shape.HATCH[2]) + 0.205
    x, z = shape.HATCH[0] * M, shape.HATCH[1] * M
    want.update({
        'HORT01': (shape.MG[0] * M, low(shape.MG[1]), shape.MG[2] * M), 'VERT01': (shape.MG[0] * M, low(shape.MG[1]), shape.MG[2] * M),
        'HORT02': TURN, 'VERT02': (0.0, gun, gz * M), 'BARREL02_00': (0.0, gun, gz * M + 0.646), 'predek': (0.0, gun, gz * M + 0.300), 'SHDUM02': (0.0, gun, end), 'Mesh01': (0.0, gun, end + 0.05),
        'CAMERAFPVMain': (shape.SCOPE[0] * M, low(shape.SCOPE[1]), 1.120), 'VIEW02': (shape.SCOPE[0] * M, low(shape.SCOPE[1]), 1.395),
        'CAMERAFPVSed': (x, eye, z + 0.085), 'VIEW03': (x, eye - 0.089, z + 0.288),
        'EXHAUST00': (-plan.PIPES[0] * M, low(plan.PIPES[1]), plan.PIPES[2] * M - 0.03), 'EXHAUST01': (plan.PIPES[0] * M, low(plan.PIPES[1]), plan.PIPES[2] * M - 0.03),
        'vez': TURN, 'Cylinder04': (x, low(shape.HATCH[2]), z), 'BODYCOL01': (0.0, 2.250, -0.170), 'SPECCOLL01': (0.0, 2.290, -0.190),
        'BODYCOL02': (0.0, gun, 2.03), **{'Dummy0%d' % n: (0.0, gun, v) for n, v in ((4, 1.55), (3, 1.88), (2, 2.18), (1, end - 0.12))},
        'SPECCOLL02': (0.0, gun, (1.15 + end) / 2), 'BODYCOLB00': (0.0, 1.36, HULL[0]), 'SPECCOLL00': (0.0, 0.932, HULL[0]), 'CENTRE': (0.0, 1.50, HULL[0])})
    moved(model, want)
    if not any(m['flags'] == 0x20048001 for m in model['materials']):         # the one for textures with holes: only the European tank has it
        game = sys.argv[sys.argv.index('--game') + 1]
        model['materials'].append(next(m for m in h.load(os.path.join(game, 'la_sherman.4ds'))['materials'] if m['flags'] == 0x20048001))
    for f in model['frames']:
        n = f['name']
        if n in ('BODYCOLB00', 'SPECCOLL00', 'CENTRE'):
            grown(f, 0.98, 1.0, HULL[1] / OLD_HULL[1])
        if n == 'SPECCOLL02':
            grown(f, 1.0, 1.0, (end - 1.15) / 1.98)
        if n[:3] in ('WHL', 'WHR') and n[3:] not in ('00', '07'):             # (the game takes a wheel's size from its mesh: the real ones are smaller than its own)
            for l in f['lods']:
                V = np.frombuffer(l['vertices'], '<f4').reshape(-1, 8).copy()
                mid = (V[:, 1:3].min(0) + V[:, 1:3].max(0)) / 2
                V[:, 1:3] = (V[:, 1:3] - mid) * (shape.WHEEL * M * 2 / np.ptp(V[:, 1]))
                l['vertices'] = V.tobytes()


def zones(a):
    """The hit zones: the game's boxes and what they stand, as large as this hull and this turret and at their places."""
    name = 'DM%s.4ds' % a.like
    m = h.load(os.path.join(a.game, name))
    # along the tank and in height: (the game's boxes from, to) and (this tank's)
    along = {'BODY': ((-3.22, 2.95), (-2.97, 2.66)), 'HORT02': ((-1.02, 0.98), (-1.27, 0.99))}
    tall = {'BODY': ((0.35, 1.88), (0.38, 1.82)), 'HORT02': ((1.89, 2.63), (1.85, 2.66))}
    before = vehicle_check.VehicleChecker.matrices(m['frames'])
    moved(m, {'HORT02': TURN})
    after = vehicle_check.VehicleChecker.matrices(m['frames'])
    for i, f in enumerate(m['frames']):
        if f['name'].startswith(('D_ZONE', 'EXPL')):
            over = m['frames'][f['parent'] - 1]['name']
            for l in f['lods']:                          # (the corners themselves are moved: the frames stay)
                V = np.frombuffer(l['vertices'], '<f4').reshape(-1, 8).copy()
                axes, at = np.array(before[i][0]), np.array(before[i][1])
                Q = V[:, :3] @ axes + at
                for k, ((o0, o1), (n0, n1)) in ((2, along[over]), (1, tall[over])):
                    Q[:, k] = n0 + (Q[:, k] - o0) * (n1 - n0) / (o1 - o0)
                V[:, :3] = (Q - np.array(after[i][1])) @ np.linalg.inv(np.array(after[i][0]))
                l['vertices'] = V.astype('<f4').tobytes()
    h.save(m, os.path.join(a.out, 'Models', name))


def beaten(o):
    """What the fire leaves: fenders and thin sheet that have warped, the gun hanging down with its shield."""
    frame, piece = o['part'].split('__')
    side = j.AWAY * o['level']
    if piece in ('fender', 'fenderlip', 'fenderbolts', 'guards', 'guard', 'rearguard', 'sideflaps', 'splash', 'pipes', 'pipemouths'):
        P = np.array([v.co for v in o.data.vertices])
        P[:, 1] -= side
        P += np.stack([paint.noise(P, 2.6, 30 + i) - 0.5 for i in range(3)], 1) * 0.09 + np.stack([paint.noise(P, 8, 40 + i) - 0.5 for i in range(3)], 1) * 0.03
        P[:, 1] += side
        o.data.vertices.foreach_set('co', P.ravel())
    if frame in ('BARREL02_00', 'predek', 'Mesh01'):
        y, z = low(shape.GUN[1]), shape.GUN[2] * M
        o.data.transform(Matrix.Translation((z, side, y)) @ Matrix.Rotation(math.radians(6), 4, 'Y') @ Matrix.Translation((-z, -side, -y)))


shadow = e.shadow


def companions(a, model, world, wheels):
    """What build_panzer3 makes for new vehicles only: this tank's hull and gun have moved, so the game's files do not fit."""
    shadow(a, model, world, wheels)
    zones(a)
    e.shots(a, model)


packing = j.layout


def layout(o, margin):
    """The search for the margin does not end with the turret's pieces and takes minutes with the hull's: those in one pass."""
    one = {t.TURRET: 0.8, j.BODY: 0.35}.get(o.name)
    j.MARGIN = 'SCALED' if one else 'FRACTION'
    packing(o, margin * (one or 1.0))


j.layout = layout


def floor(model):
    """Closes the turret from below on every level, over the ring as well: with the overhang's underside alone one looks past the ring into the hollow turret, and out through its far side, from low
    beside the tank. Laid on after the layout, with the paint of that underside mirrored at its front edge, so the textures stay as they are."""
    for l in next(f for f in model['frames'] if f['name'] == 'vez')['lods']:
        V = np.frombuffer(l['vertices'], '<f4').reshape(-1, 8).astype(float)
        uses, best = {}, (0, None, None)
        for g in l['groups']:
            for q in np.frombuffer(g['faces'], '<u2').reshape(-1, 3).astype(int):
                P = V[q, :3]
                n = np.cross(P[1] - P[0], P[2] - P[0])
                for i in range(3):
                    k = tuple(sorted(tuple(np.round(P[i_] * 2000).astype(int)) for i_ in (i, (i + 1) % 3)))
                    uses.setdefault(k, []).append((q[i], q[(i + 1) % 3]))
                if -n[1] > 0.6 * np.linalg.norm(n) and -n[1] > best[0] and P[:, 2].max() < -0.75 and -0.002 < P[:, 1].min() and P[:, 1].max() < 0.1:
                    best = -n[1], q, g
        # the open edge at the turret's foot, once round
        rim = [e_[0] for e_ in uses.values() if len(e_) == 1 and np.abs(V[list(e_[0]), 1]).max() < 0.001]
        ring = {tuple(np.round(V[i, :3] * 2000).astype(int)): V[i, [0, 2]] for e_ in rim for i in e_}
        ring = np.array(list(ring.values()))
        assert len(ring) == len(rim) > 8, (len(ring), len(rim))
        ring = ring[np.argsort(np.arctan2(ring[:, 1] + 0.2, ring[:, 0]))]
        # the underside's paint: u and v from x and z, and how wide it is at z
        _, q, group = best
        to = np.linalg.solve(np.c_[V[q][:, [0, 2]], np.ones(3)], V[q, 6:])
        under = V[(np.abs(np.c_[V[:, [0, 2]], np.ones(len(V))] @ to - V[:, 6:]).max(1) < 2e-4) & (V[:, 1] < 0.1) & (V[:, 2] < ring[:, 1].min() + 0.001)]
        z0, back = ring[:, 1].min(), under[:, 2].min()
        deep = (z0 - back) * 0.75
        half = sorted({round(z, 3): np.abs(under[np.abs(under[:, 2] - z) < 0.002, 0]).max() for z in under[:, 2]}.items())
        ring = np.vstack((ring, (0.0, -0.2)))
        z = z0 - deep * (1 - np.exp((z0 - ring[:, 1]) * 0.5 / deep))
        x = np.sign(ring[:, 0]) * np.interp(z, *np.array(half).T) * 0.97
        x[np.abs(ring[:, 0]) < 0.001] = 0.0
        n = len(ring) - 1
        new = np.c_[ring[:, 0], np.zeros(n + 1), ring[:, 1], np.tile((0.0, -1.0, 0.0), (n + 1, 1)), np.c_[x, z, np.ones(n + 1)] @ to]
        T = np.array([(i, (i + 1) % n, n) for i in range(n)])
        A = np.cross(new[T[:, 1], :3] - new[T[:, 0], :3], new[T[:, 2], :3] - new[T[:, 0], :3])[:, 1]
        assert (A < 0).all() or (A > 0).all()                                # (seen from its middle the edge never doubles back)
        T = T if A[0] < 0 else T[:, ::-1]
        group['faces'] += (T + len(V)).astype('<u2').tobytes()
        l['vertices'] += new.astype('<f4').tobytes()
        assert len(V) + n < 65535


together = j.assembled


def assembled(*q):
    out = together(*q)
    floor(out)
    return out


j.assembled = assembled
e.rebuilt, e.zones, e.beaten, e.shadow = rebuilt, zones, beaten, companions

if __name__ == '__main__':
    e.main()
