"""Builds the ISU-152: new meshes and textures on the frames of the game's, and its wreck.

    SCULTA_EXE=.../sculta blender -b --factory-startup -P tools/build_isu152.py -- --game MODELS --out DIR [--stage body,turret,mech,far,wreck,model] [--draft] [--shape] [--repaint]

--game    the unpacked game's models: la_Isu152 and what belongs to it. Names, seats and driving stay the game's
--out     gets Models/la_Isu152.4ds, cla_Isu152.4ds (wreck), DMla_Isu152.4ds (hit zones), sla_Isu152.6ds (shadow), la_Isu152_f01_00.5DS (shot), and
          Maps/la_isu.bmp (hull), ..t.bmp (gun, drums), ..m.bmp (running gear, small things), ..l.bmp (levels 1 to 3), ..k.bmp and ..h.bmp (the tracks), cla_isu.bmp and cla_isuk.bmp;
          the first three and the solid track also with _normal.dds and _specular.dds
The other options are those of build_panzer3.py, which does the work: here are only this vehicle's names, the places of its frames and its hit zones.

The game's ISU-152 is a tenth too large, and its gun's shield stood still when the gun moved: here it hangs on the gun's frame. The box CENTRE stays: the driving values count the centre of mass from it.
The shape is in isu152_source.py, isu152_parts.py and isu152_tracks.py, the paint in isu152_paint.py. docs/Vehicle_Pipeline.md explains the steps.
"""
import math
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy                          # noqa: E402
import numpy as np                  # noqa: E402
from mathutils import Matrix        # noqa: E402

import build_panzer3 as e           # noqa: E402  (first: it sets up the tables of build_tiger and build_jeep)
import build_jeep as j              # noqa: E402
import build_tiger as t             # noqa: E402
import build_opel as opel           # noqa: E402
import build_shadows                # noqa: E402
import hd2_4ds as h                 # noqa: E402
import hd2_5ds as h5                # noqa: E402
import isu152_paint as colours      # noqa: E402
import isu152_parts as plan         # noqa: E402
import isu152_source as shape       # noqa: E402
import isu152_tracks as tracks      # noqa: E402
import paint                        # noqa: E402
import surf                         # noqa: E402
import surface_maps                 # noqa: E402
import vehicle_check                # noqa: E402
from build_bedford import surface   # noqa: E402
from build_panzer3j import dome, face_on, planes      # noqa: E402  (what else these files set, this one sets anew)
from build_panzer4g import grown, moved               # noqa: E402

b = j.b
M = 1e-3
e.shape, e.plan, e.tracks, e.colours = shape, plan, tracks, colours
t.shape, t.tracks = shape, tracks
e.WRECK = 'cla_isu'
e.TANKS = {'europe': ('la_Isu152', 'la_Isu152', 'isu', colours.LOOK, '')}
t.KEPT = e.KEPT = ('VIEW00', 'VIEW01', 'Zamerovac01', 'VIEW02', 'ChamferBox01', 'VIEW03', 'ChamferBox02')
t.STRIPS = e.STRIPS = {'STRIPR00': 1, 'STRIPL00': -1}
GUN = ('Mesh01', 'BARREL01_00')
DRUMS = tuple(plan.DRUMS)
e.TURNING = GUN + DRUMS + ('Line20', 'Box01')            # what is on the second texture
j.MOVING = shape.WHEELS
SIZES = {j.BODY: 2048, t.TURRET: 2048, j.MECH: 2048, j.FAR: 2048, j.BURNT: 1024}
BRIGHT = {j.BODY: 0.200, t.TURRET: 0.200, j.MECH: 0.170, j.FAR: 0.185, j.BURNT: 0.085}
ROLLERS = ['Cylinder' + n for k in (1, -1) for n in plan.ROLLERS[k]]
ARMS = ['Rectangle%d' % n for k in (1, -1) for n in plan.ARMS[k]]


def each(frames, pieces):
    return ['%s__%s' % (f, p) for f in (frames.split() if isinstance(frames, str) else frames) for p in pieces.split()]


