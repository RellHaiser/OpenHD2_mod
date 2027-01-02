"""Builds the Carro Armato M13/40, Italy's medium tank in Africa: a new vehicle on the frames of the game's Panzer III, and its wreck.

    SCULTA_EXE=.../sculta blender -b --factory-startup -P tools/build_m1340.py -- --game MODELS --out DIR [--tank desert] [--stage body,turret,mech,far,wreck,model]
                                                                                  [--draft] [--shape] [--repaint]

--game    the unpacked game's models: la_Panzer IIIAf and what belongs to it
--tank    desert (la_M13_40), the only one: sand over grey-green, as the armoured divisions Ariete and Littorio had it in 1941 and 1942
--out     gets Models/la_M13_40.4ds, cla_M13_40.4ds (wreck), DMla_M13_40.4ds (hit zones), sla_M13_40.6ds (shadow), la_M13_40_f01_00.5DS and _f02_00.5DS (shots), and
          Maps/la_m1340.bmp (hull), ..t.bmp (turret), ..m.bmp (wheels, small things), ..l.bmp (levels 1 to 3), ..k.bmp and ..h.bmp (the tracks), cla_m1340.bmp and cla_m1340k.bmp;
          _normal.dds for hull, turret, m and k, _specular.dds of half their size for the same
The other options are those of build_panzer3.py, which does the work: here are only this tank's names, the places of its frames and its hit zones.

It can take the place of a desert Panzer III in a mission: the crew sits alike, and it keeps that tank's 5 cm gun (item 51) and machine gun (48), whose shells and belts the mission gives it. It has eight
road wheels on each side, the Panzer III six: the frames DWHL08, DWHL09, DWHR08 and DWHR09 are new, the idler is number 9, and `place_vehicle.py --axles 10` gives the driving values for them.
The shape is in m1340_source.py, m1340_parts.py and m1340_tracks.py, the paint in m1340_paint.py. docs/Vehicle_Pipeline.md explains the steps.
"""
import copy
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np                  # noqa: E402

import build_panzer3 as e           # noqa: E402  (first: it sets up the tables of build_tiger and build_jeep)
import build_jeep as j              # noqa: E402
import build_tiger as t             # noqa: E402
import hd2_4ds as h                 # noqa: E402
import m1340_paint as colours       # noqa: E402
import m1340_parts as plan          # noqa: E402
import m1340_source as shape        # noqa: E402
import m1340_tracks as tracks       # noqa: E402
import vehicle_check                # noqa: E402
from build_panzer3j import dome, face_on, planes      # noqa: E402  (what else that file sets, this one sets anew)
from build_panzer4g import each, grown, moved         # noqa: E402

M = 1e-3
e.shape, e.plan, e.tracks, e.colours = shape, plan, tracks, colours
t.shape, t.tracks = shape, tracks
e.WRECK = 'cla_m1340'
e.TANKS = {'desert': ('la_M13_40', 'la_Panzer IIIAf', 'm1340', colours.SAND, '')}
if '--tank' not in sys.argv:
    sys.argv += ['--tank', 'desert']
e.SURFACE, j.SMALLER = True, 1
j.SURFACES = j.BODY, t.TURRET, j.MECH
ROLLERS = tuple(n for k in (1, -1) for n in plan.ROLLS[k])

t.FLAT = ('crew', 'tub', 'glacis', 'wings', 'engine', 'rear', 'lids', 'hatches', 'visor', 'visorplate', 'visorhood', 'door', 'doorframe', 'flange', 'apron', 'boxes', 'boxlids', 'flaps', 'sternplate', 'sternsides', 'strip',
          'plate', 'walls', 'leaves', 'bases', 'rockers', 'carriers', 'innercarriers', 'brackets', 'stepsheet', 'far', 'gridflat', 'gridframes', 'slats', 'jackfoot', 'hookplates', 'shovel')
# small enough to share their corners' normals: a third of the vertices
j.ROUND = tuple(each('telo', 'rivets armbolts visorbolts flangebolts hookbolts doorbolts lidbolts deckbolts rearbolts bogiebolts knobs') + each('vez', 'rivets') + each('Box19 Box04', 'bolts')
                + ['Cylinder05__hitchbolts', 'Box01__bolts', 'SPR__ringbolts', 'SPR__nut', 'IDL__bolts', 'Line04__plateposts'])
