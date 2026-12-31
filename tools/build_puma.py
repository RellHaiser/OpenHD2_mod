"""Builds the Sd.Kfz. 234/2 "Puma": new meshes and textures on the frames of the game's, and its wreck.

    SCULTA_EXE=.../sculta blender -b --factory-startup -P tools/build_puma.py -- --game MODELS --out DIR [--stage body,turret,mech,far,wreck,model] [--draft] [--shape] [--repaint]

--game    the unpacked game's models: la_puma and what belongs to it. Names, seats, gun and driving stay the game's
--out     gets Models/la_puma.4ds, cla_puma.4ds (wreck), DMla_puma.4ds (hit zones), sla_puma.6ds (shadow), la_puma_f02_00.5DS (shot), and
          Maps/la_puma.bmp (plates), ..t.bmp (turret and gun), ..m.bmp (wheels, stowage, small things), ..l.bmp (levels 1 to 3), cla_puma.bmp; the first three also with _normal.dds and _specular.dds
--stage   all but the last can run at the same time
--draft   textures of half the size; --shape: none; --repaint: only the textures again, on the last layout

The game's Puma is about 4 % too long and its gun half a metre too short; here everything has its real size. The box CENTRE stays: the driving values count the centre of mass from it, and the axles' middle stands
right under that. The shape is in puma_source.py and puma_parts.py, the paint in puma_paint.py. docs/Vehicle_Pipeline.md explains the steps.
"""
import argparse
import math
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy                          # noqa: E402
import numpy as np                  # noqa: E402
from mathutils import Matrix        # noqa: E402

import build_isu152 as isu          # noqa: E402  (first: it and what it takes set up the tables that are set anew below)
import build_jeep as j              # noqa: E402
import build_tiger as t             # noqa: E402
import hd2_4ds as h                 # noqa: E402
import hd2_5ds as h5                # noqa: E402
import own_shadow                   # noqa: E402
import paint                        # noqa: E402
import puma_paint as colours        # noqa: E402
import puma_parts as plan           # noqa: E402
import puma_source as shape         # noqa: E402
import vehicle_check                # noqa: E402
from build_panzer3j import dome, face_on, planes      # noqa: E402
from build_panzer4g import grown, moved               # noqa: E402

M = 1e-3
MODEL = 'la_puma'
METRES = (17.0, 38.0, 75.0, 0.0)                        # up to where each level is drawn
t.shape = shape
t.KEPT = ('VIEW00', 'VIEW01', 'VIEW02', 'VIEW03', 'Zamerovac01', 'ChamferBox03')
t.STRIPS = {}
j.MOVING = shape.WHEELS
j.SHARP = 50
isu.SIZES.update({j.BODY: 2048, t.TURRET: 2048, j.MECH: 2048, j.FAR: 2048, j.BURNT: 1024})
isu.BRIGHT.update({j.BODY: 0.200, t.TURRET: 0.200, j.MECH: 0.170, j.FAR: 0.185, j.BURNT: 0.085})
TURNING = ('Line01', 'dymak07', 'dymak08', 'Celo_veze01', 'BARREL02_00')      # what is on the second texture
GUN = ('Celo_veze01', 'BARREL02_00')
SIDES = {k: [d[1], d[-1]] for k, d in (('fender', plan.FENDER), ('bin', plan.BIN), ('silencer', plan.SILENCER), ('lamp', plan.LAMP), ('smoke', plan.SMOKE))}
VISORS = ['Box04', 'Box12', 'Box13', 'Box14', 'telo']


def each(frames, pieces):
    return ['%s__%s' % (f, p) for f in (frames.split() if isinstance(frames, str) else frames) for p in pieces.split()]