t.FLAT = ('casemate', 'foot', 'gusset', 'tub', 'engine', 'flap', 'sternplate', 'sterncover', 'box', 'lid', 'bin', 'deckhatch', 'roofhatch', 'rearhatch', 'beam', 'frames', 'louvres', 'slats', 'slide', 'stays', 'strips', 'stands')
# small enough to share their corners' normals: a third of the vertices
j.ROUND = tuple(each('telo', 'drivebolts wingbolts latches hooks noselinks nosehorns nosepins lugs welds teeth collareyes lampguard lamphood wires sidehooks rails tubes rearbolts roofbolts hatchhandles hatchhinges '
                              'ventbolts rearrail lifts deckbolts deckeyes sternhandle sternbolts sterneyes sternwelds rearhooks aerial aerialfoot plugs')
                + each(ROLLERS, 'bolts ribs') + each(ARMS, 'bossbolts') + each(shape.WHEELS, 'bolts ribs') + each(DRUMS, 'handles') + each('Mesh01', 'bolts hooks handle') + ['Line20__bolts', 'Box01__latches'])
j.SHARP = 50
j.LAYOUTS = {x: face_on for x in j.ROUND}
j.LAYOUTS.update({x: face_on for x in each('telo', 'stays bumps idlerarms rib lampfoot strips stands reararms rearbar scopes scopeglass hatchseams roofhinges slide slats sternhinges visorrain glass caps') + each(DRUMS, 'feet') + each(ARMS, 'arm')})
j.LAYOUTS.update({x: dome(1, True) for x in each(('ROA', 'IDL'), 'rim inner hub') + each('SPR', 'rings drum hub') + each(ROLLERS, 'rim inner hub') + each(ARMS, 'boss')})
j.LAYOUTS.update({x: dome(2) for x in ('telo__hatches', 'telo__vent', 'telo__deckdome')})
j.LAYOUTS.update({x: planes for x in each('telo', 'tub engine casemate foot gusset drives beam frames hood louvres deckhatch roofhatch lugs box lid') + ['Box01__bin', 'Box01__lid', 'Line20__sheet']})
e.SMALL = tuple('drives drivebolts stays wingbolts latches bumps idlerarms arm boss bossbolts rib hooks lugs welds teeth collareyes visorrain plugs lamp horn lampfoot lamphood lampguard rails tubes strips stands sidehooks '
                'reararms rearbar rearbolts hatchhinges roofbolts hatchhandles scopes ventbolts roofhinges rearrail lifts aerialfoot caps deckbolts deckeyes sternhinges sternhandle rearhooks sternbolts sterneyes sternwelds slide'.split())
e.LOST = tuple('lamp glass horn lampfoot lamphood lampguard wires aerial aerialfoot scopeglass rails box lid latches'.split())
j.TEXELS = {**{x: 0.5 for x in each('telo', 'drivebolts stays bumps idlerarms wingbolts welds lugs latches sternwelds deckbolts roofbolts ventbolts lampguard wires nosepins') + each(ARMS, 'boss bossbolts arm')},
            **{x: 0.35 for x in each('telo', 'aerial hatchseams bores') + ['BARREL01_00__bore', 'Mesh01__mouth', 'Mesh01__sight', 'SPR__drum'] + each(ROLLERS, 'inner')},
            'telo__tub': 0.5, 'telo__drives': 0.5, 'telo__slats': 0.4, 'telo__casemate': 1.15, 'telo__wing': 0.8, 'telo__noselinks': 0.75, 'telo__nosehorns': 0.6, 'ROA__inner': 0.4, 'IDL__inner': 0.45,
            'ROA__rim': 1.0, 'ROA__hub': 1.2, 'SPR__rings': 0.7, 'SPR__hub': 1.2, 'ROA__bolts': 0.5, 'IDL__bolts': 0.5, 'SPR__bolts': 0.5, 'ROA__ribs': 0.5, 'IDL__ribs': 0.5, **{x: 0.45 for x in each(ROLLERS, 'ribs bolts')},
            **{x: 0.8 for x in each(ROLLERS, 'rim hub')}, 'Mesh01__shield': 1.2, 'BARREL01_00__tube': 1.0, 'BARREL01_00__brakeribs': 0.6}

