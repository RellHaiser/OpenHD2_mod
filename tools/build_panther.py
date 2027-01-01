"""Builds the Panzerkampfwagen V "Panther" Ausf. A: new meshes and textures on the frames of the game's Panther, and its wreck.

    SCULTA_EXE=.../sculta blender -b --factory-startup -P tools/build_panther.py -- --game MODELS --out DIR [--stage body,turret,mech,far,wreck,model] [--draft] [--shape] [--repaint]

--game    the unpacked game's models: la_panther and what belongs to it. Names, seats and driving stay the game's
--out     gets Models/la_panther.4ds, cla_panther.4ds (wreck), DMla_panther.4ds (hit zones), sla_panther.6ds (shadow), la_panther_f01_00.5DS and _f02_00.5DS (shots), and
          Maps/la_panta.bmp (hull), ..t.bmp (turret), ..m.bmp (running gear, small things), ..l.bmp (levels 1 to 3), ..k.bmp and ..h.bmp (the tracks), cla_panta.bmp and cla_pantak/h.bmp;
          _normal.dds for hull, turret, m and k, _specular.dds of half their size for the same
The other options are those of build_panzer3.py, which does the work: here are only this tank's names, the places of its frames and its hit zones.

The game's Panther is a sixth too wide and has six road wheels' worth of room for eight: its wheels, seats' eyes, turret, boxes and hit zones move with the new hull. The box CENTRE stays: the driving
values count the centre of mass from it.
The shape is in panther_source.py, panther_parts.py and panther_tracks.py, the paint in panther_paint.py. docs/Vehicle_Pipeline.md explains the steps.
"""
import math
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np                  # noqa: E402
from mathutils import Matrix        # noqa: E402

import build_panzer3 as e           # noqa: E402  (first: it sets up the tables of build_tiger and build_jeep)
import build_jeep as j              # noqa: E402
import build_tiger as t             # noqa: E402
import hd2_4ds as h                 # noqa: E402
import paint                        # noqa: E402
import panther_paint as colours     # noqa: E402
import panther_parts as plan        # noqa: E402
import panther_source as shape      # noqa: E402
import panther_tracks as tracks     # noqa: E402
import vehicle_check                # noqa: E402
from build_panzer3j import dome, face_on, planes      # noqa: E402  (what else that file sets, this one sets anew)
from build_panzer4g import grown, moved               # noqa: E402  (the same)

M = 1e-3
e.shape, e.plan, e.tracks, e.colours = shape, plan, tracks, colours
t.shape, t.tracks = shape, tracks
e.WRECK = 'cla_panta'
e.TANKS = {'europe': ('la_panther', 'la_panther', 'panta', colours.EUROPE, '')}
t.KEPT = e.KEPT = ('VIEW00', 'ChamferBox01', 'SWHEEL', 'VIEW01', 'Zamerovac01', 'VIEW02', 'Zamerovac02', 'VIEW03', 'ChamferBox03')
t.STRIPS = e.STRIPS = {'STRIPR01': 1, 'STRIPL00': -1}
e.TURNING = colours.TURRET
e.SURFACE, j.SMALLER = True, 1
j.SURFACES = j.BODY, t.TURRET, j.MECH
j.MOVING = shape.WHEELS


def each(frames, pieces):
    return ['%s__%s' % (f, p) for f in (frames.split() if isinstance(frames, str) else frames) for p in pieces.split()]


