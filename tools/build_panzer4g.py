"""Builds the Panzerkampfwagen IV Ausf. G: new vehicles on the frames of the game's Panzer III, which the game has no Panzer IV beside, and their wrecks.

    SCULTA_EXE=.../sculta blender -b --factory-startup -P tools/build_panzer4g.py -- --game MODELS --out DIR [--tank europe] [--stage body,turret,mech,far,wreck,model]
                                                                                     [--draft] [--shape] [--repaint]

--game    the unpacked game's models: la_Panzer III and what belongs to it
--tank    europe (la_Panzer4G_E, grey, of 1942), desert (la_Panzer4G_A), winter (la_Panzer4G_W, whitewash, smoke launchers) or skirts (la_Panzer4G_S, of 1943: the longer gun, plates
          round hull and turret, three colours); f2 (la_Panzer4F2, the Ausf. F2 of spring 1942: round muzzle brake, smoke candles in a box behind, spare wheels on the left)
--out     gets Models/<model>.4ds, c<model>.4ds (wreck), DM<model>.4ds (hit zones), s<model>.6ds (shadow), <model>_f01_00.5DS and _f02_00.5DS (shots), and
          Maps/la_pz4ge.bmp (hull), ..t.bmp (turret), ..m.bmp (wheels, small things), ..l.bmp (levels 1 to 3), ..k.bmp and ..h.bmp (the tracks), cla_pz4ge.bmp and cla_pz4gk/h.bmp;
          pz4ga, pz4gw and pz4gs for the others; _normal.dds for hull, turret, m and k, _specular.dds of half their size for the same
The other options are those of build_panzer3.py, which does the work: here are only this tank's names, the places of its frames and its hit zones.

It has eight road wheels on each side, the Panzer III six: the frames DWHL08, DWHL09, DWHR08 and DWHR09 are new, the idler is number 9. A mission's driving values have a set for each axle, and
those of a Panzer III end with the seventh: docs/Vehicle_Pipeline.md has the ones for ten axles.
The shape is in panzer4g_source.py, panzer4g_parts.py and panzer4g_tracks.py, the paint in panzer4g_paint.py. docs/Vehicle_Pipeline.md explains the steps.
"""
import copy
import os
import re
import sys

import bmesh

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np                  # noqa: E402

import build_panzer3 as e           # noqa: E402  (first: it sets up the tables of build_tiger and build_jeep)
import build_jeep as j              # noqa: E402
import build_tiger as t             # noqa: E402
import hd2_4ds as h                 # noqa: E402
import panzer4g_paint as colours    # noqa: E402
import panzer4g_parts as plan       # noqa: E402
import panzer4g_source as shape     # noqa: E402
import panzer4g_tracks as tracks    # noqa: E402
import vehicle_check                # noqa: E402
from build_panzer3j import dome, face_on, planes      # noqa: E402  (what else that file sets, this one sets anew)

M = 1e-3
e.shape, e.plan, e.tracks, e.colours = shape, plan, tracks, colours
t.shape, t.tracks = shape, tracks
e.WRECK = 'cla_pz4g'
e.TANKS = {'europe': ('la_Panzer4G_E', 'la_Panzer III', 'pz4ge', colours.EUROPE, ''),
           'desert': ('la_Panzer4G_A', 'la_Panzer III', 'pz4ga', colours.DESERT, 'desert'),
           'winter': ('la_Panzer4G_W', 'la_Panzer III', 'pz4gw', colours.WINTER, 'winter'),
           'skirts': ('la_Panzer4G_S', 'la_Panzer III', 'pz4gs', colours.SKIRTS, 'skirts'),
           'f2': ('la_Panzer4F2', 'la_Panzer III', 'pz4f2', colours.F2, 'f2')}
if 'f2' in sys.argv:                                     # (it is a mod by itself)
    e.WRECK = 'cla_pz4f2'
    tracks.SORTED = True
    # its wreck stays within 8,000 vertices: near by the second far level, with these parts of the first one
    e.CLOSE = {'ROA': ('tyres', 'inner', 'dish'), 'SPR': ('disc', 'hub'), 'IDL': ('rings', 'spokes', 'hub'), 'poklop': ('drum',)}
GUN = {'skirts': 368}                                    # 7.5 cm guns of its own (tools/add_kwk40.py): L/43, and L/48 on the last one
e.SURFACE, j.SMALLER = True, 1
j.SURFACES = j.BODY, t.TURRET, j.MECH
CYLINDERS = '46', '47', '48', '21', '22', '04'


