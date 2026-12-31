"""Builds the game's American half-track, la_halftruck: a new M3 on the game's frames, its wreck, its shadow and its hit zones.

    SCULTA_EXE=.../sculta blender -b --factory-startup -P tools/build_halftrack.py -- --game MODELS --out DIR [--stage body,room,mech,far,wreck,model] [--draft] [--repaint] [--no-maps]

--game    the game's la_halftruck.4ds and DMla_halftruck.4ds
--out     gets Models/la_halftruck.4ds, cla_halftruck.4ds, DMla_halftruck.4ds, sla_halftruck.6ds and Maps/: la_m3htb.bmp (armour, wings, bumper), la_m3hti.bmp (inside, seats, racks), la_m3htm.bmp
          (wheels, mechanics), la_m3htk.bmp and la_m3hth.bmp (tracks), la_m3htl.bmp (levels 1 to 3), cla_m3htl.bmp, cla_m3htk.bmp and cla_m3hth.bmp (the wreck); the first four also with the
          normal and specular maps that OpenHD2 reads (_normal.dds, _specular.dds)

The shape is in halftrack_source.py and halftrack_parts.py, the tracks in halftrack_tracks.py, the paint in halftrack_paint.py; the steps are those of build_jeep.py. All stages but the last can run at once.

The game's road wheels are 24 cm high, the real ones 30. How it drives depends on their size (the engine's force is divided by it), so the size the game reads has to stay. It reads that from a
wheel's mesh alone, without its frame's scale (GetHierarchyBBox): so the mesh keeps the old size, and the frame is scaled to the real one. What the game never touches either is a wheel's height
below the frame that it hangs on: with that, the larger wheels stand on the thin band.
"""
import argparse
import json
import math
import os
import re
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Matrix
from mathutils.bvhtree import BVHTree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_kuebel as kb           # noqa: E402    (these have settings of build_jeep of their own: all are replaced below)
import build_panzer3j as pz         # noqa: E402
import build_opel as opel           # noqa: E402
from build_bedford import surface   # noqa: E402
import build_jeep as j              # noqa: E402
import build_mg34 as b              # noqa: E402
import build_shadows                # noqa: E402
import build_tiger as t             # noqa: E402
import halftrack_source as shape    # noqa: E402
import halftrack_tracks as tracks   # noqa: E402
import hd2_4ds as h                 # noqa: E402
import paint                        # noqa: E402
import sculta                       # noqa: E402
import surf                         # noqa: E402
import surface_maps                 # noqa: E402
import vehicle_check                # noqa: E402
from halftrack_paint import burnt, painted      # noqa: E402
from halftrack_parts import PLAIN   # noqa: E402

MODEL = 'la_halftruck'
M = 1e-3
LAMPS = {'LIGHTRE01': (0.668, 1.132, 2.213), 'LIGHTRE00': (-0.668, 1.132, 2.213)}
# The three in the back sit on the real car's seats along the walls, not on benches across: place and the way they look (1 to the right, -1 to the left)
ACROSS = {'SEAT03': ((-0.750, 1.248, -1.110), 1), 'SEAT04': ((0.750, 1.248, -1.525), -1), 'SEAT05': ((-0.750, 1.248, -2.355), 1)}
INWARDS = {'SEAT01': -0.040, 'SEAT02': -0.084}           # the two beside the driver: the cab gets narrower towards the windscreen
STRIPS = {'STRIPR00': 1, 'STRIPL00': -1}
METRES = (15.0, 32.0, 62.0, 0.0)                        # up to where each level is drawn
SETS = {'body': 'b', 'room': 'i', 'mech': 'm', 'far': 'l'}
SIZES = {'body': 2048, 'room': 2048, 'mech': 2048, 'far': 2048, 'wreck': 1024}
BRIGHT = {'body': 0.215, 'room': 0.205, 'mech': 0.165, 'far': 0.200, 'wreck': 0.085}
ROOM = ('Rectangle26', 'Rectangle23', 'Rectangle24', 'Rectangle08', 'Rectangle01', 'Rectangle12', 'Rectangle16', 'Loft50', 'Loft51', 'loft07', 'Loft03')
MECH = ('Box10', 'Box25', 'Box26', 'AXIS00', 'Rectangle17', 'Rectangle31', 'navijak')