def unrolled(o):
    """A layout for the front guards: along their way ahead and down, the upper side, the under side and the edges each by themselves."""
    me = o.data
    uv = me.uv_layers.active.data
    P = np.array([v.co for v in me.vertices])                       # (Blender's: ahead, left, up)
    top = P[[i for f in me.polygons if f.normal[2] > 0.1 and abs(f.normal[1]) < 0.5 for i in f.vertices]][:, [0, 2]]
    s = top[:, 0] - top[:, 1]                                       # ahead and down
    at_ = np.linspace(s.min(), s.max(), 60)
    bends = min(4, max(1, len(np.unique(np.round(s, 2))) - 2))      # (the far levels have only a few points)
    top = np.stack([np.polyval(np.polyfit(s - s.mean(), top[:, k], bends), at_ - s.mean()) for k in (0, 1)], 1)      # a smooth line: the wreck's guards are bent
    way = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(top, axis=0), axis=1))])
    q = P[:, 0] - P[:, 2]
    deep = np.hypot(*(P[:, [0, 2]] - np.stack([np.interp(q, at_, top[:, k]) for k in (0, 1)], 1)).T)
    along = np.interp(q, at_, way)
    for f in me.polygons:
        n, side = f.normal, 5.0 * (P[f.vertices[0], 1] > 0)
        c = sum(along[i] for i in f.vertices) / len(f.vertices)
        ahead = np.interp(c + 0.01, way, top[:, 0]) - np.interp(c - 0.01, way, top[:, 0]), np.interp(c + 0.01, way, top[:, 1]) - np.interp(c - 0.01, way, top[:, 1])
        end = abs(n[0] * ahead[0] + n[2] * ahead[1]) / max(np.hypot(*ahead), 1e-6) > 0.7
        for l in f.loop_indices:
            i = me.loops[l].vertex_index
            if abs(n[1]) > 0.7:
                uv[l].uv = (along[i], deep[i] + side + (20 if n[1] > 0 else 22))
            elif end:
                uv[l].uv = (P[i, 1] + 30 + 5 * (c > way[-1] / 2) + 2 * side, deep[i])
            else:
                uv[l].uv = (P[i, 1] + side + (10 if n[2] < 0 else 0), along[i])


GUARDS = tuple(shape.GUARDS)
t.FLAT = ('upper', 'tub', 'pannier', 'flanges', 'rearplate', 'walls', 'joints', 'bins', 'lids', 'enginelid', 'deckplates', 'frontlid', 'frames', 'vanes', 'grilles', 'rainflap')
# small enough to share their corners' normals: a third of the vertices
j.ROUND = tuple(each('telo', 'drivebolts visorbolts linkbolts roofbolts hatchhandles hatchposts lockpins fanbolts fanhooks framebolts venthandles lidhandles lidbolts deckbolts ropeclips jackgear couplingbolts couplingchain '
                             'coverbolts linknuts clamps welds cable cableeyes shackles aerialrubber hangers')
                + each('vez', 'welds hatchhandles plugchain linkhooks lifts railstops') + each(shape.WHEELS, 'bolts')
                + ['Loft20__guardbolts', 'Loft20__ribs', 'Loft14__flangebolts', 'Loft11__bandbolts', 'Line02__latches', 'Cylinder07__hasps', 'Celo_tankud__lugs', 'BARREL02_00__brakescrews', 'Cylinder04__lidhandle', 'Box13__block'])
j.SHARP = 61
j.LAYOUTS = {x: face_on for x in j.ROUND}
j.LAYOUTS.update({x: face_on for x in each('telo', 'noselinks linkbars sidelinks linkrails visorhinges visorslit arms bumps idlerarms lock lidhinges capbars deckseams jack couplingjaw couplingpin lugs taillamp tailglass rails '
                                           'stubholes stubs bars cutters logbands shafts blades horns hatchrims') + each('vez', 'links hoods hoodglass plug hatchhinge') + each(GUARDS, 'guard block glass')
                  + each('Box12', 'guard block glass') + each('Line02', 'straps') + each('Loft11', 'bands cradles') + each('Loft14', 'stays') + ['Cylinder04__lidarm', 'Loft20__lampslit', 'Loft20__lampwire', 'Celo_tankud__coaxgun']})