j.SHARP = 61                                             # bevels run softly into the big faces beside them; the plates in t.FLAT stay flat
j.LAYOUTS = {x: face_on for x in j.ROUND}
j.LAYOUTS.update({x: face_on for x in each('telo', 'hooks doorhinges doorhandle lidhinges toggles lidhandles idlerarms stirrups pots carrierpins pivots step toolhandles toolclamps pick slats gridframes leaves ports visorslit')
                  + each('Box01', 'flaphinges toggles') + each('Cylinder05', 'pin shackle bracket') + each('Krabice01 Krabice03', 'caselocks') + each('Mesh01 Mesh04', 'handles knuckles')
                  + ['vez__lift', 'vez__ports', 'Line04__jackstraps', 'Line04__jackfoot', 'Mesh03__straps', 'Mesh03__tail', 'Cylinder06__foot', 'Cylinder51__foot', 'Krabice02__sparehub']})
j.LAYOUTS.update({x: dome(1, True) for x in each('ROA', 'dish tyres inner') + each('SPR', 'hub disc ring drum rims') + each('IDL', 'hub rings disc')})
j.LAYOUTS.update({'%s__%s' % (n, x): dome(1) for n in ROLLERS for x in ('dish', 'tyres')})
j.LAYOUTS.update({x: dome(1) for x in ('telo__drives', 'telo__buffers')})
j.LAYOUTS.update({x: planes for x in each('telo', 'crew tub glacis wings engine rear lids hatches visor visorplate visorhood door doorframe flange sternplate sternsides rockers carriers innercarriers brackets arms cooler hookplates stepsheet '
                                          'gridflat nose') + each('Loft04 Loft05', 'apron guard') + each('Krabice01 Krabice03', 'boxes boxlids') + each('Box01', 'flaps strip') + each('Mesh01 Mesh04', 'leaves')
                  + each('Box19 Box04', 'bases') + ['vez__walls', 'poklop__bulge', 'Line04__plate']})
j.LAYOUTS.update({x: dome(0) for x in ['Cylinder06__lamp', 'Cylinder51__lamp', 'Cylinder06__lampglass', 'Cylinder51__lampglass', 'Celo_veze01__sleeve']})
j.LAYOUTS.update({x: dome(2) for x in ['telo__ring', 'vez__bowl', 'telo__corner', 'telo__mghood', 'telo__cap', 'telo__ridgelid', 'Box19__cones', 'Box04__cones', 'telo__aerialfoot'] + each('Krabice02', 'sparedish sparetyres spareinner sparefar spareface')})
e.SMALL = tuple('rivets armbolts visorbolts flangebolts hookbolts doorbolts lidbolts deckbolts rearbolts bogiebolts hitchbolts bolts hooks doorhinges doorhandle lidhinges toggles lidhandles idlerarms stirrups pots carrierpins pivots step '
                'caselocks flaphinges pin foot aerialfoot knobs cap slats gridframes buffers arm jackstraps jackfoot jack sparehub plateposts straps innercarriers rockers bracket leaves'.split())
e.LOST = tuple('lampglass foot lamp toolhandles shovel pick toolclamps aerialfoot jack jackfoot jackstraps plate step stepsheet sparehub'.split())
# the wreck within 8,000 vertices: near by the second far level, with these parts of the first one
e.CLOSE = {'ROA': ('tyres', 'inner', 'dish'), 'SPR': ('disc', 'hub'), 'IDL': ('rings', 'disc', 'hub')}
j.TEXELS = {**{x: 0.45 for x in each('telo', 'bogiebolts armbolts stirrups carrierpins innercarriers idlerarms deckbolts rearbolts hookbolts lidbolts doorbolts slats gridframes') + ['ROA__inner', 'SPR__drum', 'telo__ring', 'vez__ring']
               + each(' '.join(ROLLERS), 'tyres arm')},
            'telo__tub': 0.62, 'telo__drives': 0.7, 'telo__buffers': 0.5, 'telo__rivets': 0.5, 'telo__brackets': 0.5, 'telo__leaves': 0.5, 'telo__arms': 0.6, 'telo__rockers': 0.7, 'telo__carriers': 0.9, 'telo__pots': 0.5,
            'ROA__tyres': 0.7, 'ROA__dish': 1.2, 'SPR__ring': 0.5, 'SPR__hub': 1.1, 'SPR__disc': 1.0, 'SPR__rims': 0.9, 'IDL__rings': 0.8, 'IDL__disc': 0.9, 'vez__walls': 1.1, 'vez__bowl': 1.1, 'vez__rivets': 0.6, 'Celo_veze01__drum': 0.7,
            'BARREL02_00__tube': 0.9, 'Mesh03__muffler': 0.7, 'telo__sternsides': 0.5, 'Line04__plate': 1.6, 'telo__nose': 1.9, 'Loft04__apron': 0.6, 'Loft05__apron': 0.6}

