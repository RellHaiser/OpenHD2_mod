"""Builds the Sturmgeschuetz III Ausf. G: new vehicles on the frames of the game's Panzer III, which the game has no assault gun beside, and their wrecks.

    SCULTA_EXE=.../sculta blender -b --factory-startup -P tools/build_stug3g.py -- --game MODELS --out DIR [--tank europe] [--stage body,turret,mech,far,wreck,model]
                                                                                   [--draft] [--shape] [--repaint]

--game    the unpacked game's models: la_Panzer III and what belongs to it. The loader's machine gun is our MG 34: mods/MG34, beside this folder
--tank    europe (la_StugIIIG_E, grey, of the winter of 1942), winter (la_StugIIIG_W, the same under whitewash) or skirts (la_StugIIIG_S, of 1944: cast mantlet, Zimmerit, side skirts, three colours)
--out     gets Models/<model>.4ds, c<model>.4ds (wreck), DM<model>.4ds (hit zones), s<model>.6ds (shadow), <model>_f01_00.5DS and _f02_00.5DS (shots), and
          Maps/la_stuge.bmp (hull), ..t.bmp (casemate, gun), ..m.bmp (wheels, small things), ..l.bmp (levels 1 to 3), ..k.bmp and ..h.bmp (the tracks), ..g.bmp (machine gun), cla_stuge.bmp and cla_stugk.bmp;
          stugw and stugs for the others; _normal.dds for hull, casemate, m and k, _specular.dds of half their size for the same
The other options are those of build_panzer3.py, which does the work: here are only this vehicle's names, the places of its frames and its hit zones.

A casemate in place of the turret: what hangs on the turret in the game's Panzer III hangs on the hull here, and the gun turns by itself in its opening, 10 degrees to either side.
The bow machine gun became the loader's on the roof. The shape is in stug3g_source.py and stug3g_parts.py (hull and running gear in panzer3j_*.py), the paint in stug3g_paint.py.
docs/Vehicle_Pipeline.md explains the steps.
"""
import math
import os
import re
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bmesh                        # noqa: E402
import numpy as np                  # noqa: E402
from mathutils import Matrix        # noqa: E402

import build_panzer3 as e           # noqa: E402  (first: it sets up the tables of build_tiger and build_jeep)
import build_jeep as j              # noqa: E402
import build_mg34 as b              # noqa: E402
import build_tiger as t             # noqa: E402
import hd2_4ds as h                 # noqa: E402
import stug3g_paint as colours      # noqa: E402
import stug3g_parts as plan         # noqa: E402
import stug3g_source as shape       # noqa: E402
import stug3g_tracks as tracks      # noqa: E402
import vehicle_check                # noqa: E402
from build_panzer3j import dome, face_on, planes      # noqa: E402  (what else that file sets, this one sets anew)
from build_panzer4g import each, grown, moved         # noqa: E402

M = 1e-3
LATE = 'skirts' in sys.argv
e.shape, e.plan, e.tracks, e.colours = shape, plan, tracks, colours
t.shape, t.tracks = shape, tracks
e.WRECK = 'cla_stug'
e.TANKS = {'europe': ('la_StugIIIG_E', 'la_Panzer III', 'stuge', colours.EUROPE, ''),
           'winter': ('la_StugIIIG_W', 'la_Panzer III', 'stugw', colours.WINTER, ''),
           'skirts': ('la_StugIIIG_S', 'la_Panzer III', 'stugs', colours.SKIRTS, 'skirts')}
GUN = 368                                                # the 7.5 cm L/48 (tools/add_kwk40.py): StuK 40 and KwK 40 fire the same shells from barrels of the same length
e.SURFACE, j.SMALLER = True, 1
j.SURFACES = j.BODY, t.TURRET, j.MECH
CYLINDERS = '46', '47', '48', '21', '22', '04'
CASEMATE = ('vez', 'Mesh01', 'Mesh04', 'Box04', 'Box19', 'poklop')            # the turret's frames, which hang on the hull here
e.TURNING = CASEMATE + ('Celo_veze01', 'BARREL02_00', 'BARREL01_00')          # what is on the second texture
e.ABOVE = 0