t.shape, t.tracks, t.KEPT, t.STRIPS = shape, tracks, (), STRIPS
opel.BACKED = ()
j.AWAY = 10.0
j.MOVING = ('FWHEEL', 'ROADWHEEL', 'SPROCKET', 'IDLER', 'SWHEEL')      # these stand apart: they throw no shade on the rest
j.MIDDLE, j.SHARP, j.PACK = 0.0, 73, 'CONCAVE'          # (a round bar of five sides is round; the plates are in FLAT)
TURNED = ('FWHEEL__tire', 'ROADWHEEL__tires', 'SPROCKET__rims', 'IDLER__rims', 'FWHEEL__rim')
j.ROUND = set(TURNED)                                    # (and what is in SOFT: parts_of)
SMALL = set('bead coils bezels knobs levers grip lever foot feet clutch cushions cushion hook roller caps shackles pedals'.split())      # laid out like those in PLAIN
SOFT = tuple('tilthooks seatlegs bead coils pins lacing rungs grip cable rope'.split())        # wire and thin bars of three or four sides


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


def small(o):
    """pz.face_on without a cut between front and back: the two sides of such small things may share their paint."""
    was = o['part'] in j.ROUND
    j.ROUND.add(o['part'])
    pz.face_on(o)
    if not was:
        j.ROUND.discard(o['part'])


j.LAYOUTS = {'SWHEEL__rim': lambda o: j.round_about(o, 0, 0.207), 'ROADWHEEL__drums': side_by_side, **{p: side_by_side for p in TURNED}}
j.TEXELS = {'telo__nose': 1.3, 'telo__dials': 3.4, 'telo__data': 2.6, 'telo__dash': 1.2, 'telo__leaves': 0.9, 'FWHEEL__disc': 1.3, 'FWHEEL__tire': 1.0, 'FWHEEL__hub': 1.1, 'ROADWHEEL__tires': 0.8, 'ROADWHEEL__drums': 0.8,
            'svetlo__lens': 1.3, 'svetlo03__lens': 1.3, 'telo__belly': 0.3, 'telo__cabfloor': 0.7, 'telo__riser': 0.4, 'telo__firewall': 0.4, 'telo__bulkhead': 0.25, 'telo__floor': 0.75,
            'telo__radiator': 0.4, 'telo__shroud': 0.3, 'telo__houseR': 0.5, 'telo__houseL': 0.5, 'FWHEEL__drum': 0.35, 'Mesh11__apron': 0.3, 'Loft08__apron': 0.3, 'loft07__roll': 1.1,
            'telo__shelfR': 0.5, 'telo__shelfL': 0.5, 'Rectangle01__frames': 0.5, 'Rectangle08__frames': 0.5, 'Rectangle12__crates': 1.1, 'navijak__cable': 1.2,
            **{'Box10__' + q: 0.4 for q in 'frame engine gearbox shafts springs shackles exhaust battery'.split()}, **{'Box25__' + q: 0.45 for q in ('axle', 'drums')},
            **{'Box26__' + q: 0.45 for q in ('through', 'arms', 'coils')}, 'AXIS00__beam': 0.45, 'AXIS00__steering': 0.45, 'navijak__beds': 0.4}
OPENED = ('wing', 'bumper', 'blade', 'flap', 'nose', 'screen', 'leaf', 'leaves', 'roomR', 'roomL', 'cabR', 'cabL', 'hoodR', 'hoodL', 'house', 'apron', 'jambR', 'jambL', 'trayR', 'trayL', 'cabfloor', 'step',
          'sash', 'disc', 'discs')
FLAT = tuple('roomR roomL cabR cabL hoodR hoodL bonnet rear rearbeam nose screen leaf leaves plate cheek belly houseR houseL slats floor cabfloor step jambR jambL trayR trayL slide covers crates '
             'tankR tankL casting hanger arms disc discs dash header sill'.split())
LOST = tuple('lens slit small canrackR canrackL canstrapR canstrapL canR0 canR1 canL0 canL1 cangripR0 cangripR1 cangripL0 cangripL1 clipsR clipsL helveR helveL shaft grip blade pick flap roll lacing minesR minesL pinsR pinsL '
             'cushion cushions backs back guard foot reflector lamp crates radiatorfit apron stay edge knobs column levers pedals lever rope hook bearing beds clutch shafts springs shackles exhaust battery gearbox steering '
             'prop feet sash bulkhead staysR staysL sockets hooksR hooksL eyes strip lamp springs coils webs shroud radiator tankbandsR tankbandsL frames drum hub rim sill toeboard riser tunnel shelfR shelfL box'.split())