t.FLAT = ('body', 'engine', 'tub', 'floor', 'visor', 'hatch', 'hoods', 'intakes', 'flap', 'number', 'nosenumber', 'fender', 'guard', 'doors', 'box', 'lid', 'case', 'arms', 'locks', 'grilles', 'slats')
# small enough to share their corners' normals: a third of the vertices
j.ROUND = tuple(each('telo', 'welds hooks nosebolts eyes mirrorarm deckbolts rails flapbolts rearhooks rods hoodhandles') + each(VISORS, 'bolts hinge') + ['Mesh01__bolts', 'Box25__bolts', 'Celo_veze01__hooks']
                + each(SIDES['fender'], 'canhandles bolts lip hinges padlocks toolfit bottlegrip spadefit crowbar axehandle spadehandle boxlocks') + each(SIDES['bin'], 'latches') + each(SIDES['silencer'], 'bolts')
                + each(SIDES['lamp'], 'fit') + each(SIDES['smoke'], 'wire') + each('Line01', 'collarbolts roofbolts hooks welds aerial') + ['WHEEL__nuts', 'WHEEL__lugs', 'WHEEL__bars'])
j.LAYOUTS = {x: face_on for x in j.ROUND}
j.LAYOUTS.update({x: face_on for x in each('telo', 'hoodhinges stand flaphinges flapfit rearlamp lampglass lampfoot bearings shafts mirror slats springs caps') + each(VISORS, 'frame') + each('Mesh01', 'hinges fittings')
                  + each(SIDES['fender'], 'canhandles canribs cancap canseam pole locks wells straps bottlefit jackfit jack axe spade') + each(SIDES['silencer'], 'feet bands') + each(SIDES['bin'], 'ribs')
                  + each(SIDES['lamp'], 'hood glass foot') + each('Line01', 'scopes scopeglass hinges aerialfoot') + each(SIDES['smoke'], 'arms') + ['Box25__straps', 'ARM__arm']})
j.LAYOUTS.update({x: dome(1, True) for x in ('WHEEL__tire', 'WHEEL__rim', 'WHEEL__hub', 'WHEEL__drum')})
j.LAYOUTS.update({x: dome(0) for x in each(SIDES['lamp'], 'lamp cover')})
j.LAYOUTS.update({x: planes for x in each('telo', 'body engine tub floor hoods intakes grilles') + ['Line01__walls', 'Mesh01__hatch'] + each(SIDES['fender'], 'fender guard box lid doors') + each(SIDES['bin'], 'case lid')})
SMALL = tuple('welds hooks nosebolts eyes mirrorarm mirror bolts hinge hinges frame fittings hoodhinges hoodhandles deckbolts rails stand flaphinges flapfit flapbolts rearhooks lampfoot pivots bearings locks padlocks lip pole '
              'canhandles canribs cancap canseam slats caps spadefit toolfit boxlocks bottlefit bottlegrip bottle feet cowl straps tube lamp cover hood foot fit latches arm'.split())
LOST = tuple('straps wire aerial glass scopeglass lampglass spadehandle axehandle crowbar spade axe pole mirror mirrorarm rails bottlefit padlocks well'.split())
j.TEXELS = {**{x: 0.5 for x in each('telo', 'welds nosebolts deckbolts flapbolts hoodhandles eyes stand flapfit hooks') + each(VISORS, 'bolts') + each('Line01', 'welds roofbolts collarbolts hooks')
               + each(SIDES['fender'], 'bolts lip hinges spadefit toolfit bottlegrip padlocks wells') + each(SIDES['bin'], 'latches') + each(SIDES['silencer'], 'bolts')},
            **{x: 0.35 for x in each('telo', 'springs shafts rods well slats bearings pivots') + ['WHEEL__drum', 'ARM__arm', 'BARREL02_00__bore', 'Line01__ring', 'Line01__aerial'] + each(SIDES['smoke'], 'bores wire')
               + each(SIDES['silencer'], 'bore')},
            'telo__number': 2.6, 'telo__nosenumber': 2.6, 'telo__tub': 0.4, 'telo__engine': 0.9, 'telo__floor': 0.7, 'WHEEL__lugs': 0.55, 'WHEEL__tire': 1.0, 'WHEEL__rim': 1.0, 'WHEEL__hub': 1.2, 'WHEEL__nuts': 0.6, 'Line01__walls': 1.15, 'Celo_veze01__mask': 1.2}