t.FLAT = ('upper', 'tub', 'overhang', 'airboxes', 'fender', 'flaps', 'hatches', 'deckhatches', 'escape', 'rack', 'far', 'covers', 'coverskirts', 'hoods', 'noseplate', 'glacisplate', 'body', 'bay', 'box', 'face', 'facebolted',
          'visorbar', 'visorblock', 'guard', 'loader', 'sight', 'scope', 'plate', 'skirts', 'skirtstraps', 'block', 'gussets', 'lockfoot') + (() if LATE else ('mantlet',))
# small enough to share their corners' normals: a third of the vertices
j.ROUND = tuple(each('telo', 'gearbolts rollerbolts drivebolts escapebolts rearbolts padbolts nosebolts wires hatchlocks decklocks clamps arms lifts')
                + each('Loft04 Loft05', 'hingescrews anglebolts skirtbolts skirtarms skirthooks hingeleaves gussets') + each('vez', 'facebolts visorbolts sillbolts roofbolts hooks')
                + ['Cylinder05__hitchbolts', 'Line04__bolts', 'Celo_veze01__platebolts', 'Celo_veze01__sidebolts', 'Celo_veze01__sleevebolts', 'Box19__loaderbolts', 'Box04__guardbolts', 'poklop__bolts', 'Krabice02__jackfeet',
                   'ROA__bolts', 'SPR__ringbolts', 'IDL__bolts'] + ['Cylinder%s__bolts' % n for n in CYLINDERS])
j.SHARP = 61                                             # bevels run softly into the big faces beside them; the plates in t.FLAT stay flat
j.LAYOUTS = {x: face_on for x in j.ROUND}
j.LAYOUTS.update({x: face_on for x in each('telo', 'cable cableeyes lifts clips driveribs escapehinges escapelock bottlestraps hoodlocks covercatches deckhandles pads deckpads clamps eyerings welds arms bumps dampers buffers rearhooks '
                                           'rearpins idlerarms lock lockfoot cablelamp splash')
                  + each('Loft04 Loft05', 'stays hinge hingeleaves skirtarms skirthooks') + each('vez', 'welds sill roofplate') + each('poklop', 'scopes scopeglass rail lidhinge')
                  + each('Box19', 'loaderpads loaderhandles') + each('Box04', 'guardhinge') + each('Mesh04', 'scope scopeglass sightrails') + each('Krabice02', 'jackstraps blockbands')
                  + ['Mesh03__piperings', 'Krabice01__aerialbase', 'Celo_veze01__plugs']})
j.LAYOUTS.update({x: dome(1, True) for x in each('ROA', 'cap dish tyres inner') + each('SPR', 'hub disc ring drum') + each('IDL', 'hub rings spokes')})
j.LAYOUTS.update({'Cylinder%s__%s' % (n, x): dome(1) for n in CYLINDERS for x in ('tyres', 'dish')})
j.LAYOUTS['telo__drives'] = dome(1)
j.LAYOUTS.update({x: planes for x in each('telo', 'upper tub overhang airboxes covers coverskirts hoods noseplate glacisplate') + each('Loft04 Loft05', 'fender flaps lip skirts')
                  + each('vez', 'body bay box face facebolted visorbar visorblock') + ['Box01__strip', 'Box04__guard', 'Line04__guard', 'Celo_veze01__plate', 'Krabice02__block'] + ([] if LATE else ['Celo_veze01__mantlet'])})