# ---- the frames ------------------------------------------------------------------------------------------------
low = lambda y: (y - shape.DOWN) * M                                          # noqa: E731  (a height above the ground as the model has it)
at = lambda z: (z + shape.SHIFT) * M                                          # noqa: E731  (the same for the way along)
HULL = (0.900, 0.933, 0.891)                                                  # this hull against the game's: width, height, length
MIDDLE = (0.0, 1.270, -0.410)
PIVOT = (shape.GUN[0] * M, low(shape.GUN[1]), at(shape.GUN[2]))
# the hit zones: the game's planes and where they are on this hull
ACROSS = (0.0, 0.90, 1.27, 1.73), (0.0, 0.80, 1.24, 1.576)
TALL = (0.34, 0.91, 1.20, 1.68, 2.27), (low(shape.FLOOR), low(shape.NOSE[1]), low(shape.FENDER), low(shape.DECK), low(shape.ROOF))
OF_DRUMS = ['EXPL_D0%d' % i for i in range(1, 5)] + ['D_ZONE%d' % i for i in range(10, 18)]
DRUMS_TALL = (1.20, 1.68), (low(shape.FENDER), low(plan.DRUM[1] + plan.DRUM[2] - 5))                       # (they stand higher than the deck here)
ALONG = (-4.78, -3.84, -0.59, 1.61, 2.27, 2.78), (at(shape.TAIL[0]), at(-2440), at(-370), at(2190), at(2670), at(shape.NOSE[0]))


def frames_of(world):
    """j.source_of for this vehicle: X of a wheel is from its middle, height and place along come from its frame."""
    def source_of(frame):
        m = re.match(r'WH([LR])(\d\d)$', frame)
        if not m:
            return frame, np.eye(3), 'vehicle'
        _, y, z = world[frame][1]
        return {0: 'IDL', shape.LAST: 'SPR'}.get(int(m.group(2)), 'ROA'), j.half_turn(180 if m.group(1) == 'L' else 0), (0.0, y, z)
    return source_of