j.LAYOUTS.update({x: dome(1, True) for x in each('WHO', 'tyres dish hub middle inner') + each('WHI', 'tyres dish hub inner') + each('SPR', 'rings spokes drum hub') + each('IDL', 'rims disc ribs hub')})
j.LAYOUTS.update({x: dome(1) for x in ('telo__drives', 'telo__rollers', 'telo__fanwells')})
j.LAYOUTS.update({x: dome(2) for x in ('telo__fans', 'telo__vents', 'telo__caps', 'telo__aerialfoot', 'vez__cupola', 'vez__rail', 'vez__vent', 'Cylinder04__lid', 'Box13__guard')})
j.LAYOUTS.update({x: dome(0) for x in ('telo__coupling', 'vez__hatch', 'Celo_tankud__holerims', 'Celo_tankud__holes')})
j.LAYOUTS['telo__fanwells'] = dome(2)
j.LAYOUTS['Loft20__guard'] = unrolled
j.LAYOUTS.update({x: planes for x in each('telo', 'tub pannier flanges rearplate frontlid hatches enginelid deckplates frames vanes grillewells grilles fanribs log') + ['Line02__bins', 'Line02__lids', 'vez__joints', 'vez__rainflap', 'vez__cheeks']})
e.SMALL = tuple('drives drivebolts rollers idlerarms arms bumps hangers welds visorhinges visorbolts linkbars linkbolts roofbolts hatchhandles hatchposts lock lockpins fanbolts fanhooks framebolts venthandles lidhandles lidhinges '
                'lidbolts capbars deckbolts horns ropeclips jack jackgear couplingjaw couplingbolts coverbolts lugs shackles taillamp linkrails linknuts rails stubs logbands clamps guardbolts lampfoot lampcap flangebolts stays '
                'latches straps hasps bands cradles bandbolts ball'.split())
e.LOST = tuple('lampslit lampwire glass tailglass aerial aerialrubber shafts log logbands cutters bars cable cableeyes ropeclips stubs stubholes clamps plugchain couplingchain'.split())
j.TEXELS = {**{x: 0.5 for x in each('telo', 'drivebolts arms bumps idlerarms hangers welds cable cableeyes ropeclips linkbars linkbolts linkrails linknuts bars clamps shackles couplingchain horns rails stubs roofbolts framebolts')
               + ['vez__welds', 'vez__linkhooks', 'Loft11__cradles', 'Loft20__guardbolts', 'Loft14__flangebolts', 'WHO__middle', 'WHI__inner', 'SPR__drum']},
            **{x: 0.3 for x in ('telo__fanwells', 'telo__grillewells', 'telo__visorwell', 'telo__mgwell', 'Loft18__bores', 'BARREL02_00__brakebore', 'vez__hoodglass', 'vez__ring', 'telo__stubholes')},
            'telo__tub': 0.5, 'telo__drives': 0.45, 'telo__rollers': 0.4, 'WHO__inner': 0.4, 'WHO__tyres': 0.7, 'WHI__tyres': 0.6, 'WHO__dish': 1.3, 'WHI__dish': 1.2, 'WHO__bolts': 0.45, 'WHI__bolts': 0.45, 'SPR__bolts': 0.5,
            'IDL__bolts': 0.5, 'SPR__rings': 0.7, 'SPR__spokes': 1.2, 'SPR__hub': 1.2, 'telo__noselinks': 0.75, 'telo__sidelinks': 0.7, 'vez__links': 0.7, 'telo__vanes': 0.6, 'telo__fanribs': 0.6, 'telo__pannier': 0.75,
            'vez__walls': 1.1, 'vez__cupola': 1.0, 'BARREL02_00__tube': 0.9, 'Loft18__pipes': 0.8, 'telo__aerial': 0.4, 'Loft20__guard': 0.8, 'telo__upper': 1.0}

# ---- the frames ------------------------------------------------------------------------------------------------
low = lambda y: (y - shape.DOWN) * M                                          # noqa: E731  (a height above the ground as the model has it)
at = lambda z: (z + shape.SHIFT) * M                                          # noqa: E731  (the same for the way along)
TURN = (0.0, low(shape.ROOF), at(shape.AXIS))                                 # where the turret turns
HULL = (0.885, 0.850, 0.864)                                                  # this hull against the game's: width, height, length
MIDDLE = (0.0, 1.100, -0.793)


def frames_of(world):
    """j.source_of for this tank: X of a wheel is from the tank's middle, height and place along come from its frame. The shape has no blanks in its names."""
    def source_of(frame):
        m = re.match(r'WH([LR])(\d\d)$', frame)
        if not m:
            return frame.replace(' ', '_'), np.eye(3), 'vehicle'
        axle = int(m.group(2))
        _, y, z = world[frame][1]
        return {0: 'SPR', shape.LAST: 'IDL'}.get(axle, 'WHI' if axle % 2 else 'WHO'), j.half_turn(180 if m.group(1) == 'L' else 0), (0.0, y, z)
    return source_of