j.LAYOUTS.update({x: dome(0) for x in ['Celo_veze01__sleeve', 'Cylinder51__lamp', 'Cylinder51__lampglass'] + (['Celo_veze01__mantlet'] if LATE else [])})
j.LAYOUTS.update({x: dome(2) for x in ['poklop__drum', 'poklop__lid', 'Cylinder06__lamp'] + each('Krabice02 Krabice03', 'spare sparedisc')})
e.SMALL = tuple('rearhooks eyerings welds driveribs drivebolts escapehinges escapebolts escapelock arms bumps dampers gearbolts rearpins idlerarms hinge hingeleaves hingescrews stays angle anglebolts lamp lampglass foot padbolts '
                'rearlamp hatchlocks pads nosebolts deckpads covercatches deckhandles decklocks hoodfeet hoodlocks lifts clips rearbolts hitchbolts bolts aerialbase jackfeet jackstraps sparenut bottlestraps clamps rollerbolts '
                'gussets skirtbolts skirtarms skirthooks rail lockfoot blockbands splash cablelamp'.split())
e.LOST = tuple('lampglass rearlampglass visorglass scopeglass spadehandle axehandle aerial aerialfoot bottle crowbar cable block blockbands jackfeet jackstraps clips handles aerialbase lock lockfoot'.split())
# the wreck within 8,000 vertices: near by the second far level, with these parts of the first one
e.CLOSE = {'ROA': ('tyres', 'inner', 'dish'), 'SPR': ('disc',), 'IDL': ('rings', 'spokes', 'hub'), 'Celo_veze01': ('mantlet', 'sleeve')}
j.TEXELS = {**{x: 0.45 for x in each('telo', 'arms gearbolts rollerbolts drivebolts driveribs idlerarms cable') + each('Loft04 Loft05', 'angle anglebolts hinge stays skirtbolts rail') + each('SPR', 'drum') + ['IDL__innerspokes', 'telo__wires']
               + each(' '.join('Cylinder' + n for n in CYLINDERS), 'tyres drum arm')},
            'telo__tub': 0.62, 'telo__drives': 0.7, 'telo__bumps': 0.5, 'telo__dampers': 0.5, 'telo__intakes': 0.9, 'telo__buffers': 0.4, 'ROA__inner': 0.35, 'ROA__drum': 0.4, 'ROA__tyres': 0.7, 'ROA__dish': 1.2, 'ROA__bolts': 0.7,
            'SPR__ring': 0.55, 'SPR__hub': 1.1, 'SPR__disc': 1.0, 'IDL__rings': 0.8, 'BARREL02_00__tube': 0.9, 'BARREL01_00__sleeve': 0.3, 'Mesh03__muffler': 0.7, 'Loft04__skirts': 0.72, 'Loft05__skirts': 0.72}

# ---- the frames ------------------------------------------------------------------------------------------------
PIVOT = tuple(v * M for v in shape.GUN)
GUNNER = tuple(v * M for v in shape.MG)


def onto_the_hull(model, names):
    """Frames that hung on the turret hang on the hull now, at the same places."""
    frames = model['frames']
    at = vehicle_check.VehicleChecker.matrices(frames)
    body = next(i for i, f in enumerate(frames) if f['name'] == 'BODY')
    for i, f in enumerate(frames):
        if f['name'] in names:
            assert i > body and np.allclose(at[body][0], np.eye(3)) and np.allclose(at[frames[f['parent'] - 1]['name'] and f['parent'] - 1][0], np.eye(3)), f['name']
            f['parent'] = body + 1
            f['pos'] = tuple(float(v) for v in np.array(at[i][1]) - np.array(at[body][1]))