def each(frames, pieces):
    return ['%s__%s' % (f, p) for f in frames.split() for p in pieces.split()]


t.FLAT = ('upper', 'tub', 'overhang', 'intakes', 'walls', 'door', 'fender', 'flaps', 'guards', 'splash', 'hatches', 'deckhatches', 'lids', 'collar', 'visor', 'visorblock', 'plate', 'case', 'caselid', 'bin',
          'binlid', 'boxes', 'trays', 'housing', 'hoods', 'grids', 'gridframes', 'far', 'noserack', 'inner', 'skirts', 'shelf', 'humps', 'browcaps', 'block', 'trough', 'smokebox')
# small enough to share their corners' normals: a third of the vertices
j.ROUND = tuple(['ROA__ribs'] + each('telo', 'gearbolts rollerbolts drivebolts idlerbolts capbolts rearbolts lowbolts padbolts visorbolts sidebolts aerialbolts hatchlocks decklocks stripbolts towbolts gridbolts slats smokebolts')
                + each('Loft04 Loft05', 'hingescrews anglebolts flapscrews') + each('vez', 'visorbolts cones pistolnut binscrews binfeet skirtbolts') + each('Mesh01 Mesh04', 'cones')
                + ['Cylinder05__hitchbolts', 'Krabice01__legbolts', 'Krabice03__traybolts', 'Celo_veze01__platebolts', 'Box19__portbolts', 'poklop__bolts', 'ROA__bolts', 'SPR__bolts', 'SPR__ringbolts', 'IDL__bolts']
                + ['Cylinder%s__bolts' % n for n in CYLINDERS])
# and so are small boxes: hooks, straps, clamps
j.ROUND += tuple(each('telo', 'clamps arms cablehooks lifts lidhandles') + each('Loft04 Loft05', 'skirtarms skirthooks hingeleaves') + each('vez', 'skirthinges skirtarms catch straps') + each('Mesh01 Mesh04', 'catch straps')
                 + ['Krabice02__jackfeet', 'Krabice01__legs', 'Krabice03__caselocks', 'Krabice01__caselocks'])
j.SHARP = 61                                             # bevels run softly into the big faces beside them; the plates in t.FLAT stay flat
j.LAYOUTS = {x: face_on for x in j.ROUND}
j.LAYOUTS.update({x: face_on for x in each('telo', 'cable cableeyes cablehooks lifts driveribs bottlestraps deckhandles deckeyes deckpads clamps welds mgframe mginner arms bumps casts buffers noselinks glacislinks '
                                           'linkrack aerialbase idlerarms caps towlugs towpins towplates pads lidhinges lidhandles lidflaps intakeribs shackles rodstraps liftplates stripbolts')
                  + each('Loft04 Loft05', 'stays hinge hingeleaves skirtarms skirthooks angle') + each('vez', 'rails gutter hinges knuckles straps lugs lughooks catch portpin caparms pistol flapball doorstop '
                                                                                                      'smokebar smokebands welds skirtarms skirthinges binlatches binarms binhinges')
                  + each('Mesh01 Mesh04', 'knuckles straps catch portpin flapball') + ['Krabice03__caselocks', 'Krabice03__casehandle', 'Krabice01__caselocks', 'Krabice01__casehandle', 'telo__smokehinges', 'Krabice02__jackfeet', 'Krabice02__jackstraps', 'Krabice01__legs', 'Mesh03__piperings',
                                                                                         'poklop__lidhinges', 'poklop__slitcheeks', 'Line04__straps', 'Cylinder05__hitchpin', 'Cylinder05__chain', 'Box04__porthinge']})
j.LAYOUTS.update({x: dome(1, True) for x in each('ROA', 'cap dish tyres inner') + each('SPR', 'hub disc ring drum rims') + each('IDL', 'hub rings flanges')})
j.LAYOUTS.update({'Cylinder%s__%s' % (n, x): dome(1) for n in CYLINDERS if n not in ('47', '04') for x in ('tyres', 'dish')})
j.LAYOUTS['telo__drives'] = dome(1)
j.LAYOUTS.update({x: planes for x in each('telo', 'upper tub overhang visor visorblock boxes intakes hatches lids deckhatches hoods noserack grids shelf smokebox') + each('Loft04 Loft05', 'fender flaps lip guards skirts splash')
                  + each('vez', 'walls bin binlid door skirts') + each('Mesh01 Mesh04', 'door') + each('Krabice03 Krabice01', 'trays case caselid') + each('Celo_veze01', 'housing inner plate') + ['Box01__strip']})