def rebuilt(model):
    """All places of this tank: wheels, eyes, turret, guns, exhausts, the boxes that meet the world."""
    want = {}
    for side, k in (('L', -1), ('R', 1)):
        for i in range(shape.LAST + 1):
            z, y = shape.place(i)
            want['DWH%s%02d' % (side, i)] = want['WH%s%02d' % (side, i)] = (k * shape.MIDDLE * M, y * M, z * M)
    _, gy, gz = shape.GUN
    gun, end = low(gy), at(shape.MUZZLE)
    along = lambda z: 0.6 + (z - 0.6) * (end - 0.6) / (4.840 - 0.6)           # noqa: E731  (what stands along the gun)
    mg = (shape.MG[0] * M, low(shape.MG[1]), at(shape.MG[2]))
    x, top, z = shape.CUPOLA[0] * M, low(3018), at(shape.CUPOLA[1])
    want.update({
        'HORT01': mg, 'VERT01': mg,
        'HORT02': TURN, 'VERT02': (0.0, gun, at(gz)), 'BARREL02_00': (0.0, gun, along(2.773)), 'Celo tankud': (0.0, gun, at(gz) + 0.3), 'SHDUM00': (0.0, gun, end),
        'CAMERAFPVMain': (shape.SIGHT[0] * M, low(shape.SIGHT[1]), at(gz + 520) + 0.07), 'VIEW02': (shape.SIGHT[0] * M, low(shape.SIGHT[1]), at(gz + 520) + 0.345),
        'BODYCOL03': (0.0, gun - 0.05, along(1.983)), 'BODYCOL02': (0.0, gun - 0.05, along(4.078)),
        **{'Dummy0%d' % n: (0.0, gun, along(v)) for n, v in ((4, 1.986), (5, 1.339), (6, 2.623), (2, 4.087), (3, 3.440), (1, 4.724))},
        'SPECCOLL02': (0.0, gun, along(2.513)), 'SPECCOLL03': (0.0, gun, along(4.710)),
        'vez': TURN, 'SPECCOLL01': (0.0, 2.270, -1.060), 'BODYCOL01': (0.0, 2.180, -1.060), 'Cylinder04': (x, top - 0.05, z),
        'Box12': (0.430, low(shape.roof_y(250)), at(250)), 'Box13': (0.300, low(shape.roof_y(-900)), at(-900)),
        'CAMERAFPVSed3': (x, top + 0.155, z - 0.015), 'VIEW03': (x, top + 0.078, z + 0.181),
        'SEAT00': (-0.689 + 0.229, 0.778 - 0.200, 0.884 - 0.090), 'SWHEEL': (-0.685 + 0.229, 1.253 - 0.200, 1.311 - 0.090),
        'EXHAUST00': (-plan.PIPES[0][0] * M, low(plan.MOUTH[0]), at(plan.MOUTH[1]) - 0.05), 'EXHAUST01': (plan.PIPES[0][0] * M, low(plan.MOUTH[0]), at(plan.MOUTH[1]) - 0.05),
        'SMOKE_MOTOR': (-plan.FANS[0] * M, low(shape.ROOF) + 0.02, at(plan.FANS[1])),
        **{n: (sx * M, low(shape.ROOF), at(sz)) for n, (sx, sz, _) in shape.GUARDS.items()},
        'SPECCOLL00': (0.0, 1.010, MIDDLE[2]), 'BODYCOLB00': MIDDLE})
    # the boxes first: what hangs on them grows with them
    for f in model['frames']:
        n = f['name']
        if n in ('BODYCOLB00', 'SPECCOLL00'):
            grown(f, *HULL)
        if model['frames'][f['parent'] - 1]['name'] == 'BODYCOLB00' and f['parent']:
            grown(f, 1 / HULL[2], 1 / HULL[0], 1 / HULL[1])                   # (they lie on their side)
        if n == 'SPECCOLL01':
            grown(f, 0.85)
        if n == 'SPECCOLL02':
            grown(f, 1.0, 1.0, (end - 0.6) / (4.840 - 0.6))
        m = re.match(r'WH[LR](\d\d)$', n)
        if m:                                                                 # (the game takes a wheel's size from its mesh)
            r = {0: shape.SPROCKET, shape.LAST: shape.IDLER}.get(int(m.group(1)), shape.WHEEL) * M
            size = vehicle_check.VehicleChecker.matrices(model['frames'])[model['frames'].index(f)][0]
            for l in f['lods']:
                V = np.frombuffer(l['vertices'], '<f4').reshape(-1, 8).copy()
                mid = (V[:, :3].min(0) + V[:, :3].max(0)) / 2
                V[:, :3] = (V[:, :3] - mid) * (2 * r / np.ptp(V[:, :3] @ np.array(size)[:, 1]))
                l['vertices'] = V.tobytes()
    moved(model, want)
    # The game takes a wheel's height from its holder (DWH...) and its radius from the mesh without the frame's scale, which is 1.146 in its Panther: ours are drawn with a radius of 43 cm and stand as if
    # it were 37.5. The belt would be lifted by the difference under each of them, with a step beside the first and the last. So the road wheels' holders go down by that much and the wheels stay where
    # they are drawn. Force and speed follow the game's radius, as before.
    places = vehicle_check.VehicleChecker.matrices(model['frames'])
    lower = {}
    for f, (_, place) in zip(model['frames'], places):
        m = re.match(r'WH([LR])(\d\d)$', f['name'])
        if m and 0 < int(m.group(2)) < shape.LAST:
            y = np.frombuffer(f['lods'][0]['vertices'], '<f4').reshape(-1, 8)[:, 1]
            lower['DWH%s%s' % m.groups()] = (None, place[1] - (shape.WHEEL * M - float(np.ptp(y)) / 2), None)
            lower[f['name']] = tuple(place)
    moved(model, lower)