# ---- the frames ------------------------------------------------------------------------------------------------
low = lambda y: (y - shape.DOWN) * M                                          # noqa: E731  (a height above the ground as the model has it)
at = lambda z: (z + shape.SHIFT) * M                                          # noqa: E731  (the same for the way along)
PIVOT = (0.0, low(shape.GUN[1]), at(shape.GUN[2]))
RING = (0.0, low(shape.ROOF) + 0.022, at(shape.AXIS))
GAME_RING = 1.622, 0.202
# the hit zones: the game's planes and where they are on this hull; the turret's go along with it
ACROSS = (0.0, 0.78, 0.90), (0.0, 0.72, 0.95)
TALL = (0.26, 0.78, 0.96, 1.385, 1.62), (low(shape.FLOOR), low(700), low(shape.CREASE), low(1516), low(shape.ROOF))
ALONG = (-3.47, -3.17, -2.71, -0.89, -0.76, 1.45, 1.57, 1.83, 2.60), tuple(at(z) for z in (-2880, -2699, -2350, -413, -305, 1848, 1983, 2330, 2875))
T_ACROSS = (0.0, 0.52, 0.88), (0.0, 0.43, 0.87)
T_TALL = (1.62, 2.13), (low(shape.FOOT), low(shape.RIM))
T_ALONG = (-0.96, -0.72, 0.71, 0.95), (-0.896, -0.670, 0.700, 0.880)


def source_of(frame):
    if re.match(r'WH[LR]\d', frame):
        return 'WHEEL', j.half_turn(180 if frame[2] == 'R' else 0), None
    if frame.startswith('AXIS'):
        return 'ARM', np.eye(3), None
    return frame, np.eye(3), 'vehicle'


j.source_of = source_of


def rebuilt(model):
    """All places of this vehicle: wheels and their arms, eyes, gun, exhausts, the boxes that meet the world."""
    want = {}
    for i in range(4):
        y, z = (shape.WHEEL - shape.DOWN + shape.DROP) * M, at(shape.AXLES[i])
        for side, k in (('L', -1), ('R', 1)):
            want['DWH%s%02d' % (side, i)] = want['WH%s%02d' % (side, i)] = (k * shape.MIDDLE * M, y, z)
            for tag, up in (('a', -0.065), ('b', 0.038)):
                want['AXIS%s%02d%s' % (side, i, tag)] = (k * 0.33, y + up, z)
    x, gun, z = PIVOT
    end, more = at(shape.MUZZLE), at(shape.MUZZLE) - 3.401                    # (so much further ahead than the game's reaches our barrel)
    sx = shape.SIGHT[0] * M - 0.025                                           # (as far beside the barrel as the game's, or the barrel fills a corner of the sight)
    vx, vy, vz = plan.VISOR[0] * M, low(plan.VISOR[1]), at(shape.front_z(plan.VISOR[1]))
    (cx, cz, _), top = plan.SCOPES[0], low(shape.RIM)
    want.update({
        'HORT02': RING, 'VERT02': PIVOT, 'Celo_veze01': PIVOT, 'BARREL02_00': (x, gun, 2.171 + more), 'SHDUM': (x, gun, end), 'BODYCOL02': (x, gun, 2.450 + more),
        **{n: (x, gun, v + more) for n, v in (('Dummy29', 2.220), ('Dummy30', 1.723), ('Dummy31', 2.694), ('Dummy20', 3.195))},
        'CAMERAFPVMain': (sx, gun - 0.005, z + 0.524), 'VIEW02': (sx, gun - 0.006, z + 0.799), 'Zamerovac01': (sx - 0.001, gun - 0.005, z + 0.750),
        'Box04': (vx, vy, vz), 'CAMERAFPVDriver': (vx, vy + 0.065, vz - 0.32), 'VIEW00': (vx, vy + 0.032, vz - 0.021), 'CAMERAFPVSpolu': (0.42, vy + 0.065, vz - 0.32), 'VIEW01': (0.42, vy + 0.032, vz - 0.021),      # (high enough to look over the glacis)
        'CAMERAFPVSed': (cx * M, top + 0.155, at(cz) + 0.100), 'VIEW03': (cx * M, top + 0.077, at(cz) + 0.296), 'ChamferBox03': (cx * M + 0.002, top + 0.078, at(cz) + 0.382),
        'Box12': (plan.REARVISOR[0] * M, low(plan.REARVISOR[1]), at(shape.step_z(plan.REARVISOR[1]))), 'Mesh01': (0.28, low(1450), at(2300)), 'Box25': (0.0, low(866), at(2966)),
        'EXHAUST00': (-plan.TIP[0] * M, low(plan.TIP[1]), at(plan.TIP[2]) - 0.02), 'EXHAUST01': (plan.TIP[0] * M, low(plan.TIP[1]), at(plan.TIP[2]) - 0.02),
        'SMOKE_MOTOR': (0.0, low(shape.deck_y(-2340)) + 0.05, at(-2340)), 'AI00': (0.0, 0.571, at(3014)), 'AI01': (0.0, 0.677, at(-2950)),
        'BODYCOLB00': (0.0, 0.873, at(0)), 'SPECCOLL00': (0.0, 0.873, at(0)), 'SPECCOLL01': (0.0, (low(shape.FOOT) + top) / 2, at(shape.AXIS - 15)), 'SPECCOLL02': (0.0, gun, (at(2088) + end) / 2)})
    for k in (1, -1):
        for n, y, z in ((plan.FENDER[k], 1067, 0), (plan.BIN[k], 1300, -1650), (plan.SILENCER[k], 1073, -2600), (plan.LAMP[k], plan.LAMPS[1], plan.LAMPS[2]), ({1: 'Box13', -1: 'Box14'}[k], *plan.SIDEVISOR), (plan.SMOKE[k], 2130, 1170)):
            want[n] = (k * 0.95 if n not in ('Box13', 'Box14') else k * 0.72, low(y), at(z))
    frames = model['frames']
    for f in frames:
        n = f['name']
        if n.startswith('AXIS'):                                              # (the game turns and stretches them; the game's own stand askew here)
            f['rot'] = (0.0, math.sqrt(0.5), 0.0, math.sqrt(0.5)) if n[4] == 'L' else (math.sqrt(0.5), 0.0, math.sqrt(0.5), 0.0)
        if n in ('BODYCOLB00', 'SPECCOLL00'):
            grown(f, 1.0, 1.0, 0.975)
        if n == 'SPECCOLL02':
            grown(f, 1.0, 1.0, (end - at(2088)) / 2 / 1.20)
        if f['parent'] and frames[f['parent'] - 1]['name'] == 'BODYCOLB00':
            grown(f, 1 / 0.975, 1.0, 1.0)
    moved(model, want)