def unrolled(o):
    """A layout for the sheet bent round the bin: its two sides as long as they are, the edges apart."""
    line = shape.behind(120) * M
    line = np.array([*line, *[(-x, z) for x, z in line[-2::-1]]])
    way = np.gradient(line, axis=0)
    way /= np.hypot(*way.T)[:, None]
    far = np.r_[0, np.cumsum(np.hypot(*np.diff(line, axis=0).T))]
    me = o.data
    uv = me.uv_layers.active.data
    for p in me.polygons:
        c, n = np.array((-p.center[1], p.center[0])), np.array((-p.normal[1], p.normal[0]))
        i = np.hypot(*(line - c).T).argmin()
        edge, end = abs(p.normal[2]) > 0.5, abs(n @ way[i]) > 0.7
        inside = n @ (-way[i][1], way[i][0]) < 0
        for l in p.loop_indices:
            x, y, z = -(v := me.vertices[me.loops[l].vertex_index].co)[1], v[2], v[0]
            at = line - (x, z)
            i = np.hypot(*at.T).argmin()
            u, deep = far[i] - at[i] @ way[i], at[i] @ (-way[i][1], way[i][0])
            uv[l].uv = (u, deep + (20.0 if p.normal[2] > 0 else 22.0)) if edge else (deep + (24.0 if c[0] > 0 else 26.0), y) if end else (u, y + (10.0 if inside else 0.0))


j.LAYOUTS['vez__skirtwrap'] = unrolled
j.LAYOUTS.update({x: dome(0) for x in each('Celo_veze01', 'sleeve mgboss') + ['Cylinder51__lamp', 'Cylinder51__glass', 'Loft05__horn']})
j.LAYOUTS.update({x: dome(2) for x in ('poklop__drum', 'Box19__port', 'Box04__port', 'Cylinder06__lamp', 'telo__fillers')})
e.SMALL = tuple('drivebolts driveribs arms bumps casts gearbolts rollerbolts idlerarms idlerbolts caps capbolts welds hinge hingeleaves hingescrews stays angle anglebolts flapscrews padbolts pads deckpads visorbolts '
                'sidebolts hatchlocks decklocks deckhandles deckeyes lidhinges lidhandles lidflaps lifts liftplates rearbolts lowbolts stripbolts hitch hitchbolts bolts aerialbolts aerialbase legs jackfeet jackstraps '
                'caselocks casehandle bottlestraps clamps cancaps cans noserack linkrack towplates towlugs towbolts traybolts rodstraps cablehooks lamp notekhead horn rearlamp brackets straps tankpipe tankends '
                'intakeribs gridbolts skirtarms skirthooks rail bottle fillerbars shackles sparenut smokebolts smokehinges'.split())
e.LOST = tuple('lampglass glass rearlampglass visorglass spadehandle axehandle hammer cutters aerial aerialfoot trough troughfar log straps bottle crowbar cancaps cable block boxstraps lampcable rods rodstraps'.split())
j.TEXELS = {**{x: 0.45 for x in each('telo', 'arms gearbolts rollerbolts drivebolts driveribs idlerarms idlerbolts capbolts cable buffers lowbolts deckeyes stripbolts gridbolts')
               + each('Loft04 Loft05', 'angle anglebolts hinge stays') + each('ROA', 'inner drum') + each('SPR', 'drum rims') + each('Cylinder05', 'chain hitchbolts') + ['IDL__innerspokes', 'vez__ring', 'telo__shelf']
               + each(' '.join('Cylinder' + n for n in CYLINDERS), 'tyres drum arm')},
            'telo__tub': 0.62, 'telo__drives': 0.7, 'telo__bumps': 0.5, 'telo__casts': 0.6, 'telo__caps': 0.5, 'telo__noselinks': 0.7, 'telo__glacislinks': 0.8, 'telo__rods': 0.6, 'telo__slats': 0.5,
            'ROA__tyres': 0.7, 'ROA__dish': 1.2, 'ROA__bolts': 0.7, 'SPR__ring': 0.55, 'SPR__hub': 1.1, 'SPR__disc': 1.0, 'SPR__bolts': 0.6, 'SPR__ringbolts': 0.5, 'IDL__rings': 0.8,
            'vez__walls': 1.1, 'vez__bin': 0.95, 'vez__skirts': 0.75, 'vez__skirtwrap': 0.75, 'Loft04__skirts': 0.62, 'Loft05__skirts': 0.62, 'BARREL02_00__tube': 0.9, 'Mesh03__muffler': 0.7}