def rebuilt(model):
    """All places of this vehicle: wheels, eyes, gun, exhausts, the boxes that meet the world; and the shield becomes the gun's."""
    frames = model['frames']
    i, to = (next(k for k, f in enumerate(frames) if f['name'] == n) for n in ('Mesh01', 'VERT01'))
    order = [k for k in range(len(frames)) if k != i]
    order.insert(order.index(to) + 1, i)
    number = {k + 1: n + 1 for n, k in enumerate(order)}
    number[0] = 0
    frames[i]['parent'] = to + 1
    model['frames'] = frames = [frames[k] for k in order]
    for f in frames:
        f['parent'] = number[f['parent']]
    want = {}
    for side, k in (('L', -1), ('R', 1)):
        for i in range(shape.LAST + 1):
            z, y = shape.place(i)
            want['DWH%s%02d' % (side, i)] = want['WH%s%02d' % (side, i)] = (k * shape.MIDDLE * M, y * M, z * M)
        for n, z in zip(plan.ROLLERS[k], shape.ROLLERS[0]):
            want['Cylinder' + n] = (k * 1.4, low(shape.ROLLERS[1]), at(z))
        for n, z in zip(plan.ARMS[k], shape.ROAD):
            want['Rectangle%d' % n] = (k * 0.9, low(450), at(z + 150))
    for n, (k, z0, z1) in plan.DRUMS.items():
        want[n] = (k * plan.DRUM[0] * M, low(plan.DRUM[1]), at((z0 + z1) / 2))
    x, gun, z = PIVOT
    end, ahead = at(shape.MUZZLE), 0.53                                       # (so much further ahead than the game's stands our barrel)
    sx, sy = x - 0.548, low(shape.SIGHT[1])                                   # (as far beside the barrel as the game's: from the real hole, 19 cm beside it, the barrel fills a corner of the sight)
    vx, vy = shape.VISOR[0] * M, low(shape.VISOR[1])
    (rx, rz, _), (bx, bz, _) = plan.SCOPES[0], plan.SCOPES[2]
    roof = low(shape.ROOF)
    want.update({
        'HORT01': PIVOT, 'VERT01': PIVOT, 'Mesh01': (x, gun, z), 'BARREL01_00': (x, gun, 3.560 + ahead), 'SHDUM': (x, gun, end), 'SPECCOLL00': (x, gun, 3.560 + ahead),
        'BODYCOL01': (x, gun, 3.929 + ahead), **{'Dummy0%d' % n: (x, gun, v + ahead) for n, v in ((2, 4.147), (3, 3.310), (4, 3.731), (1, 4.543))},
        'CAMERAFPVMain': (sx, sy, at(3345) + 0.05), 'VIEW01': (sx, sy, at(3345) + 0.226), 'Zamerovac01': (sx, sy, at(3345) + 0.220),
        'CAMERAFPV': (vx, vy + 0.032, 1.656), 'VIEW00': (vx, vy, 1.954),
        'CAMERAFPV0': (rx * M, roof + 0.150, at(rz) + 0.02), 'VIEW02': (rx * M, roof + 0.142, at(rz) + 0.316), 'ChamferBox01': (rx * M + 0.002, roof + 0.051, at(rz) + 0.309),
        'CAMERAFPV1': (bx * M, roof + 0.150, at(bz) - 0.02), 'VIEW03': (bx * M, roof + 0.143, at(bz) - 0.311), 'ChamferBox02': (bx * M - 0.002, roof + 0.052, at(bz) - 0.305),
        'Box01': (1.250, low(1865), at(370)), 'Line20': (x, low(2400), at(2600)),
        'EXHAUST00': (-(plan.STUBS[0] + 26) * M, low(plan.STUBS[1] + 6), at(plan.STUBS[2] - 190) - 0.03), 'EXHAUST01': ((plan.STUBS[0] + 26) * M, low(plan.STUBS[1] + 6), at(plan.STUBS[2] - 190) - 0.03),
        'SMOKE_MOTOR': (0.0, low(shape.DECK) + 0.09, at(sum(plan.HOOD[1:]) / 2)), 'AI00': (0.0, 0.232, 2.930), 'AI01': (0.0, 0.232, -3.830),
        'SPECCOLL01': (0.0, 0.850, MIDDLE[2]), 'SPECCOLL02': (0.0, 1.930, 0.580), 'BODYCOLB00': MIDDLE})
    # the boxes first: what hangs on them grows with them
    for f in frames:
        n = f['name']
        if n in ('BODYCOLB00', 'SPECCOLL01', 'SPECCOLL02'):
            grown(f, HULL[0], HULL[1], 1.05 if n == 'SPECCOLL02' else HULL[2])
        if f['parent'] and frames[f['parent'] - 1]['name'] == 'BODYCOLB00':
            grown(f, 1 / HULL[2], 1 / HULL[0], 1 / HULL[1])                   # (they lie on their side)
        m = re.match(r'WH[LR](\d\d)$', n)
        if m:                                                                 # (the game takes a wheel's size from its mesh)
            r = {0: shape.IDLER, shape.LAST: shape.SPROCKET}.get(int(m.group(1)), shape.WHEEL) * M
            size = vehicle_check.VehicleChecker.matrices(frames)[frames.index(f)][0]
            for l in f['lods']:
                V = np.frombuffer(l['vertices'], '<f4').reshape(-1, 8).copy()
                mid = (V[:, :3].min(0) + V[:, :3].max(0)) / 2
                V[:, :3] = (V[:, :3] - mid) * (2 * r / np.ptp(V[:, :3] @ np.array(size)[:, 1]))
                l['vertices'] = V.tobytes()
    moved(model, want)