def rebuilt(model):
    """All places of this vehicle: wheels, seats' eyes, both guns, exhausts, the boxes that meet the world."""
    frames = model['frames']
    onto_the_hull(model, CASEMATE)
    want = {}
    for side, k in (('L', -1), ('R', 1)):
        want['DWH%s00' % side] = (None, None, None)
        want['DWH%s07' % side] = (k * 1.225, 0.696, shape.IDLE * M)
        for i in range(1, 7):
            want['DWH%s%02d' % (side, i)] = (k * 1.225, shape.AXLE * M, (shape.FIRST + (shape.SHIFT if k > 0 else 0) - (i - 1) * shape.STEP) * M)
        want['DWH%s00' % side] = (k * 1.225, 0.696, None)
    gx, gy, gz = PIVOT
    end = shape.MUZZLE * M
    dx, dz = (v * M for v in shape.CUPOLA)
    mx, my, mz = GUNNER
    px, py, pz = (v * M for v in plan.PIPE)
    eye = 1.371                                          # the driver's: he looks along the slit
    sight = (shape.SIGHT[0] * M, 2.010, 1.290)           # the gunner looks out above the sloping plate, near the gun's pivot: there his eye stays over the roof at any elevation
    want.update({
        'HORT01': GUNNER, 'VERT01': GUNNER, 'BARREL01_00': (mx, my, mz - 0.02), 'SHDUM': (mx, my, mz + 0.56),
        'CAMERAFPVGun': (mx, my + 0.105, mz + 0.24), 'CAMERA3RD': (mx, my + 0.105, mz + 0.24), 'VIEW01': (mx - 0.001, my + 0.104, mz + 0.393),
        'CAMERAFPVDriver': (shape.DRIVER * M, eye, 1.244), 'VIEW00': (shape.DRIVER * M, eye - 0.032, 1.543),
        'HORT02': PIVOT, 'VERT02': PIVOT, 'Celo_veze01': (gx, gy, 1.60), 'BARREL02_00': (gx, gy, gz + 0.160), 'SHDUM0': (gx, gy, end),
        'CAMERAFPVMain': sight, 'VIEW02': (sight[0], sight[1] - 0.001, sight[2] + 0.274), 'CAMERA3RD1': (gx, 3.05, -2.60),
        'CAMERAFPVSed': (dx, 2.246, dz - 0.011), 'VIEW03': (dx, 2.168, dz + 0.186),
        'EXHAUST00': (px, py - 0.02, pz - 0.09), 'EXHAUST01': (-px, py - 0.02, pz - 0.09), 'SMOKE_MOTOR': (None, 1.214, None),
        'BODYCOL01': (0.0, 1.640, 0.42), 'SPECCOLL01': (0.0, 1.700, 0.42),
        'BODYCOL02': (gx, gy, 2.60), **{'Dummy0%d' % n: (gx, gy, z) for n, z in ((4, 2.05), (3, 2.65), (2, 3.25), (1, end - 0.12))},
        'SPECCOLL02': (gx, gy, (2.00 + end) / 2)})
    moved(model, want)
    for f in frames:
        n = f['name']
        if n == 'BARREL02_00':
            assert 'itemid51,down10,up15,' in f['params'], f['params']
            f['params'] = re.sub(r'itemid51,.*?vs\d+', 'itemid%d,down6,up20,left10,right10,hs30,vs20' % GUN, f['params'])
        if n == 'BARREL01_00':
            f['params'] = re.sub(r'down\d+,left\d+,right\d+', 'down12,left25,right25', f['params'])
        if n == 'BODYCOL01':
            grown(f, 1.25, 1.0, 1.15)
        if n == 'SPECCOLL01':
            grown(f, 1.27, 1.0, 1.16)
        if n == 'SPECCOLL02':
            grown(f, 1.0, 1.0, (end - 2.00) / 1.19)


def seen(model, places, clear=t.see_through, **how):
    """What stands before the driver's eye is the casemate's. The hull keeps its faces: the floor before his visor turns to the eye too, and without it one looks through the vehicle there."""
    kept = t.KEPT
    t.KEPT = (*kept, 'telo')
    clear(model, places, **how)
    t.KEPT = kept


t.see_through = seen


# ---- what it stands -----------------------------------------------------------------------------------------------
# 80 mm before hull and casemate (the Panzer IV's 80 mm have the same number), 30 on the sides, 50 behind the engine
HITS = {'D_ZONE11': 3900, 'D_ZONE03': 3900, 'D_ZONE04': 800, 'D_ZONE07': 1300}
# the corners of both boxes, below and above: half the width, height in front and behind, Z in front and behind
HULL_BOX = ((1.00, 0.20, 0.20, 2.50, -2.56), (1.00, 1.20, 1.45, 2.74, -2.58))
UPPER_BOX = ((1.28, 1.22, 1.30, 1.69, -0.65), (1.16, 1.94, 1.95, 1.08, -0.55))