PLAINER = ('SPROCKET', 'IDLER', 'FWHEEL', 'ROADWHEEL', 'Rectangle17', 'Rectangle31', 'Box25', 'Box26', 'AXIS00', 'navijak', 'Loft06')      # what the wreck has from the farthest level at once: at most 8,000 vertices


def source_of(frame):
    m = re.match(r'WH([LR])0(\d)$', frame)
    if not m:
        return frame, np.eye(3), None if frame == 'SWHEEL' else 'vehicle'
    k, i = 1 if m.group(1) == 'R' else -1, int(m.group(2))
    z, y = (shape.FRONT_AXLE, shape.AXLE_Y) if i == 0 else (shape.AXLE[i][0], shape.AXLE[i][1] - shape.LOWER[i])
    return {0: 'FWHEEL', 1: 'SPROCKET', 6: 'IDLER'}.get(i, 'ROADWHEEL'), j.half_turn(0 if k > 0 else 180), (k * (shape.MID if i else shape.FRONT_X) * M, y * M, z * M)


j.source_of = source_of


def lugs(name):
    """The bars of the tread on both shoulders of a front tyre, eight points each: Sculta makes closed solids only."""
    V, F, UV = [], [], []
    count, half = 22, 0.0300
    for s in (1, -1):
        for i in range(count):
            a = 2 * math.pi * (i + (0.5 if s > 0 else 0)) / count
            u, v = np.array((math.cos(a), math.sin(a))), np.array((-math.sin(a), math.cos(a)))
            k = len(V)
            for q, (r, w, lean) in enumerate(((0.4300, 0.1075, 0.0), (0.4740, 0.0915, 0.005), (0.4760, 0.0060, 0.026), (0.4590, 0.0040, 0.026))):
                for e in (-1, 1):
                    z, y = u * r + v * (e * half * (1.10, 1.0, 0.85, 0.85)[q] + s * lean)
                    z, y = z * r / math.hypot(z, y), y * r / math.hypot(z, y)      # on the circle: the game takes the wheel's size from its highest corner
                    V.append((z, s * w, y))
                    UV.append((q * 0.075, e * half + s * lean))
            F += [(k, k + 1, k + 3, k + 2), (k + 2, k + 3, k + 5, k + 4), (k + 4, k + 5, k + 7, k + 6), (k, k + 2, k + 4, k + 6), (k + 1, k + 7, k + 5, k + 3)]
    return opel.solid_blocks(name, V, F, UV, 8)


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
        if piece.startswith(SOFT) or piece.startswith('cangrip'):
            j.ROUND.add(part)
        if piece in PLAIN or piece in SMALL or piece.startswith(('cangrip', 'caps', 'hooks', 'studs')):
            j.LAYOUTS[part] = small
        elif piece in OPENED or piece[:-1] in OPENED:
            opel.opened(o)
        if frame in j.MOVING:
            o.data.transform(Matrix.Translation((j.AWAY * (1 + j.MOVING.index(frame)), 0, 0)))
        o.data.transform(Matrix.Translation((0, j.AWAY * lv, 0)))
        out.append(o)
    return out