# ---- the frames ------------------------------------------------------------------------------------------------
TURN = (0.0, (shape.DECK - shape.DOWN) * M, shape.AXIS * M)                   # where the turret turns
low = lambda y: (y - shape.DOWN) * M                                          # noqa: E731  (a height above the ground as the model has it)
EYE = low(1330.0)                                                             # the driver's: he looks along the slit
HULL, OLD_HULL = (-0.06, 2.89), (0.073, 2.72)                                 # the middle and half the length of what stands in the way: this tank's, the game's Panzer III's


def moved(model, want):
    """Puts the frames at the places `want` {name: (x, y, z) in the model}; what hangs on them goes along."""
    frames = model['frames']
    old = vehicle_check.VehicleChecker.matrices(frames)
    new = []
    for i, f in enumerate(frames):
        p = f['parent']
        base, before = (new[p - 1], np.array(old[p - 1][1])) if p else (np.zeros(3), np.zeros(3))
        at = np.array(old[i][1]) - before + base
        if f['name'] in want:
            at = np.array([a if a is not None else b for a, b in zip(want[f['name']], at)], float)
            above = np.array(old[p - 1][0]) if p else np.eye(3)               # (rows: the parent's axes)
            f['pos'] = tuple(float(v) for v in np.linalg.solve(above.T, at - base))
        new.append(at)
    missing = set(want) - {f['name'] for f in frames}
    assert not missing, missing


def grown(f, x=1.0, y=1.0, z=1.0):
    f['scale'] = tuple(a * b for a, b in zip(f['scale'], (x, y, z)))


def rebuilt(model):
    """Two axles more, and all places of this tank: wheels, seats' eyes, turret, guns, exhaust, smoke, the boxes that meet the world."""
    kind = next((k for k in ('desert', 'winter', 'skirts', 'f2') if k in sys.argv), '')
    frames = model['frames']
    at = {f['name']: i for i, f in enumerate(frames)}
    for side in 'LR':                                    # the idler goes to the end, road wheels like the sixth take its place
        idle = [copy.deepcopy(frames[at[n + side + '07']]) for n in ('DWH', 'WH')]
        for number in ('07', '08', '09'):
            for k, n in enumerate(('DWH', 'WH')):
                f = idle[k] if number == '09' else copy.deepcopy(frames[at[n + side + '06']])
                f['name'] = n + side + number
                if number == '07':
                    f['parent'] = 0 if k == 0 else at['DWH' + side + '07'] + 1
                    frames[at[f['name']]] = f
                else:
                    f['parent'] = 0 if k == 0 else len(frames)
                    frames.append(f)
    want = {}
    for side, k in (('L', -1), ('R', 1)):
        for i in range(10):
            z, y = shape.place(i)
            want['DWH%s%02d' % (side, i)] = want['WH%s%02d' % (side, i)] = (k * shape.MIDDLE * M, y * M, z * M)
    gx, gy, gz = shape.GUN
    end = shape.LONG[kind] * M
    drum = [v * M for v in shape.CUPOLA]
    eye = low(shape.ROOF) + 0.500                        # the commander's: so far over his closed lid that the frame of his sight hides it
    want.update({
        'HORT01': (shape.MG[0] * M, low(shape.MG[1]), shape.MG[2] * M), 'CAMERAFPVDriver': (shape.DRIVER * M, EYE, 1.350), 'VIEW00': (shape.DRIVER * M, EYE - 0.032, 1.649),
        'HORT02': TURN, 'VERT02': (0.0, low(gy), gz * M), 'BARREL02_00': (0.0, low(gy), gz * M + 0.160), 'SHDUM0': (0.0, low(gy), end),
        'CAMERAFPVMain': (-0.372, low(2042), 1.512), 'VIEW02': (-0.372, low(2041), 1.786),        # (in front, or the gun's housing covers a third of the sight)
        'CAMERAFPVSed': (drum[0], eye, drum[1] - 0.011), 'VIEW03': (drum[0], eye - 0.078, drum[1] + 0.186),
        'EXHAUST00': (plan.PIPE[0] * M, low(plan.PIPE[1]) - 0.02, plan.PIPE[2] * M), 'EXHAUST01': (plan.PIPE[0] * M, low(plan.PIPE[1]) - 0.02, plan.PIPE[2] * M - 0.03),
        'SMOKE_MOTOR': (0.0, low(1600), -1.70), 'AI00': (0.0, None, 2.75), 'AI01': (0.0, None, -2.95),
        'BODYCOL01': (0.0, 1.90, -0.12), 'SPECCOLL01': (0.0, 2.05, -0.12),
        'BODYCOL02': (0.0, low(gy), 2.40), **{'Dummy0%d' % n: (0.0, low(gy), z) for n, z in ((4, 1.45), (3, 2.10), (2, 2.75), (1, end - 0.12))},
        'SPECCOLL02': (0.0, low(gy), (1.30 + end) / 2), 'BODYCOLB00': (0.0, 1.19, HULL[0]), 'SPECCOLL00': (0.0, 0.80, HULL[0]), 'CENTRE': (0.0, 1.36, HULL[0])})
    moved(model, want)
    long_ = HULL[1] / OLD_HULL[1]
    for f in frames:
        n = f['name']
        if n == 'BARREL02_00':
            assert 'itemid51,' in f['params'], f['params']
            f['params'] = f['params'].replace('itemid51,', 'itemid%d,' % GUN.get(kind, 367))
        if n == 'BODYCOLB00':
            grown(f, 1.0, 1.20, long_)
        if n == 'SPECCOLL00':
            grown(f, 1.0, 1.13, long_)
        if n == 'CENTRE':
            grown(f, 1.0, 1.06, long_)
        if n == 'SPECCOLL01':
            grown(f, 1.0, 1.0, 0.97)
        if n == 'SPECCOLL02':
            grown(f, 1.0, 1.0, (end - 1.30) / 1.19)


