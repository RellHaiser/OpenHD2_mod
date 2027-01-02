"""Gives a stationary gun back what its gunner does not see of it, because it is nearer than 0.1 m to his eye.

    python tools/near_piece.py MODEL.4ds [--seat N] [--shot FILE.5DS] [--late METRES] [--out FOLDER]

The game draws nothing nearer than 0.1 m to `cameraFPV`, so a receiver that runs under the eye ends in a cut in the lower part of the picture.
This takes what lies between FROM and TO metres ahead of the eye and moves each point along its own ray to a place beyond the cut (NEAR to FAR): from
the eye it looks as it did, and from anywhere else like a plate of several times the size. So it is a part of its own, `VIEWNN`, which the game shows
only to the gunner in first person. It hangs below `VERTNN`, not below the barrel, whose recoil would carry it behind the cut. The walls that
`closed_inside` (tools/build_mg34_lafette.py) put into the gun are taken out: they would stand before it.
Its materials are the gun's own, but drawn as see-through ones are, with nothing see-through in them: so the part is drawn after the ambient occlusion
(`[Render] AmbientOcclusion`), which would take it for a plate that stands on the gun and darken it in bands.
Between the cut and the part, a strip of the gun's own surface is seen. Where that surface rises ahead of the eye, as the MG 34's cover does, the
occlusion darkens it, and the strip is a dark band across the gun. So there the gun's upper faces are drawn late too, up to the top of the rise (--late,
metres ahead of the eye), where the occlusion ends by itself. On a flat cover, as the MG 42's, nothing is to be done.
In the shot (--shot) the gun comes back and the eye does not: there the part grows to the sides, so that it still meets the gun's surface.
"""
import argparse
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hd2_4ds as h  # noqa: E402
import hd2_5ds as h5  # noqa: E402

FROM, TO = 0.030, 0.118                      # what is taken, metres ahead of the eye
NEAR, FAR = 0.1025, 0.1045                   # and where it goes: before the gun's own surface, and before what the cut shows of its inside
SLICES = 14                                  # the distance changes along a face, and with it the texture: so the faces are sliced
INSIDE = 0.135                               # the receiver's inner sides begin there: nearer they would stand before the part
LATE_DOWN = 0.075                            # --late: how far down from the line of sight the gun's faces are drawn late
SIDE = 1.9                                   # only what can be in the picture: metres beside the line of sight for each metre ahead


def points_faces(level):
    points = np.frombuffer(level['vertices'], '<f4').reshape(-1, 8).astype(float)
    return points, [np.frombuffer(g['faces'], '<u2').reshape(-1, 3).astype(int) for g in level['groups']]


def without_walls(level):
    """`level` without the walls of `closed_inside`: its last points, which look straight back."""
    points, faces = points_faces(level)
    back = (points[:, 3:6] == (0.0, 0.0, -1.0)).all(1)
    last = len(points)
    while last and back[last - 1]:
        last -= 1
    walls = [(f >= last).all(1) for f in faces]
    mixed = [(f >= last).any(1) & ~w for f, w in zip(faces, walls)]
    if last == len(points) or any(m.any() for m in mixed):
        return level
    groups = [dict(g, faces=f[~w].astype('<u2').tobytes()) for g, f, w in zip(level['groups'], faces, walls)]
    return dict(level, vertices=points[:last].astype('<f4').tobytes(), groups=groups)


def cut(polygon, z, sign):
    """The part of a polygon (rows of points) beyond z (sign 1) or before it (-1)."""
    kept = []
    for p, q in zip(polygon, polygon[1:] + polygon[:1]):
        s, t = (p[2] - z) * sign, (q[2] - z) * sign
        if s >= 0:
            kept.append(p)
        if s * t < 0:
            kept.append(p + (q - p) * s / (s - t))
    return kept