def zones(a):
    """The hit zones: the game's two boxes, their corners moved to this hull and to the casemate, which does not turn. Before the explosions' boxes go 3 cm inside."""
    m = h.load(os.path.join(a.game, 'DM%s.4ds' % a.like))
    upper = [f['name'] for f in m['frames'] if f['parent'] and m['frames'][f['parent'] - 1]['name'] == 'HORT02']
    onto_the_hull(m, upper)
    places = vehicle_check.VehicleChecker.matrices(m['frames'])
    for f, (axes, place) in zip(m['frames'], places):
        if not f['name'].startswith(('D_ZONE', 'EXPL')):
            continue
        axes, place = np.array(axes), np.array(place)
        box = UPPER_BOX if f['name'] in upper else HULL_BOX
        middle = (0.0, 1.72, 0.27) if f['name'] in upper else (0.0, 0.80, 0.10)
        inside = 0.03 if f['name'].startswith('EXPL') else 0.0
        for l in f['lods']:
            V = np.frombuffer(l['vertices'], '<f4').reshape(-1, 8).copy()
            Q = V[:, :3] @ axes + place
            for q in Q:
                wide, y0, y1, z0, z1 = box[int(q[1] > middle[1])]
                front = q[2] > middle[2]
                up = q[1] > middle[1]
                q[:] = np.sign(q[0]) * (wide - inside), (y0 if front else y1) + (-inside if up else inside), (z0 - inside) if front else (z1 + inside)
            V[:, :3] = (Q - place) @ np.linalg.inv(axes)
            l['vertices'] = V.astype('<f4').tobytes()
        if f['name'] in HITS:
            raw = isinstance(f['params'], bytes)
            old, new = r'HP\d+', 'HP%d' % HITS[f['name']]
            f['params'] = re.sub(old.encode(), new.encode(), f['params']) if raw else re.sub(old, new, f['params'])
    moved(m, {'HORT02': PIVOT, 'PARTICLE': (0.0, 1.25, -1.70)})
    h.save(m, os.path.join(a.out, 'Models', 'DM%s.4ds' % a.model))


warped = e.beaten


def beaten(o):
    """What the fire leaves: warped fenders; the gun hangs down with its mantlet; the thin plates beside the tracks stay flat (their two sides would run through each other), but each side has lost one."""
    frame, piece = o['part'].split('__')
    if frame in ('Celo_veze01', 'BARREL02_00'):
        _, y, z = PIVOT
        side = j.AWAY * o['level']
        o.data.transform(Matrix.Translation((z, side, y)) @ Matrix.Rotation(math.radians(5), 4, 'Y') @ Matrix.Translation((-z, -side, -y)))
        return
    if piece not in ('skirts', 'rail', 'skirtarms', 'skirtstraps') or not frame.startswith('Loft'):
        return warped(o)
    if piece != 'rail':
        lost = {'Loft04': (-1.72, -0.66), 'Loft05': (0.20, 1.21)}[frame]
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if all(lost[0] < v.co.x < lost[1] for v in f.verts)], context='FACES')
        bm.to_mesh(o.data)
        bm.free()


# ---- the machine gun -----------------------------------------------------------------------------------------------
BACK = 0.27                                              # its jacket lies in the slot, the drum is behind the shield
MG34 = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'mods', 'MG34')