# ---- the frames ------------------------------------------------------------------------------------------------
low = lambda y: (y - shape.DOWN) * M                                          # noqa: E731  (a height above the ground as the model has it)
TURN = (0.0, low(shape.DECK), shape.AXIS * M)                                 # where the turret turns
EYE = (shape.DRIVER * M, low(1392.0), 0.930)                                  # the driver's: he looks along the slit
HULL, OLD_HULL = (0.080, 2.250), (0.073, 2.726)                               # the middle and half the length of what stands in the way: this tank's, the game's Panzer III's
WIDE = 1.140 / 1.456                                                          # and how much narrower it is


def rebuilt(model):
    """Two axles more, and all places of this tank: wheels, seats' eyes, turret, guns, exhausts, the boxes that meet the world."""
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
    gx, gy, gz = (v * M for v in shape.GUN)
    gy = low(shape.GUN[1])
    end = shape.MUZZLE * M
    mx, my, mz = shape.MG[0] * M, low(shape.MG[1]), shape.MG[2] * M
    px, py, pz = plan.PIPE[0] * M, low(plan.PIPE[1]), plan.PIPE[2] * M
    eye = low(shape.ROOF) + 0.460                        # the commander's: so far over his hatch that the frame of his sight hides it
    want.update({
        'HORT01': (mx, my, mz), 'VERT01': (mx, my, mz), 'BARREL01_00': (mx, my, mz + 0.087), 'SHDUM0': (mx, my, mz + 0.540),
        'CAMERAFPVGun': (mx, my + 0.004, mz + 0.620), 'CAMERA3RD0': (mx, my + 0.004, mz + 0.620), 'VIEW01': (mx, my + 0.003, mz + 0.773),
        'CAMERAFPVDriver': EYE, 'VIEW00': (EYE[0], EYE[1] - 0.032, EYE[2] + 0.299),
        'HORT02': TURN, 'VERT02': (gx, gy, gz), 'Celo_veze01': (gx, gy, gz), 'BARREL02_00': (gx, gy, gz + 0.160), 'SHDUM': (gx, gy, end),
        'CAMERAFPVMain': (0.330, gy, 1.500), 'VIEW02': (0.330, gy - 0.001, 1.774),              # (not behind his real sight: the barrel cuts through the black mask there, which reaches 24 cm to each side)
        'CAMERAFPVSed3': (0.0, eye, -0.300), 'VIEW03': (0.0, eye - 0.078, -0.103),
        'EXHAUST00': (px, py, pz - 0.03), 'EXHAUST01': (-px, py, pz - 0.03), 'SMOKE_MOTOR': (0.0, low(1545), -1.15), 'AI00': (0.0, None, 2.45), 'AI01': (0.0, None, -2.35),
        'vez': TURN, 'BODYCOL01': (0.0, 1.880, 0.060), 'SPECCOLL01': (0.0, 1.910, 0.060),
        'BODYCOL02': (gx, gy, 1.560), **{'Dummy0%d' % n: (gx, gy, z) for n, z in ((4, 1.15), (3, 1.42), (2, 1.68), (1, end - 0.10))},
        'SPECCOLL02': (gx, gy, (1.00 + end) / 2), 'BODYCOLB00': (0.0, 0.960, HULL[0]), 'SPECCOLL00': (0.0, 0.640, HULL[0]), 'CENTRE': (0.0, 1.210, HULL[0]),
        **{'Dummy%02d' % n: (x * 0.66, 0.90, HULL[0] + z * HULL[1]) for n, x, z in ((9, 0, 0.74), (10, 1, 0.74), (11, -1, 0.74), (12, -1, 0.26), (13, 1, 0.26), (14, -1, -0.23), (15, 1, -0.23), (16, -1, -0.73), (17, 1, -0.73), (18, 0, -0.73))},
        **{'Dummy0%d' % n: (x * 0.40, 1.800, z) for n, x, z in ((7, -1, -0.35), (8, -1, 0.45), (5, 1, 0.45), (6, 1, -0.35))}})
    moved(model, want)
    long_ = HULL[1] / OLD_HULL[1]
    for f in frames:
        n = f['name']
        m = re.match(r'WH[LR](\d\d)$', n)
        if m and 0 < int(m.group(1)) < shape.LAST:       # (the game reads the mesh's size without this)
            f['scale'] = (shape.WHEEL / shape.READ,) * 3
        if n == 'BODYCOLB00':
            grown(f, WIDE, 0.83, long_)
        if n == 'SPECCOLL00':
            grown(f, WIDE, 0.80, long_)
        if n == 'CENTRE':
            grown(f, WIDE, 0.945, long_)
        if n == 'SPECCOLL01':
            grown(f, 0.90, 0.66, 0.83)
        if n == 'SPECCOLL02':
            grown(f, 1.0, 1.0, (end - 1.00) / 1.19)