def zones(a):
    """The hit zones: the game's boxes and what they stand, as large as this hull and this turret and at their places."""
    name = 'DM%s.4ds' % a.like
    m = h.load(os.path.join(a.game, name))
    # along the tank, in height and across: (the game's boxes from, to) and (this tank's)
    along = {'BODY': ((-4.53, 2.97), (-3.98, 2.43)), 'HORT02': ((-2.39, 0.22), (-2.27, 0.32))}
    tall = {'BODY': ((0.45, 2.01), (0.44, 1.76)), 'HORT02': ((2.02, 2.84), (1.775, 2.555))}
    across = {'BODY': ((-1.92, 1.92), (-1.60, 1.60)), 'HORT02': ((-1.40, 1.40), (-1.15, 1.15))}
    before = vehicle_check.VehicleChecker.matrices(m['frames'])
    moved(m, {'HORT02': TURN})
    after = vehicle_check.VehicleChecker.matrices(m['frames'])
    for i, f in enumerate(m['frames']):
        if f['name'].startswith(('D_ZONE', 'EXPL')):
            over = 'HORT02' if f['parent'] and m['frames'][f['parent'] - 1]['name'] == 'HORT02' else 'BODY'
            for l in f['lods']:                          # (the corners themselves are moved: the frames stay)
                V = np.frombuffer(l['vertices'], '<f4').reshape(-1, 8).copy()
                axes, place = np.array(before[i][0]), np.array(before[i][1])
                Q = V[:, :3] @ axes + place
                for k, ((o0, o1), (n0, n1)) in ((0, across[over]), (1, tall[over]), (2, along[over])):
                    Q[:, k] = n0 + (Q[:, k] - o0) * (n1 - n0) / (o1 - o0)
                V[:, :3] = (Q - np.array(after[i][1])) @ np.linalg.inv(np.array(after[i][0]))
                l['vertices'] = V.astype('<f4').tobytes()
    h.save(m, os.path.join(a.out, 'Models', 'DM%s.4ds' % a.model))