def against_a_wall(parts):
    """Takes away the backs of small things that lie on something: nobody sees them, and as front and back share their paint (`small`), their darkness would show in front."""
    gone = 0
    for lv in sorted({o['level'] for o in parts}):
        mine = [o for o in parts if o['level'] == lv]
        verts, faces = [], []
        for o in mine:
            n = len(verts)
            verts += [v.co.copy() for v in o.data.vertices]
            faces += [[n + i for i in p.vertices] for p in o.data.polygons]
        tree = BVHTree.FromPolygons(verts, faces)
        for o in mine:
            piece = o['part'].split('__')[1]
            if piece not in PLAIN and piece not in SMALL:
                continue
            reach = 0.045 if piece in ('backs', 'cushions', 'cushion') else 0.012
            out = set()                                  # (its middle and all of its corners have to be that near: a bar that ends in a socket stays)
            for p in o.data.polygons:
                at = [p.center] + [o.data.vertices[i].co.lerp(p.center, 0.06) for i in p.vertices]
                if all(tree.ray_cast(q + p.normal * 3e-4, p.normal, reach)[0] is not None for q in at):
                    out.add(p.index)
            if out and len(out) < len(o.data.polygons):
                bm = bmesh.new()
                bm.from_mesh(o.data)
                bm.faces.ensure_lookup_table()
                bmesh.ops.delete(bm, geom=[bm.faces[i] for i in sorted(out)], context='FACES')
                bm.to_mesh(o.data)
                bm.free()
                gone += len(out)
    print('  %d faces lay against something' % gone)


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
    name = 'cla_m3htl' if which == 'wreck' else 'la_m3ht' + SETS[which]
    px = j.finish(px, have, have, name, BRIGHT[which])
    b.save_bmp(px, os.path.join(a.out, 'Maps', name + '.bmp'))
    if a.maps and more == 1:
        surface(o, used, keep, os.path.join(a.out, 'Maps', name))


def track_maps(a, name, burnt_=False):
    keep = {}
    solid, keyed, full = tracks.textures(surf.par(paint.noise), dusty=0.55, burnt=burnt_, keep=keep)
    b.save_bmp(solid[::-1] / 255, os.path.join(a.out, 'Maps', name + 'k.bmp'))
    tracks.save_keyed(keyed, full, os.path.join(a.out, 'Maps', name + 'h.bmp'))
    if a.maps and not burnt_:                            # u goes along the way, v across: a metre is 1024 texels of the one, 350 mm are 446 of the other
        H = keep['relief']
        along, across = (np.roll(H, -1, 1) - np.roll(H, 1, 1)) / 2 / (1000 / H.shape[1]), (np.roll(H, -1, 0) - np.roll(H, 1, 0)) / 2 / (350 / (0.436 * H.shape[0]))
        n = np.stack((-along, -across, np.ones_like(H)), 2).clip(-1.2, 1.2)
        n = (n / np.linalg.norm(n, axis=2, keepdims=True))[::-1]
        surface_maps.save(os.path.join(a.out, 'Maps', name + 'k'), n[..., :2], np.repeat(0.05 + 0.5 * keep['gloss'][::-1, :, None], 3, 2), (0.18 + 0.9 * keep['gloss'])[::-1].clip(0, 1))


def group_of(o):
    frame, piece = o['part'].split('__')
    if frame in MECH or frame in j.MOVING[:4] or o['paint'] == 'Chassis':
        return 'mech'
    if frame in ROOM or frame == 'SWHEEL' or o['paint'] in ('Inside', 'Seat', 'Dial', 'Plate', 'Wood', 'Canvas', 'Black') or piece in ('floor', 'cabfloor', 'toeboard', 'levers', 'bezels', 'boxfit', 'ribsR', 'ribsL'):
        return 'room'
    return 'body'


def buckled(o):
    """What the fire leaves: thin sheet that has warped. The armour stays as it was."""
    frame, piece = o['part'].split('__')
    if not (frame in ('Mesh11', 'Loft08', 'loft07', 'Loft03', 'Mesh04') or piece in ('bonnet', 'flap') or frame.startswith('Rectangle') and frame not in ('Rectangle17', 'Rectangle31')):
        return
    side = j.AWAY * o['level']
    P = np.array([v.co for v in o.data.vertices]) - (0, side, 0)
    P += (np.stack([paint.noise(P, 2.4, 30 + i) - 0.5 for i in range(3)], 1) * 0.10 + np.stack([paint.noise(P, 8, 40 + i) - 0.5 for i in range(3)], 1) * 0.03) * (0.25 if piece == 'bonnet' else 1)
    if frame == 'Mesh04':                                # the windscreen's armour has come down at one end
        P[:, 2] -= 0.55 * (P[:, 0] - 0.43).clip(0) * (0.9 - P[:, 1])
    o.data.vertices.foreach_set('co', (P + (0, side, 0)).ravel())