def zones(a):
    """The hit zones: the game's boxes and what they stand, their corners moved to this hull's plates."""
    name = 'DM%s.4ds' % MODEL
    m = h.load(os.path.join(a.game, name))
    places = vehicle_check.VehicleChecker.matrices(m['frames'])
    moved(m, {'HORT02': RING, 'PARTICLE': (0.0, 1.05, at(-1900))})
    new = vehicle_check.VehicleChecker.matrices(m['frames'])
    for i, f in enumerate(m['frames']):
        if f['name'].startswith(('D_ZONE', 'EXPL')):
            (axes, place), (_, now) = places[i], new[i]
            axes, place, now = np.array(axes), np.array(place), np.array(now)
            turret = m['frames'][f['parent'] - 1]['name'] == 'HORT02'
            for l in f['lods']:
                V = np.frombuffer(l['vertices'], '<f4').reshape(-1, 8).copy()
                Q = V[:, :3] @ axes + place
                across, tall, along = (T_ACROSS, T_TALL, T_ALONG) if turret else (ACROSS, TALL, ALONG)
                Q[:, 0] = np.sign(Q[:, 0]) * np.interp(np.abs(Q[:, 0]), *across)
                Q[:, 1] = np.interp(Q[:, 1], *tall)
                Q[:, 2] = np.interp(Q[:, 2] - GAME_RING[1], *along) + RING[2] if turret else np.interp(Q[:, 2], *along)
                V[:, :3] = (Q - now) @ np.linalg.inv(axes)
                l['vertices'] = V.astype('<f4').tobytes()
    h.save(m, os.path.join(a.out, 'Models', name))