def zones(a):
    """The hit zones: the game's boxes and what they stand, their corners moved to this hull's plates."""
    name = 'DM%s.4ds' % a.like
    m = h.load(os.path.join(a.game, name))
    places = vehicle_check.VehicleChecker.matrices(m['frames'])
    for i, f in enumerate(m['frames']):
        if f['name'].startswith(('D_ZONE', 'EXPL')):
            axes, place = np.array(places[i][0]), np.array(places[i][1])
            for l in f['lods']:
                V = np.frombuffer(l['vertices'], '<f4').reshape(-1, 8).copy()
                Q = V[:, :3] @ axes + place
                Q[:, 0] = np.sign(Q[:, 0]) * np.interp(np.abs(Q[:, 0]), *ACROSS)
                Q[:, 1], Q[:, 2] = np.interp(Q[:, 1], *(DRUMS_TALL if f['name'] in OF_DRUMS else TALL)), np.interp(Q[:, 2], *ALONG)
                V[:, :3] = (Q - place) @ np.linalg.inv(axes)
                l['vertices'] = V.astype('<f4').tobytes()
    h.save(m, os.path.join(a.out, 'Models', name))


def beaten(o):
    """What the fire leaves: fenders, drums and sheet that have warped, the gun hanging down with its shield."""
    frame, piece = o['part'].split('__')
    side = j.AWAY * o['level']
    if frame in DRUMS + ('Line20', 'Box01') or piece in ('wing', 'lips', 'flap', 'stays'):
        P = np.array([v.co for v in o.data.vertices])
        P[:, 1] -= side
        Q = P.copy()
        if frame == 'telo':                              # a fender bends along its length only: twisted, its lower skin would come through the upper one
            Q[:, 1] = np.sign(P[:, 1]) * 1.2
            P[:, 2] -= 0.09 * np.maximum(np.abs(P[:, 1]) - 0.85, 0)
        P += np.stack([paint.noise(Q, 2.6, 30 + i) - 0.5 for i in range(3)], 1) * 0.09 + np.stack([paint.noise(Q, 8, 40 + i) - 0.5 for i in range(3)], 1) * 0.03
        P[:, 1] += side
        o.data.vertices.foreach_set('co', P.ravel())
    if frame in GUN:
        _, y, z = PIVOT
        o.data.transform(Matrix.Translation((z, side, y)) @ Matrix.Rotation(math.radians(5), 4, 'Y') @ Matrix.Translation((-z, -side, -y)))


def belts(wheels, side):
    """tracks.mesh with what follows a wheel at the front of the second part, and how much that is. The game notes the numbers of these vertices once, in the living tank's track (vehicle_setup.cpp), and moves
    the same numbers in the wreck's: that one must have every one of them, at the same place."""
    solid, (V, F) = tracks.mesh(wheels, side)
    follows = np.zeros(len(V), bool)
    for z, y, _ in wheels[side].values():
        follows |= (np.abs(V[:, 2] - z) < 0.0505) & (V[:, 1] < y)
    order = np.argsort(~follows, kind='stable')
    number = np.argsort(order)
    return solid, (V[order], number[F]), int(follows.sum())


def put_tracks(model, world, wheels, solid, keyed, plain=False):
    """build_tiger's; `plain` is the wreck's: the bars are only painted, and of their vertices only those stay that the game moves."""
    for f in model['frames']:
        if f['name'] in e.STRIPS:
            (V, F), (W, G), n = belts(wheels, e.STRIPS[f['name']])
            if plain:
                W, G = W[:n], G[:0]
            v, q = j.packed(V, F, place=world[f['name']])
            w, _ = j.packed(W, G, place=world[f['name']])
            groups = [{'faces': q, 'material': solid}] + ([] if plain else [{'faces': (G + len(V)).astype('<u2').tobytes(), 'material': keyed}])
            assert (len(v) + len(w)) // 32 == len(V) + len(W)
            f['lods'] = [{'distance': 0.0, 'unk': 0, 'vertices': v + w, 'groups': groups}]