def donor_of(a):
    donor = h.load(os.path.join(a.game, MODEL + '.4ds'))
    frames = donor['frames']
    world = vehicle_check.VehicleChecker.matrices(frames)
    names = {f['name']: i for i, f in enumerate(frames)}
    wheels = {1: {}, -1: {}}
    for i, f in enumerate(frames):
        old, new, name = world[i][1], None, f['name']
        m = re.match(r'(D?)WH([LR])0(\d)$', name)
        if m and int(m.group(3)):                        # (the front wheels stay)
            _, y, z = source_of(m.group(0).lstrip('D'))[2]
            n = int(m.group(3))
            k = 1 if m.group(2) == 'R' else -1
            if m.group(1):
                f['pos'] = tuple(float(q + v - w) for q, v, w in zip(f['pos'], (k * shape.MID * M, shape.AXLE[n][1] * M, z), old))
            else:
                y_ = np.frombuffer(f['lods'][0]['vertices'], '<f4').reshape(-1, 8)[:, 1]
                r = float(np.ptp(y_)) / 2
                f['pos'] = (0.0, -shape.LOWER[n] * M, 0.0)
                f['scale'] = (float({1: shape.TEETH, 6: shape.IDLER}.get(n, shape.WHEEL) * M / r),) * 3
                assert abs(sum(f['rot'][:3])) < 1e-3, f['rot']
                wheels[k][n] = (z, shape.AXLE[n][1] * M, r)
            continue
        if m and not m.group(1):
            y_ = np.frombuffer(f['lods'][0]['vertices'], '<f4').reshape(-1, 8)[:, 1]
            wheels[1 if m.group(2) == 'R' else -1][0] = (old[2], old[1], float(np.ptp(y_)) / 2)
        if name in LAMPS:
            new = LAMPS[name]
        if name in INWARDS:
            new = (old[0] + INWARDS[name], old[1], old[2])
        if name in ACROSS:
            new, way = ACROSS[name]
            f['rot'] = (0.0, -way * math.sqrt(0.5), 0.0, math.sqrt(0.5))
        if new:
            above = np.array(world[f['parent'] - 1][0])
            f['pos'] = tuple(float(v) for v in (np.array(new) - world[f['parent'] - 1][1]) @ np.linalg.inv(above))
    # A whole axle is put at the right wheel and stretched to the left one as soon as the game runs (C_Vehicle::UpdateStruts). Placed so here, the mesh fits then too.
    world = vehicle_check.VehicleChecker.matrices(frames)
    left, right = world[names['WHL00']][1], world[names['WHR00']][1]
    f = frames[names['AXIS00']]
    assert '[' not in f['params']                        # (an offset would count too)
    f['pos'], f['scale'] = tuple(float(v) for v in right), (1.0, 1.0, math.dist(left, right))
    return donor, vehicle_check.VehicleChecker.matrices(frames), wheels


def filled(model, wheels):
    """A wheel's size in the game is the height of its mesh: a speck above and below gives it exactly the old one."""
    for f in model['frames']:
        m = re.match(r'WH([LR])0(\d)$', f['name'])
        if m:
            r = wheels[1 if m.group(1) == 'R' else -1][int(m.group(2))][2]
            l = f['lods'][0]
            V = np.frombuffer(l['vertices'], '<f4').reshape(-1, 8)
            assert np.abs(V[:, 1]).max() < r + 2e-4, (f['name'], V[:, 1].min(), V[:, 1].max(), r)
            for y, short in ((-r, V[:, 1].min() + r), (r, r - V[:, 1].max())):
                if short > 1e-5:
                    n = len(l['vertices']) // 32
                    l['vertices'] += np.array([(0, y, 0, 0, 1, 0, *V[0, 6:])] * 3, '<f4').tobytes()
                    l['groups'][0]['faces'] += np.array((n, n + 1, n + 2), '<u2').tobytes()


def holes_of(donor):
    return next(m for m in donor['materials'] if m['flags'] & 0x20000000 and m['diffuse_map'])


def by_name(places, donor):
    return {f['name']: q for f, q in zip(donor['frames'], places)}