# ---- what it stands -----------------------------------------------------------------------------------------------
# against the game's Panzer III: 50 mm of steel before hull and turret, not 30; from the winter of 1942 on 80 mm before the hull. The sides (30) and the rear (20) as there
HITS = {'D_ZONE11': 2900, 'D_ZONE03': 1700}
THICK = {'winter': 3900, 'skirts': 3900}


def zones(a):
    """The hit zones: the game's boxes, as large as this hull and this turret and at their places."""
    m = h.load(os.path.join(a.game, 'DM%s.4ds' % a.like))
    hits = dict(HITS, **({'D_ZONE11': THICK[a.early]} if a.early in THICK else {}))
    moved(m, {'HORT02': TURN, 'PARTICLE': (0.0, 1.25, -1.70)})
    # both boxes as they are: (their middle, their size), and as they shall be, in height and length
    boxes = {'HORT02': (((1.722, 0.62), (1.943, 0.63)), ((0.275, 1.99), (-0.115, 1.97)), 0.98), 'BODY': (((0.803, 1.20), (0.960, 1.30)), ((0.105, 5.39), (0.120, 5.20)), 1.08)}
    world = vehicle_check.VehicleChecker.matrices(m['frames'])
    want = {}
    for f, (axes, p) in zip(m['frames'], world):
        if f['name'].startswith(('D_ZONE', 'EXPL')):
            above = m['frames'][f['parent'] - 1]['name']
            ys, zs, wide = boxes[above]
            y = p[1] - ((TURN[1] - 1.411) if above == 'HORT02' else 0.0)      # (the turret's have come along with it)
            z = p[2] - ((TURN[2] - 0.358) if above == 'HORT02' else 0.0)
            want[f['name']] = (0.0, *(n0 + (v - o0) * n1 / o1 for v, ((o0, o1), (n0, n1)) in ((y, ys), (z, zs))))
            grow = (wide, ys[1][1] / ys[0][1], zs[1][1] / zs[0][1])
            grown(f, *(grow[int(np.argmax(np.abs(row)))] for row in np.array(axes)))         # (the boxes are turned: their own axes are not the tank's)
        if f['name'] in hits:
            raw = isinstance(f['params'], bytes)
            old, new = r'HP\d+', 'HP%d' % hits[f['name']]
            f['params'] = re.sub(old.encode(), new.encode(), f['params']) if raw else re.sub(old, new, f['params'])
    moved(m, want)
    h.save(m, os.path.join(a.out, 'Models', 'DM%s.4ds' % a.model))


warped = e.beaten


def beaten(o):
    """The thin plates beside the tracks stay flat (their two sides would run through each other), but each side has lost one."""
    frame, piece = o['part'].split('__')
    if piece not in ('skirts', 'rail', 'skirtarms') or not frame.startswith('Loft'):
        return warped(o)
    if piece == 'skirts':
        lost = {'Loft04': (-1.62, -0.61), 'Loft05': (0.35, 1.36)}[frame]
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if all(lost[0] < v.co.x < lost[1] for v in f.verts)], context='FACES')
        bm.to_mesh(o.data)
        bm.free()


e.rebuilt, e.zones, e.beaten = rebuilt, zones, beaten

if __name__ == '__main__':
    e.main()