def machine_gun(model, name):
    """Our carried MG 34 with its drum, without the bipod: it lies in the shield's opening."""
    gun = h.load(os.path.join(MG34, 'Models', 'w_mg34.4ds'))
    parts = {f['name']: f for f in gun['frames'] if f.get('lods')}
    plain = next(m for m in model['materials'] if m['flags'] == 0x840001)
    model['materials'].append(b.textured(plain, name))
    number = len(model['materials'])
    lods = []
    for lv, metres in zip(range(3), t.METRES):
        verts, faces, n = [], [], 0
        for part in ('w_mg34', 'mag2'):
            l = parts[part]['lods'][lv]
            V = np.frombuffer(l['vertices'], '<f4').reshape(-1, 8).copy()
            T = np.concatenate([np.frombuffer(g['faces'], '<u2').reshape(-1, 3) for g in l['groups']]).astype(int)
            if part == 'w_mg34' and lv:                  # far off it is one piece: the faces that reach there
                leg = (np.abs(V[:, 0]) > 0.100) | (V[:, 2] > 0.22) & (V[:, 1] < -0.060)
                T = T[~leg[T].any(1)]
            elif part == 'w_mg34':                       # whole pieces that reach far to the side or down ahead of the grip are the bipod's
                _, at = np.unique(V[:, :3].round(4), axis=0, return_inverse=True)
                of = np.arange(at.max() + 1)
                while True:
                    low_ = of[at[T]].min(1)
                    new = of.copy()
                    for c in range(3):
                        np.minimum.at(new, at[T[:, c]], low_)
                    if (new == of).all():
                        break
                    of = new
                lump = of[at.reshape(-1)]
                gone = np.zeros(len(V), bool)
                for u in np.unique(lump):
                    k = lump == u
                    lo, hi = V[k, :3].min(0), V[k, :3].max(0)
                    if max(-lo[0], hi[0]) > 0.100 or (lo[2] > 0.25 and lo[1] < -0.075):
                        gone |= k
                T = T[~gone[T].any(1)]
            if part == 'w_mg34':
                used, T = np.unique(T, return_inverse=True)
                V, T = V[used], T.reshape(-1, 3)
            V[:, :3] += np.array(parts[part]['pos'], '<f4')
            verts.append(V)
            faces.append(T + n)
            n += len(V)
        V, T = np.concatenate(verts), np.concatenate(faces)
        if lv == 0:
            tip = V[V[:, 2] > V[:, 2].max() - 0.02]
            bore = (tip[:, :2].min(0) + tip[:, :2].max(0)) / 2
            print('  machine gun: %d vertices, its bore at %s, %.3f to %.3f' % (len(V), bore.round(4), V[:, 2].min(), V[:, 2].max()))
        V[:, :3] -= (*bore, BACK)
        lods.append({'distance': metres ** 2, 'unk': 0, 'vertices': V.astype('<f4').tobytes(), 'groups': [{'faces': T.astype('<u2').tobytes(), 'material': number}]})
    f = next(f for f in model['frames'] if f['name'] == 'BARREL01_00')
    k = vehicle_check.VehicleChecker.matrices(model['frames'])[model['frames'].index(f)][0][0][0]
    assert abs(k - 1) < 0.01, k
    f['lods'] = lods + [j.tiny(number)]


put, wreck = t.put_tracks, e.wreck


def put_tracks(model, world, wheels, solid, keyed):
    put(model, world, wheels, solid, keyed)
    name = str(model['materials'][solid - 1]['diffuse_map'])
    if name.lower().startswith('cla_'):                  # (the wreck has lost it)
        return
    name = name[:-5].lower() + 'g.bmp'
    machine_gun(model, name)
    for end in ('.bmp', '_specular.dds'):
        shutil.copyfile(os.path.join(MG34, 'Maps', 'w_mg34lod' + end), os.path.join(OUT, 'Maps', name[:-4] + end))


def wrecked(a, donor, *rest):
    """What only the near level has is not in the wreck."""
    for f in donor['frames']:
        if f['name'] in ('Cylinder51', 'Krabice01'):
            f['lods'] = []
    wreck(a, donor, *rest)


OUT = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else '.'
t.put_tracks = put_tracks
e.rebuilt, e.zones, e.beaten, e.wreck = rebuilt, zones, beaten, wrecked

if __name__ == '__main__':
    e.main()