def shot(a, model):
    """The gun jumps back, out of nothing but its mantlet."""
    f = next(f for f in model['frames'] if f['name'] == 'BARREL02_00')
    (x, y, z), still, last = f['pos'], tuple(f['rot']), 20
    keys = {'rot': [(0, still), (last, still)], 'pos': [(k, (x, y, z - d)) for k, d in ((0, 0.0), (1, 0.24), (3, 0.27), (12, 0.04), (last, 0.0))]}
    with open(os.path.join(a.out, 'Models', MODEL + '_f02_00.5DS'), 'wb') as fp:
        fp.write(h5.build(last, [('BARREL02_00', keys)], h5.load(os.path.join(a.game, MODEL + '_f02_00.5DS'))['raw'][6:14]))


def beaten(o):
    """What the fire leaves: thin sheet that has warped, the gun hanging down. Armour stays as it was."""
    frame, piece = o['part'].split('__')
    side = j.AWAY * o['level']
    if frame in SIDES['fender'] + SIDES['bin'] + SIDES['silencer'] or frame == 'Box25':
        P = np.array([v.co for v in o.data.vertices])
        P[:, 1] -= side
        Q = P.copy()
        if piece in ('fender', 'guard', 'doors', 'locks'):                    # (along its length only: twisted, the lower skin would come through the upper one)
            Q[:, 1] = np.sign(P[:, 1]) * 1.2
            Q[:, 2] = 1.0
        P += (np.stack([paint.noise(Q, 2.4, 30 + i) - 0.5 for i in range(3)], 1) * 0.08 + np.stack([paint.noise(Q, 8, 40 + i) - 0.5 for i in range(3)], 1) * 0.025) * (0.3, 1.0, 1.0)
        P[:, 1] += side
        o.data.vertices.foreach_set('co', P.ravel())
    if frame in GUN:
        _, y, z = PIVOT
        o.data.transform(Matrix.Translation((z, side, y)) @ Matrix.Rotation(math.radians(6), 4, 'Y') @ Matrix.Translation((-z, -side, -y)))


NEARER = ('mask', 'tube', 'brake', 'visor', 'hatches')                        # what the wreck's near level has from the first far one


def wreck(a, donor, places, material, work):
    """Near by the second far level with a few parts of the first; beyond, the third."""
    def parts():
        left = []
        for o in [o for lv in (1, 2, 3) for o in t.parts_of(a, lv, work, 'w')]:
            frame, piece = o['part'].split('__')
            near = 1 if piece in NEARER and not (frame == 'Box25') else 2
            if piece in LOST or o['level'] == 1 != near or o['level'] == 2 != near:
                bpy.data.objects.remove(o)
                continue
            if o['level'] == 1:
                o.data.transform(Matrix.Translation((0, j.AWAY, 0)))
                o['level'] = 2
            left.append(o)
            beaten(o)
        return left
    arr = t.laid_out(a, work, j.BURNT, parts, 0.0022, colours.burnt)
    out = j.assembled(donor, [(arr, material)], places, (0, 0, 40.0, 0.0), t.KEPT, 1.0)
    out = j.meshes_only(h.without_unused_materials(out), t.KEPT)
    print('c' + MODEL)
    j.report(out)
    h.save(out, os.path.join(a.out, 'Models', 'c%s.4ds' % MODEL))


def bare_window(model, places):
    """Nothing hangs in the windows of the two men in front: the flap's faces towards them go, and those of the welds that look into the hull. (see_through() would take the hatch and the gun's underside too,
    which these men see rightly: their eyes are above the glacis.)"""
    at_ = {f['name']: q for f, q in zip(model['frames'], places)}
    out = np.array(plan.out_of(shape.FRONTPLATE)) if hasattr(plan, 'out_of') else np.array((0.0, 0.54, 0.84))
    for name, most in (('Box04', None), ('telo', 0.35)):
        f = next(f for f in model['frames'] if f['name'] == name)
        q = np.array(list(t.vehicle_check.VehicleChecker.points(f, at_[name])))
        gone = 0
        for g in f['lods'][0]['groups']:
            k = np.frombuffer(g['faces'], '<u2').reshape(-1, 3)
            n = np.cross(q[k[:, 1]] - q[k[:, 0]], q[k[:, 2]] - q[k[:, 0]])
            n /= np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]
            his = np.zeros(len(k), bool)
            for eye in ('CAMERAFPVDriver', 'CAMERAFPVSpolu'):
                e = np.array(at_[eye][1])
                P = q[k]
                here = (P[..., 2].min(1) > e[2]) & (P[..., 2].max(1) < e[2] + 0.42) & (np.abs(P[..., 0]).max(1) < 0.75) & (P[..., 1].min(1) > 1.30)
                his |= here & (((e - P[:, 0]) * n).sum(1) > 0) & (n[:, 2] < 0.25 if most is None else n @ out < most)
            gone += int(his.sum())
            g['faces'] = k[~his].astype('<u2').tobytes()
        print('  the front windows: without %d faces of %s' % (gone, name))