def specks(model, world, old, put=t.specks):
    """The road wheels have the size the game shall read; only sprocket and idler keep that of the game's."""
    r = shape.WHEEL * M
    put(model, world, {n: q if int(n[3:]) in (0, shape.LAST) else (world[n][1][1] - r, world[n][1][1] + r) for n, q in old.items()})


t.specks = specks


def seen(model, places, clear=t.see_through, **how):
    """What stands before the driver's eye is the front plate with his visor: its bolts and the slit's floor hang in the air without this. What lies flat on the glacis turns to the eye only a little and stays."""
    i, at = next((i, q) for i, (f, q) in enumerate(zip(model['frames'], places)) if f['name'] == 'telo')
    points = np.array(list(vehicle_check.VehicleChecker.points(model['frames'][i], at)))
    gone = 0
    for g in model['frames'][i]['lods'][0]['groups']:    # (one by one: `see_through`'s rays go past the smallest)
        q = np.frombuffer(g['faces'], '<u2').reshape(-1, 3)
        a, b, c = points[q[:, 0]], points[q[:, 1]], points[q[:, 2]]
        n, middle = np.cross(b - a, c - a), (a + b + c) / 3
        n /= np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]
        away = middle - EYE
        small = np.maximum(np.linalg.norm(b - a, axis=1), np.linalg.norm(c - a, axis=1)) < 0.05          # (bolts stand square to a plate that leans)
        out = (np.abs(away[:, 0]) < 0.42) & (away[:, 1] > -0.12) & (away[:, 1] < 0.11) & (away[:, 2] > 0) & (away[:, 2] < 0.5) & ((n * away).sum(1) < 0) & (n[:, 2] < np.where(small, 0.4, 0.05))
        g['faces'], gone = q[~out].astype('<u2').tobytes(), gone + int(out.sum())
    print("  the driver's view: without %d faces" % gone)


# ---- what it stands -----------------------------------------------------------------------------------------------
# 30 mm before the hull and the turret and 42 at the mantlet, as the game's Panzer III; the sides have 25, not 30
HITS = {'D_ZONE08': 1350, 'D_ZONE10': 1350, 'D_ZONE02': 1000, 'D_ZONE05': 1000}
# the corners of both boxes, below and above: half the width, height in front and behind, Z in front and behind
HULL_BOX = ((0.96, 0.33, 0.35, 2.20, -2.04), (1.06, 1.52, 1.40, 1.86, -1.98))
TURRET_BOX = ((0.80, 1.630, 1.630, 0.93, -0.80), (0.60, 2.180, 2.180, 0.77, -0.60))


def zones(a):
    """The hit zones: the game's two boxes, their corners moved to this hull and to this turret. The explosions' boxes go 3 cm inside."""
    m = h.load(os.path.join(a.game, 'DM%s.4ds' % a.like))
    moved(m, {'HORT02': TURN, 'PARTICLE': (0.0, 1.20, -1.20)})
    places = vehicle_check.VehicleChecker.matrices(m['frames'])
    donor = vehicle_check.VehicleChecker.matrices(h.load(os.path.join(a.game, 'DM%s.4ds' % a.like))['frames'])
    for f, (axes, place), (_, before) in zip(m['frames'], places, donor):
        if not f['name'].startswith(('D_ZONE', 'EXPL')):
            continue
        axes, place = np.array(axes), np.array(place)
        turret = m['frames'][f['parent'] - 1]['name'] == 'HORT02'
        box, middle = (TURRET_BOX, (0.0, 1.72, 0.27)) if turret else (HULL_BOX, (0.0, 0.80, 0.10))
        inside = 0.03 if f['name'].startswith('EXPL') else 0.0
        for l in f['lods']:
            V = np.frombuffer(l['vertices'], '<f4').reshape(-1, 8).copy()
            Q = V[:, :3] @ axes + np.array(before)       # (where the game has them: that tells which corner it is)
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
    h.save(m, os.path.join(a.out, 'Models', 'DM%s.4ds' % a.model))


wreck = e.wreck


def wrecked(a, donor, *rest):
    """What only the near level has, or the fire takes, is not in the wreck. The mantlet is one with the turret there.
    Such a frame gets a speck for a mesh: without one it would keep the living tank's."""
    bare, whole = ('Cylinder51', 'Cylinder06', 'Line04', 'Celo_veze01'), j.assembled
    for f in donor['frames']:
        if f['name'] in bare:
            f['lods'] = []

    def assembled(donor, sets, *more):
        model = whole(donor, sets, *more)
        for f in model['frames']:
            if f['name'] in bare:
                f['lods'] = [j.tiny(sets[0][1])]
        return model
    j.assembled = assembled
    wreck(a, donor, *rest)
    j.assembled = whole


t.see_through = seen
e.rebuilt, e.zones, e.wreck = rebuilt, zones, wrecked

if __name__ == '__main__':
    e.main()