def belts(wheels, side):
    """tracks.mesh, and the wreck's: [(vertices, triangles)] twice. The game notes the numbers of the vertices below the wheels once, in the living vehicle's track (vehicle_setup.cpp), and moves the same numbers
    in the wreck's. So those come first in the second part, then what else the wreck shows of it (one layer and the guides), and the wreck has the living track's vertices up to there."""
    solid, (V, F) = tracks.mesh(wheels, side)
    kept = tracks.LAYERS, tracks.RIBS
    tracks.LAYERS, tracks.RIBS = tracks.LAYERS[-1:], 0
    few, (W, G) = tracks.mesh(wheels, side)
    tracks.LAYERS, tracks.RIBS = kept
    assert np.array_equal(few[0], solid[0]) and np.array_equal(few[1], solid[1])
    number = {v.tobytes(): i for i, v in reversed(list(enumerate(V)))}
    shown = np.array([number[v.tobytes()] for v in W])       # (every one of them is the living track's)
    rank = np.full(len(V), 2)
    rank[shown] = 1
    for i, (z, y, _) in wheels[side].items():
        rank[(np.abs(V[:, 2] - z) < 0.0505) & (V[:, 1] < y)] = 0
    order = np.argsort(rank, kind='stable')
    new = np.argsort(order)
    V = V[order]
    return [solid, (V, new[F])], [solid, (V[:(rank < 2).sum()], new[shown][G])]


def put_tracks(model, world, wheels, solid, keyed, wreck=False):
    """build_tiger's, with these belts."""
    for f in model['frames']:
        if f['name'] in STRIPS:
            data, groups, n = b'', [], 0
            for (V, F), material in zip(belts(wheels, STRIPS[f['name']])[wreck], (solid, keyed)):
                v, q = j.packed(V, F + n, place=world[f['name']])
                assert len(v) == 32 * len(V)
                data += v
                n += len(V)
                groups.append({'faces': q, 'material': material})
            f['lods'] = [{'distance': 0.0, 'unk': 0, 'vertices': data, 'groups': groups}]


def assembled(a):
    donor, places, wheels = donor_of(a)
    n, plain = len(donor['materials']), opel.solid(donor)
    donor['materials'] += [b.textured(plain, 'la_m3ht%s.bmp' % s) for s in (*SETS.values(), 'k')]
    donor['materials'].append(dict(b.textured(holes_of(donor), 'la_m3hth.bmp'), flags=0x30048001))
    work = os.path.join(a.out, 'work')
    sets = [(np.load(os.path.join(work, s + '.npy'), allow_pickle=True)[0], n + 1 + i) for i, s in enumerate(SETS)]
    out = j.assembled(donor, sets, places, METRES, tuple(STRIPS), 1.0)
    put_tracks(out, by_name(places, donor), wheels, n + 5, n + 6)
    filled(out, wheels)
    out = h.without_unused_materials(out)
    print(MODEL)
    j.report(out)
    h.save(out, os.path.join(a.out, 'Models', MODEL + '.4ds'))
    shadow(a, out, by_name(places, donor))