packing = isu.packing


def layout(o, margin):
    """The search for the margin takes minutes with so many pieces: those in one pass."""
    one = {t.TURRET: 0.25, j.BODY: 0.35, j.MECH: 0.30}.get(o.name)
    j.MARGIN = 'SCALED' if one else 'FRACTION'
    packing(o, margin * (one or 1.0))


j.layout, j.texture = layout, isu.textures


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--game', required=True)
    p.add_argument('--out', required=True)
    p.add_argument('--stage', default='body,turret,mech,far,wreck,model')
    p.add_argument('--draft', action='store_true')
    p.add_argument('--shape', action='store_true')
    p.add_argument('--repaint', action='store_true')
    a = p.parse_args(sys.argv[sys.argv.index('--') + 1:])
    a.stage, a.early = a.stage.split(','), ''
    if a.shape:
        j.layout = lambda o, margin: None
    a.jeep = j.Jeep(MODEL, 'puma', None, (), (), (), colours.LOOK, (None,) * 4)
    a.jeep.maps[t.TURRET], a.jeep.bright[t.TURRET] = 'la_pumat.bmp', None
    work = os.path.join(a.out, 'work')
    for d in (work, os.path.join(a.out, 'Models'), os.path.join(a.out, 'Maps')):
        os.makedirs(d, exist_ok=True)
    donor = h.load(os.path.join(a.game, MODEL + '.4ds'))
    rebuilt(donor)
    places = vehicle_check.VehicleChecker.matrices(donor['frames'])
    plain = next(m for m in donor['materials'] if m['flags'] == 0x840001)     # solid paint: the first one of the file is drawn as see-through
    n = len(donor['materials'])
    donor['materials'] += [j.b.textured(plain, a.jeep.maps[k]) for k in (j.BODY, t.TURRET, j.MECH, j.FAR, j.BURNT)]

    def which(o):
        frame, piece = o['part'].split('__')
        if frame in TURNING:
            return t.TURRET
        return j.BODY if o['paint'] in ('Paint', 'White') and frame not in j.MOVING and piece not in SMALL else j.MECH
    for tex in (j.BODY, t.TURRET, j.MECH):
        if tex in a.stage:
            t.laid_out(a, work, tex, lambda: [o for o in t.parts_of(a, 0, work, tex) if which(o) == tex], 0.0014, colours.painted)      # noqa: B023
    if 'far' in a.stage:
        t.laid_out(a, work, j.FAR, lambda: [o for lv in (1, 2, 3) for o in t.parts_of(a, lv, work, 'f')], 0.0022, colours.painted)
    if 'wreck' in a.stage:
        wreck(a, donor, places, n + 5, work)
    if 'model' in a.stage:
        sets = [(np.load(os.path.join(work, x + '.npy'), allow_pickle=True)[0], n + 1 + i) for i, x in enumerate((j.BODY, t.TURRET, j.MECH, j.FAR))]
        out = j.assembled(donor, sets, places, METRES, t.KEPT, 1.0)
        bare_window(out, places)
        out = h.without_unused_materials(out)
        print(MODEL)
        j.report(out)
        h.save(out, os.path.join(a.out, 'Models', MODEL + '.4ds'))
        own_shadow.write(out, os.path.join(a.out, 'Models', 's%s.6ds' % MODEL))
        zones(a)
        shot(a, out)


if __name__ == '__main__':
    main()