def wreck(a, donor, world, wheels, old, numbers, work):
    """build_panzer3's wreck within 8,000 vertices, not counting the loose ones of the tracks: near by the second far level with a few parts of the first and the third, and tracks whose bars are only painted; beyond 45 m the third."""
    def parts():
        left = []
        for o in [o for lv in (1, 2, 3) for o in t.parts_of(a, lv, work, 'w')]:
            frame, piece = o['part'].split('__')
            lv = o['level']
            near = {**dict.fromkeys(GUN[:1], 1), **dict.fromkeys(ROLLERS, 3)}.get(frame, 1 if piece == 'arm' else 2)      # which level the near one takes this part from
            if piece in e.LOST or lv == 1 != near:
                bpy.data.objects.remove(o)
                continue
            if lv == 3 == near:                          # both levels show it
                twin = o.copy()
                twin.data = o.data.copy()
                bpy.context.scene.collection.objects.link(twin)
                left.append(twin)
                beaten(twin)
            if lv == near != 2:
                o.data.transform(Matrix.Translation((0, j.AWAY * (2 - lv), 0)))
                o['level'] = 2
            elif lv == 2 != near:
                bpy.data.objects.remove(o)
                continue
            left.append(o)
            beaten(o)
        return left
    arr = t.laid_out(a, work, j.BURNT, parts, 0.0022, colours.burnt)
    if not a.shape:
        track_maps(a, e.WRECK, None, 0.3, True)
    material, solid, _ = numbers
    out = j.assembled(donor, [(arr, material)], [world[f['name']] for f in donor['frames']], (0, 20.0, 45.0, 0.0), e.KEPT + tuple(e.STRIPS), 1.0)
    put_tracks(out, world, wheels, solid, None, True)
    t.specks(out, world, old)
    out = j.meshes_only(h.without_unused_materials(out), e.KEPT)
    j.report(out)
    h.save(out, os.path.join(a.out, 'Models', 'c%s.4ds' % a.model))


def companions(a, model, world, wheels):
    """What build_panzer3 makes for new vehicles only: this hull and gun have moved, so the game's files do not fit. The shadow: the far level's meshes and a belt round the wheels."""
    parts = []
    for f in model['frames']:
        if f['name'] in e.STRIPS:
            side = e.STRIPS[f['name']]
            P, _ = tracks.path(wheels[side], side)
            V, F = t.tracks.t.ribbon(P, *tracks.t.rows(P), tracks.X0, tracks.OUT, tracks.X1, tracks.OUT, 0, 1, (0, 1))
            if side < 0:
                V, F = V * (-1, 1, 1, -1, 1, 1, 1, 1), F[:, ::-1]
            v, q = j.packed(V, F, place=world[f['name']])
            parts.append(dict(f, lods=[{'vertices': v, 'groups': [{'faces': q}]}]))
        elif f.get('lods') and f['name'] not in e.KEPT:
            full = [l for l in f['lods'] if len(l['vertices']) > 32 * 4]
            parts.append(dict(f, lods=[full[-1]]))
    data = build_shadows.convert(dict(model, frames=parts))
    with open(os.path.join(a.out, 'Models', 's%s.6ds' % a.model), 'wb') as f:
        f.write(data)
    print('  shadow: %d parts, %d bytes' % (len(parts), len(data)))
    zones(a)
    # the gun jumps back; its frame is itself turned, and the shot must keep that
    f = next(f for f in model['frames'] if f['name'] == 'BARREL01_00')
    (x, y, z), still, last = f['pos'], tuple(f['rot']), 24
    keys = {'rot': [(0, still), (last, still)], 'pos': [(k, (x, y, z - d)) for k, d in ((0, 0.0), (1, 0.26), (3, 0.30), (14, 0.04), (last, 0.0))]}
    with open(os.path.join(a.out, 'Models', a.model + '_f01_00.5DS'), 'wb') as fp:
        fp.write(h5.build(last, [('BARREL01_00', keys)], h5.load(os.path.join(a.game, a.like + '_f01_00.5DS'))['raw'][6:14]))