def beaten(o):
    """What the fire leaves: guards and thin sheet that have warped, the gun hanging down with its shield."""
    frame, piece = o['part'].split('__')
    side = j.AWAY * o['level']
    if frame in ('Loft20', 'Line02', 'Loft18') or piece in ('hangers', 'stays'):
        P = np.array([v.co for v in o.data.vertices])
        P[:, 1] -= side
        P += np.stack([paint.noise(P, 2.6, 30 + i) - 0.5 for i in range(3)], 1) * 0.09 + np.stack([paint.noise(P, 8, 40 + i) - 0.5 for i in range(3)], 1) * 0.03
        P[:, 1] += side
        o.data.vertices.foreach_set('co', P.ravel())
    if frame in ('BARREL02_00', 'Celo_tankud'):
        y, z = low(shape.GUN[1]), at(shape.GUN[2])
        o.data.transform(Matrix.Translation((z, side, y)) @ Matrix.Rotation(math.radians(5), 4, 'Y') @ Matrix.Translation((-z, -side, -y)))


shadow = e.shadow


def companions(a, model, world, wheels):
    """What build_panzer3 makes for new vehicles only: this tank's hull and gun have moved, so the game's files do not fit."""
    shadow(a, model, world, wheels)
    zones(a)
    e.shots(a, model)


def seen(model, places, **_):
    """The driver looks out through the window in the game's inner wall (VIEW00), through what lies on the glacis far ahead of him: there every face goes that is turned to his eye. From outside these
    are backs and undersides. The guards and the lamp stay whole, one can walk round them."""
    here = {f['name']: k for k, f in enumerate(model['frames'])}
    i, eye = here['telo'], np.array(places[here['CAMERAFPVDriver']][1])
    P = np.array(list(vehicle_check.VehicleChecker.points(model['frames'][i], places[i])))
    lean = math.radians(55)
    above = (P[:, 1] - low(shape.ROOF)) * math.sin(lean) + (P[:, 2] - at(shape.BROW)) * math.cos(lean)      # over the plate
    lies = (above > -0.07) & (np.abs(P[:, 0]) < 0.80) & (P[:, 2] > at(shape.BROW) - 0.02)
    P = P - eye
    S = np.array([(1 - u - v, u, v) for u in np.linspace(0, 1, 17) for v in np.linspace(0, 1, 17) if u + v < 1.001])      # points all over a face
    gone = 0
    for g in model['frames'][i]['lods'][0]['groups']:
        T = np.frombuffer(g['faces'], '<u2').reshape(-1, 3)
        n = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]])
        out = np.flatnonzero(lies[T].all(1) & ((n * P[T[:, 0]]).sum(1) < 0) & (n[:, 2] < 0.5 * np.linalg.norm(n, axis=1)))
        Q = np.einsum('sk,fkc->fsc', S, P[T[out]])
        z = np.maximum(Q[:, :, 2], 1e-3)
        window = ((np.abs(Q[:, :, 0]) < 0.37 * z) & (Q[:, :, 1] > -0.15 * z) & (Q[:, :, 1] < 0.28 * z)).any(1)
        g['faces'] = np.delete(T, out[window], 0).tobytes()
        gone += int(window.sum())
    print("  the driver's window: without %d faces" % gone)


packing = j.layout


def layout(o, margin):
    """The search for the margin takes minutes with so many pieces: those in one pass."""
    if o.name != j.MECH:                                             # the bow shows its paste as finely as the glacis; the rest of the tub lies behind the wheels
        size = o.data.attributes['texels'].data
        for f in o.data.polygons:
            if f.area > 0.05 and f.normal[0] > 0.4 and f.normal[2] > 0.4 and abs(size[f.index].value - j.TEXELS['telo__tub']) < 1e-3:
                size[f.index].value = 1.0
    one = {t.TURRET: 0.6, j.BODY: 0.35, j.MECH: 0.30}.get(o.name)
    j.MARGIN = 'SCALED' if one else 'FRACTION'
    packing(o, margin * (one or 1.0))


j.layout = layout
t.see_through = seen
e.frames_of, e.rebuilt, e.zones, e.beaten, e.shadow = frames_of, rebuilt, zones, beaten, companions

if __name__ == '__main__':
    e.main()