def without_inside(level, eye):
    """`level` without what the cut shows of the receiver's inside, from behind the eye to INSIDE ahead of it."""
    points, faces = points_faces(level)
    points[:, :3] -= eye
    new, groups = [], []
    for group, f in zip(level['groups'], faces):
        corners = points[f]
        normal = corners[:, :, 3:6].mean(1)
        top = corners[:, :, 1].max(1)
        side = (np.abs(normal[:, 0]) > 0.9) & (normal[:, 0] * corners[:, :, 0].mean(1) < 0)
        ledge = (normal[:, 1] > 0.9) & (top < -0.060)                            # where the sides' sheets meet
        inner = (side | ledge) & (np.abs(corners[:, :, 0]).max(1) < 0.024) & (top > -0.080) & \
                (corners[:, :, 2].min(1) < INSIDE) & (corners[:, :, 2].max(1) > NEAR)
        made = []
        for face in corners[inner]:
            polygon = cut(list(face), INSIDE, 1)
            start = len(points) + len(new)
            new += polygon
            made += [(start, start + i, start + i + 1) for i in range(1, len(polygon) - 1)]
        groups.append(dict(group, faces=np.vstack([f[~inner], np.array(made, int).reshape(-1, 3)]).astype('<u2').tobytes()))
    points = np.vstack([points] + new)
    points[:, :3] += eye
    return dict(level, vertices=points.astype('<f4').tobytes(), groups=groups)


def near_level(level, eye):
    """What is near to the eye, moved beyond the cut, in the space of the eye: a level, or None."""
    points, faces = points_faces(level)
    points[:, :3] -= eye
    every = np.vstack(faces)
    corners = points[every]
    turned = np.cross(corners[:, 1, :3] - corners[:, 0, :3], corners[:, 2, :3] - corners[:, 0, :3])
    order = np.sign((turned * corners[:, :, 3:6].sum(1)).sum(1).sum())           # of a face's corners against its normal
    # 1 / (its new distance) = a + b / (the old one): so flat faces stay flat.
    b = (1 / NEAR - 1 / FAR) / (1 / FROM - 1 / TO)
    a = 1 / FAR - b / TO
    slices = np.geomspace(FROM, TO, SLICES + 1)
    new, groups = [], []
    for group, f in zip(level['groups'], faces):
        made = []
        for face in points[f]:
            z = face[:, 2]
            if z.max() <= FROM or z.min() >= TO:
                continue
            normal = np.cross(face[1, :3] - face[0, :3], face[2, :3] - face[0, :3]) * order
            if normal @ face[0, :3] >= 0:                                        # looks away from the eye
                continue
            for first, last in zip(slices, slices[1:]):
                polygon = cut(cut(list(face), first, 1), last, -1)
                if len(polygon) < 3 or min(abs(p[0]) / p[2] for p in polygon) > SIDE or min(-p[1] / p[2] for p in polygon) > SIDE:
                    continue
                start = len(new)
                for p in polygon:
                    p = p.copy()
                    p[:3] *= 1 / (a + b / p[2]) / p[2]
                    new.append(p)
                made += [(start, start + i, start + i + 1) for i in range(1, len(polygon) - 1)]
        if made:
            groups.append((group, made))
    if not new:
        return None
    new, same = np.unique(np.round(np.array(new), 7), axis=0, return_inverse=True)
    same = same.ravel()
    groups = [dict(g, faces=np.array([t for t in same[np.array(made)] if len(set(t)) == 3], '<u2').tobytes()) for g, made in groups]
    return dict(level, distance=0.0, vertices=new.astype('<f4').tobytes(), groups=groups)


def drawn_late(model, level):
    """Gives the level's groups copies of their materials that count as see-through: an opacity map, but without a name."""
    materials = model['materials']
    for group in level['groups']:
        own = materials[group['material'] - 1]
        late = dict(own, flags=own['flags'] | h.MTL_ALPHAMAP, alpha_map='')
        if late not in materials:
            materials.append(late)
        group['material'] = materials.index(late) + 1


def joined(model, level):
    """`level` with the faces drawn late back in their own group."""
    pictures = [(model['materials'][g['material'] - 1].get('diffuse_map') or '').upper() for g in level['groups']]
    first = level['groups'][0]
    same = [g for g, p in zip(level['groups'], pictures) if p == pictures[0]]
    rest = [g for g, p in zip(level['groups'], pictures) if p != pictures[0]]
    return dict(level, groups=[dict(first, faces=b''.join(g['faces'] for g in same))] + rest)