def shadow(a, m, world):
    """What throws the shadow: the farthest level, each mesh under the name of the frame it follows, and a belt round the wheels."""
    parts = []
    for f in m['frames']:
        if f['name'] in STRIPS:
            P, _ = tracks.path()
            V, F = tracks.t.ribbon(P, *tracks.rows(P), tracks.X0, tracks.OUT, tracks.X1, tracks.OUT, 0, 1, (0, 1))
            if STRIPS[f['name']] < 0:
                V, F = V * (-1, 1, 1, -1, 1, 1, 1, 1), F[:, ::-1]
            v, q = j.packed(V, F, place=world[f['name']])
            parts.append(dict(f, lods=[{'vertices': v, 'groups': [{'faces': q}]}]))
        elif f.get('lods') and not f['name'].startswith('BILLBOARD'):
            full = [l for l in f['lods'] if len(l['vertices']) > 32 * 4]
            if full:
                parts.append(dict(f, lods=[full[-1]]))
    data = build_shadows.convert(dict(m, frames=parts))
    with open(os.path.join(a.out, 'Models', 's' + MODEL + '.6ds'), 'wb') as f:
        f.write(data)
    print('  shadow: %d parts, %d vertices, %d bytes' % (len(parts), sum(len(f['lods'][0]['vertices']) // 32 for f in parts), len(data)))


def wreck(a):
    donor, places, wheels = donor_of(a)
    n, plain = len(donor['materials']), opel.solid(donor)
    donor['materials'] += [b.textured(plain, 'cla_m3ht%s.bmp' % s) for s in 'lk']
    donor['materials'].append(dict(b.textured(holes_of(donor), 'cla_m3hth.bmp'), flags=0x30048001))
    mine = np.load(os.path.join(a.out, 'work', 'wreck.npy'), allow_pickle=True)[0]
    have = {k[0] for k in mine}
    gone = [f['name'] for f in donor['frames'] if f.get('lods') and source_of(f['name'])[0] not in have and f['name'] not in STRIPS and not f['name'].startswith('BILLBOARD')]
    m = j.assembled(donor, [(mine, n + 1)], places, (0, 24.0, 55.0, 0.0), tuple(STRIPS) + tuple(gone), 1.0)
    put_tracks(m, by_name(places, donor), wheels, n + 2, n + 3, True)
    filled(m, wheels)
    for f in m['frames']:
        if f['name'] in gone:
            f['lods'] = [j.tiny(n + 1)]
    m = h.without_unused_materials(j.meshes_only(m))
    print('c' + MODEL, 'gone:', gone)
    j.report(m)
    h.save(m, os.path.join(a.out, 'Models', 'c' + MODEL + '.4ds'))


def zones(a):
    """The game's own hit zones; the boxes round the three in the back go with their seats."""
    m = h.load(os.path.join(a.game, 'DM%s.4ds' % MODEL))
    world = vehicle_check.VehicleChecker.matrices(m['frames'])
    old = {'SEAT03': (-0.539, 1.406, -1.056), 'SEAT04': (0.627, 1.406, -1.056), 'SEAT05': (-0.539, 1.406, -2.525)}
    for i, f in enumerate(m['frames']):
        if f['name'] in INWARDS:
            above = world[f['parent'] - 1]
            f['pos'] = tuple(float(v) for v in (np.array(world[i][1]) + (INWARDS[f['name']], 0, 0) - above[1]) @ np.linalg.inv(np.array(above[0])))
        if f['name'] in ACROSS:
            to, way = ACROSS[f['name']]
            off = np.array(world[i][1]) - old[f['name']]          # (the box round a sitting man, turned with him)
            new = np.array(to) + (off[2] * way, off[1], -off[0] * way)
            above = world[f['parent'] - 1]
            f['pos'] = tuple(float(v) for v in (new - above[1]) @ np.linalg.inv(np.array(above[0])))
            f['rot'] = (0.0, -way * math.sqrt(0.5), 0.0, math.sqrt(0.5))
    h.save(m, os.path.join(a.out, 'Models', 'DM%s.4ds' % MODEL))


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--game', required=True)
    p.add_argument('--out', required=True)
    p.add_argument('--stage', default='body,room,mech,far,wreck,model')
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
    if 'mech' in a.stage:
        track_maps(a, 'la_m3ht')
        track_maps(a, 'cla_m3ht', True)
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
            near = which in ('body', 'room', 'mech')
            parts = [o for lv in ((0,) if near else (1, 2, 3) if which == 'far' else (2, 3)) for o in parts_of(a, lv, work, which)]
            if which == 'wreck':
                for o in [o for o in parts if o['part'].split('__')[1] in LOST]:
                    parts.remove(o)
                    bpy.data.objects.remove(o)
                for o in [o for o in parts if o['part'].split('__')[0] in PLAINER]:
                    if o['level'] == 2:
                        parts.remove(o)
                        bpy.data.objects.remove(o)
                        continue
                    o = o.copy()
                    o.data = o.data.copy()
                    bpy.context.scene.collection.objects.link(o)
                    o.data.transform(Matrix.Translation((0, -j.AWAY, 0)))
                    o['level'] = 2
                    parts.append(o)
                for o in parts:
                    buckled(o)
            against_a_wall(parts)
            parts = j.seen_only(parts)                  # (the other groups stay for the shade they throw)
            o, names = j.together([o for o in parts if not near or group_of(o) == which], which)
            t.FLAT = FLAT
            t.flat_normals(o, names)
            j.layout(o, 0.0022 if which == 'wreck' else 0.0016)
            kb.laid_out(a, o, names, which)
        textures(o, names, which, a, how)
    if 'model' in a.stage:
        assembled(a)
        wreck(a)
        zones(a)


if __name__ == '__main__':
    main()