through = t.see_through


def seen(model, places, **_):
    """The driver's window: no backs of what is on the plate before him."""
    through(model, places, eye='CAMERAFPV', wide=32, high=18, reach=0.75, lean=-0.02)
    through(model, places, eye='CAMERAFPV', wide=15, high=18, reach=0.55, lean=0.35)       # the strip over the flap, from below


# ---- textures --------------------------------------------------------------------------------------------------

def textures(o, names, which, a, how):
    """build_jeep's texture(), and for the nearest level's three the normal and specular maps."""
    more = 2 if which in (j.FAR, j.BURNT) else 1          # painted at twice their size: thin lines stay whole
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
        q, on = (away == u) & (lv == v), (k == u) & (e_lv == v)
        if on.any():
            back = np.array((-v * j.AWAY, 0, u * j.AWAY))
            d[q] = surf.near(p[q], A[on] - back, B[on] - back, 0.008)[0]
    keep = {}
    colour = how(p, nrm[used].astype(float), ids[used], names, ao, d.astype(float), surf.par(paint.noise), j.letters, keep=keep)
    px = np.zeros((size, size, 3))
    px[used] = np.clip(colour / 255, 0, 1)
    have = used
    if more > 1:
        k = size // more
        weight = used.reshape(k, more, k, more).sum((1, 3))
        px, have = px.reshape(k, more, k, more, 3).sum((1, 3)) / np.maximum(weight, 1)[..., None], weight > 0
    name = a.jeep.maps[which]
    px = j.finish(px, have, have, name, BRIGHT[which])
    b.save_bmp(px, os.path.join(a.out, 'Maps', name))
    if more == 1:
        surface(o, used, keep, os.path.join(a.out, 'Maps', name[:-4]))


def track_maps(a, name, dust, dusty, burnt=False):
    keep = {}
    solid, keyed, full = tracks.textures(surf.par(paint.noise), dust or (122, 102, 72), dusty, burnt, keep)
    b.save_bmp(solid[::-1] / 255, os.path.join(a.out, 'Maps', name + 'k.bmp'))
    if not burnt:                                        # u goes along the way, v across: a metre is 1024 texels of the one, 650 mm are 508 of the other
        tracks.save_keyed(keyed, full, os.path.join(a.out, 'Maps', name + 'h.bmp'))
        H = keep['relief']
        along, across = (np.roll(H, -1, 1) - np.roll(H, 1, 1)) / 2 / (1000 / H.shape[1]), (np.roll(H, -1, 0) - np.roll(H, 1, 0)) / 2 / (tracks.WIDE / (0.496 * H.shape[0]))
        n = np.stack((-along, -across, np.ones_like(H)), 2).clip(-1.2, 1.2)
        n = (n / np.linalg.norm(n, axis=2, keepdims=True))[::-1]
        surface_maps.save(os.path.join(a.out, 'Maps', name + 'k'), n[..., :2], np.repeat(0.05 + 0.6 * keep['gloss'][::-1, :, None], 3, 2), (0.18 + 0.9 * keep['gloss'])[::-1].clip(0, 1))


packing = j.layout


def layout(o, margin):
    """The search for the margin takes minutes with so many pieces: those in one pass."""
    one = {t.TURRET: 0.25, j.BODY: 0.35, j.MECH: 0.30}.get(o.name)
    j.MARGIN = 'SCALED' if one else 'FRACTION'
    packing(o, margin * (one or 1.0))


j.layout, j.texture, t.track_maps, t.see_through, t.put_tracks = layout, textures, track_maps, seen, put_tracks
e.frames_of, e.rebuilt, e.zones, e.beaten, e.shadow, e.wreck = frames_of, rebuilt, zones, beaten, companions, wreck

if __name__ == '__main__':
    e.main()