def with_late_faces(model, level, eye, to):
    """`level` with its upper faces from the eye to `to` metres ahead of it drawn late: in groups of their own."""
    points, faces = points_faces(level)
    points[:, :3] -= eye
    early, late = [], []
    for group, f in zip(level['groups'], faces):
        corners = points[f]
        near = (corners[:, :, 2].max(1) > 0) & (corners[:, :, 2].max(1) <= to) & (corners[:, :, 1].min(1) > -LATE_DOWN)
        early.append(dict(group, faces=f[~near].astype('<u2').tobytes()))
        if near.any():
            late.append(dict(group, faces=f[near].astype('<u2').tobytes()))
    drawn_late(model, {'groups': late})
    return dict(level, groups=early + late)


def add(model, seat=0, late=0.0):
    """Puts VIEWNN into the model (or renews it), takes the walls out, and has the gun's faces up to `late` metres ahead drawn late."""
    frames = model['frames']
    names = [f['name'].upper() for f in frames]
    view, vert, barrel = 'VIEW%02d' % seat, names.index('VERT%02d' % seat), names.index('BARREL%02d_00' % seat)
    if view in names:
        assert names.index(view) == len(names) - 1 and frames[-1]['parent'] == vert + 1, 'the model has a %s of its own' % view
        frames.pop()
    assert frames[barrel]['parent'] == vert + 1 and not any(frames[barrel]['pos']), 'the barrel has a place of its own'
    eye = next(f for f in frames if f['name'].upper().startswith('CAMERAFPV'))
    assert eye['parent'] in (barrel + 1, vert + 1)
    gun = frames[barrel]
    gun['lods'][0] = without_walls(joined(model, gun['lods'][0]))
    gun['lods'][0] = without_inside(gun['lods'][0], np.array(eye['pos']))
    level = near_level(gun['lods'][0], np.array(eye['pos']))
    assert level, 'nothing of the gun is that near to the eye'
    drawn_late(model, level)
    if late:
        gun['lods'][0] = with_late_faces(model, gun['lods'][0], np.array(eye['pos']), late)
    frames.append(dict(gun, name=view, parent=vert + 1, pos=tuple(eye['pos']), params='', lods=[level]))
    return len(level['vertices']) // 32


def follow(shot, model, seat=0):
    """The bytes of the shot with a track for VIEWNN: where it ends, `TO` ahead of the eye, it meets the gun that has come back."""
    view, barrel = 'VIEW%02d' % seat, 'BARREL%02d_00' % seat
    own = {o['name'].upper(): o['name'] for o in shot['objects']}
    rest = {f['name'].upper(): f['pos'] for f in model['frames']}
    objects = []
    for o in shot['objects']:
        if o['name'].upper() != view:
            objects.append((o['name'], {t: [(k, h5.key(shot, o['name'], t, k)) for k in frames] for t, (frames, _) in h5.tracks(shot, o).items()}))
    keys = dict(objects)[own[barrel]]['pos']
    size = []
    for k, pos in keys:
        back = pos[2] - rest[barrel][2]
        eye = h5.key(shot, own['CAMERAFPV'], 'pos', k)[2] - rest['CAMERAFPV'][2]
        assert abs(back + eye) < 1e-5, 'the eye moves in the shot'
        s = TO / (TO + back)
        size.append((k, (s, s, 1.0)))
    objects.append((next(f['name'] for f in model['frames'] if f['name'].upper() == view), {'scale': size}))
    return h5.build(shot['frames'], objects, shot['raw'][6:14])


def main():
    p = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    p.add_argument('model')
    p.add_argument('--seat', type=int, default=0)
    p.add_argument('--shot')
    p.add_argument('--late', type=float, default=0.0)
    p.add_argument('--out', help='another folder for the results')
    a = p.parse_args()
    model = h.load(a.model)
    print('%d vertices' % add(model, a.seat, a.late))
    def place(path):
        return os.path.join(a.out, os.path.basename(path)) if a.out else path

    h.save(model, place(a.model))
    if a.shot:
        data = follow(h5.load(a.shot), model, a.seat)
        with open(place(a.shot), 'wb') as f:
            f.write(data)


if __name__ == '__main__':
    main()
