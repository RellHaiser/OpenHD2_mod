"""Puts our 2 cm Flak 38 (mods/Flak38, tools/build_flak38.py) on the bed of la_opelFAf, for build_opel.py.

The gun is the towed one's to the last screw, with its five levels: its frames below HORT00 become those below the lorry's HORT02, under the names that the
game looks for on a vehicle (BARREL02_00, VIEW02 ...). Its platform stands on the bed. What the stock gun had besides goes; its collision frames stay.
"""
import copy
import os

import numpy as np

import hd2_4ds as h
import hd2_5ds as h5
import vehicle_check

PLACE = np.array((0.016, 1.060, -1.198))                 # where the towed gun's origin stands on the lorry: the floor of the bed
GONE = ('Box02', 'Cylinder04', 'Cylinder05', 'Cylinder06', 'zamerovac', 'Loft23', 'FPV01', 'FPV', 'patrona', 'Cylinder03', 'Tube01', 'Cylinder09', 'Cylinder10', 'Cylinder21', 'Loft22')
# the towed gun's frames, under the names they have here
NAMES = {'Podstavec': 'Box02', 'HORT00': 'HORT02', 'Lafeta': 'Cylinder03', 'Prava': 'Tube01', 'VERT00': 'VERT02', 'Kolebka': 'Loft23', 'BARREL00_00': 'BARREL02_00',
         'VIEW00': 'VIEW02', 'cameraFPV': 'cameraFPVM', 'SEAT00': 'SEAT02'}
OWN_WORDS = ('HORT02', 'BARREL02_00', 'SEAT02')           # these keep the lorry's properties: how far it turns, the seat's name
GUN, SHOT = 'la_flak', 'la_opelFAf_f02_00.5DS'


def matrices(frames):
    return vehicle_check.VehicleChecker.matrices(frames)


def prepared(folder, donor, wreck=False):
    """The lorry's model with our gun; the gun's meshes are marked 'kept'."""
    gun = h.load(os.path.join(folder, GUN + '.4ds'))
    burnt = h.load(os.path.join(folder, 'c' + GUN + '.4ds')) if wreck else None
    old = donor['frames']
    world = matrices(old)
    names = [f['name'] for f in old]
    under = lambda i, top: i >= 0 and (names[i] == top or under(old[i]['parent'] - 1, top))      # noqa: E731
    below = {i for i in range(len(old)) if under(i, 'HORT02')}
    keep = [i for i in range(len(old)) if i not in below and names[i] not in GONE]
    out, number = [], {}
    for i in keep:
        f = copy.deepcopy(old[i])
        f['parent'] = number.get(f['parent'] - 1, 0)
        out.append(f)
        number[i] = len(out)
    body = number[names.index('BODY')]
    at = world[names.index('BODY')][1]
    first = len(donor['materials'])
    source = burnt or gun
    donor['materials'] += copy.deepcopy(source['materials'])
    mesh = {f['name']: f['lods'] for f in source['frames'] if f.get('lods')}
    place = {}
    for f in copy.deepcopy(gun['frames']):
        was, name = f['name'], NAMES.get(f['name'], f['name'])
        if wreck and was == 'VIEW00':                    # (nobody aims any more; its number stays taken)
            f['lods'] = [dict(l, groups=[dict(g, material=1) for g in l['groups']]) for l in f['lods']]
        f['name'] = name
        if f['parent'] == 0:
            f['pos'] = tuple(float(v) for v in np.array(f['pos']) + PLACE - at)
            f['parent'] = body
        else:
            f['parent'] = place[f['parent']]
        if name in OWN_WORDS:
            f['params'] = old[names.index(name)]['params']
        if name == 'VERT02':                             # at rest the barrel looks over the cab
            f['rot'] = old[names.index(name)]['rot']
        if f.get('lods'):
            f['lods'] = copy.deepcopy(mesh.get(was) or f['lods'])
            for l in f['lods']:
                for g in l['groups']:
                    g['material'] += first
            f['kept'] = True
        out.append(f)
        place[len(place) + 1] = len(out)
    # the stock gun's collision frames, about the new barrel and mount
    index = {f['name']: i + 1 for i, f in enumerate(out)}
    for top, parent, shift in (('BODYCOL04', 'BARREL02_00', (0, 0.030, 0)), ('SPECCOLL04', 'BARREL02_00', (0, 0.030, 0)), ('SPECCOLL03', 'HORT02', None)):
        i = names.index(top)
        f = copy.deepcopy(old[i])
        if shift is None:
            f['pos'] = tuple(float(v) for v in np.array(world[i][1]) - (PLACE + np.array(gun['frames'][1]['pos'])))
        else:
            f['pos'] = tuple(float(p + q + s) for p, q, s in zip(f['pos'], old[names.index('BARREL02_00')]['pos'], shift))
        f['parent'] = index[parent]
        out.append(f)
        up = len(out)
        for k in range(len(old)):
            if old[k]['parent'] - 1 == i:
                out.append(dict(copy.deepcopy(old[k]), parent=up))
    donor['frames'] = out
    return donor


def shot(folder, game, out):
    """The towed gun's shot under the names it has here."""
    anim = h5.load(os.path.join(folder, GUN + '_f00_00.5DS'))
    with open(os.path.join(out, SHOT), 'wb') as f:
        f.write(h5.rename(anim, NAMES))
