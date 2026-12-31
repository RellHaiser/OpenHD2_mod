"""Shows a finished .4ds with its textures, without and with its normal and specular maps, lit as OpenHD2's shader does it.

    python tools/surface_view.py MODEL.4ds OUT.bmp --maps DIR [DIR ...] [--from X,Y,Z --at X,Y,Z] [--fov 40] [--size 1000,560]
                                 [--sun X,Y,Z] [--ambient 0.22] [--strength 0.42] [--lamp X,Y,Z[,RANGE]] [--hide NAME,NAME ...]
                                 [--look both|off|on|normal|specular|gray|check] [--lod 0]

Everything is read from the files the game gets, nothing from the build. Needs numpy only, so Blender's Python will do.
--from, --at   the eye and what it looks at, in the model's space (+X right, +Y up, +Z forward, metres)
--sun          towards the sun; --lamp a lamp's place, with the distance at which it has half its strength
--look         both: without and with the maps, one below the other. gray: with them, on a plain gray instead of the texture.
               check: how the bent normal turns towards +Y: brighter is up, so that a groove or a bump the wrong way round shows
"""
import argparse
import math
import os
import struct
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hd2_4ds as h      # noqa: E402
import render4ds as r4   # noqa: E402
import surface_maps      # noqa: E402


def mesh(model, lod, hide):
    """Corners (triangles x 3 x 8: place, normal, u, v) in the model's space, and each triangle's material."""
    world, hidden, out, materials = r4.world_matrices(model), set(), [], []
    for i, f in enumerate(model['frames']):
        if f['name'].lower() in hide or f['parent'] - 1 in hidden:
            hidden.add(i)
            continue
        if f['type'] != h.FRAME_VISUAL or not f.get('lods'):
            continue
        level = f['lods'][min(lod, len(f['lods']) - 1)]
        if lod >= len(f['lods']) and f['lods'][-1]['distance']:
            continue
        v = np.frombuffer(level['vertices'], '<f4').reshape(-1, 8).astype(float)
        m = np.array(world[i])
        place = v[:, :3] @ m[:3, :3] + m[3, :3]
        turn = m[:3, :3] / np.maximum(np.linalg.norm(m[:3, :3], axis=1, keepdims=True), 1e-9)
        v = np.concatenate((place, v[:, 3:6] @ turn, v[:, 6:]), 1)
        for g in level['groups']:
            faces = np.frombuffer(g['faces'], '<u2').reshape(-1, 3)
            out.append(v[faces])
            materials.append(np.full(len(faces), g['material']))
    return np.concatenate(out), np.concatenate(materials)


def bmp(path):
    with open(path, 'rb') as f:
        d = f.read()
    start, = struct.unpack_from('<I', d, 10)
    w, height, _, bits = struct.unpack_from('<iiHH', d, 18)
    if bits == 8:
        colours = np.frombuffer(d, np.uint8, 1024, 14 + struct.unpack_from('<I', d, 14)[0]).reshape(256, 4)[:, 2::-1]
        px = colours[np.frombuffer(d, np.uint8, (w + 3) // 4 * 4 * abs(height), start).reshape(abs(height), -1)[:, :w]]
    else:
        row = (w * 3 + 3) // 4 * 4
        px = np.frombuffer(d, np.uint8, row * abs(height), start).reshape(abs(height), row)[:, :w * 3].reshape(abs(height), w, 3)[..., ::-1]
    px = (px[::-1] if height > 0 else px).astype('f4')
    levels = [px]
    while min(levels[-1].shape[:2]) > 1:
        levels.append(surface_maps.halved(levels[-1]))
    return levels


def sample(levels, uv, which):
    """Bilinear, from the level nearest to `which` for each point; 0 to 1."""
    out = np.zeros((len(uv), levels[0].shape[2]))
    which = np.clip(np.rint(which), 0, len(levels) - 1).astype(int)
    for k in np.unique(which):
        on, a = which == k, levels[k]
        height, w = a.shape[:2]
        x, y = uv[on, 0] * w - .5, uv[on, 1] * height - .5
        i, j = np.floor(x).astype(int), np.floor(y).astype(int)
        s, t = (x - i)[:, None], (y - j)[:, None]
        at = lambda p, q: a[q % height, p % w]
        out[on] = (at(i, j) * (1 - s) + at(i + 1, j) * s) * (1 - t) + (at(i, j + 1) * (1 - s) + at(i + 1, j + 1) * s) * t
    return out / 255


def solid(path):
    """Where a texture with a colour key (its palette's first) is not empty, or None."""
    with open(path, 'rb') as f:
        d = f.read()
    start, = struct.unpack_from('<I', d, 10)
    w, height, _, bits = struct.unpack_from('<iiHH', d, 18)
    if bits != 8:
        return None
    px = np.frombuffer(d, np.uint8, (w + 3) // 4 * 4 * abs(height), start).reshape(abs(height), -1)[:, :w]
    return (px[::-1] if height > 0 else px) != 0


def seen(tris, eye, axes, zoom, width, height, masks):
    """Which triangle each pixel shows (-1: none) and its share of each corner, by a depth buffer."""
    p = (tris[:, :, :3] - eye) @ axes.T
    number, depth = np.full((height, width), -1), np.full((height, width), 1e9)
    share = np.zeros((height, width, 3))
    ok = (p[:, :, 2] > 0.02).all(1)
    s = np.stack((p[..., 0] / np.maximum(p[..., 2], 1e-6) * zoom + width / 2, height / 2 - p[..., 1] / np.maximum(p[..., 2], 1e-6) * zoom), -1)
    lo = np.clip(np.floor(s.min(1)).astype(int), 0, None)
    hi = np.minimum(np.ceil(s.max(1)).astype(int), (width - 1, height - 1))
    area = (s[:, 1, 0] - s[:, 0, 0]) * (s[:, 2, 1] - s[:, 0, 1]) - (s[:, 2, 0] - s[:, 0, 0]) * (s[:, 1, 1] - s[:, 0, 1])
    for t in np.flatnonzero(ok & (lo <= hi).all(1) & (area > 1e-9)):        # (y grows downwards: what faces the eye is positive)
        a, b, c = s[t]
        x, y = np.meshgrid(np.arange(lo[t, 0], hi[t, 0] + 1) + .5, np.arange(lo[t, 1], hi[t, 1] + 1) + .5)
        w = np.stack([((n[0] - m[0]) * (y - m[1]) - (n[1] - m[1]) * (x - m[0])) / area[t] for m, n in ((b, c), (c, a), (a, b))], -1)
        w = w / p[t, :, 2]
        total = w.sum(-1)
        z = 1 / np.where(total == 0, 1, total)
        part = np.s_[lo[t, 1]:hi[t, 1] + 1, lo[t, 0]:hi[t, 0] + 1]
        hit = (w >= 0).all(-1) & (z < depth[part])
        if masks[t] is not None:
            u, v = np.moveaxis((w * z[..., None]) @ tris[t, :, 6:], -1, 0)
            hit &= masks[t][np.floor(v * masks[t].shape[0]).astype(int) % masks[t].shape[0], np.floor(u * masks[t].shape[1]).astype(int) % masks[t].shape[1]]
        if hit.any():
            depth[part][hit], number[part][hit], share[part][hit] = z[hit], t, (w * z[..., None])[hit]
    return number, share, s, area


def unit(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    vector = lambda s: np.array([float(x) for x in s.split(',')])
    ap.add_argument('model')
    ap.add_argument('out')
    ap.add_argument('--maps', nargs='+', required=True)
    ap.add_argument('--from', dest='eye', type=vector, default=vector('-1.2,0.5,0.4'))
    ap.add_argument('--at', type=vector, default=vector('0,0,0.3'))
    ap.add_argument('--fov', type=float, default=40)
    ap.add_argument('--size', type=vector, default=vector('1000,560'))
    ap.add_argument('--sun', type=vector, default=vector('-0.5,0.8,-0.3'))
    ap.add_argument('--lamp', type=vector)
    ap.add_argument('--ambient', type=float, default=0.22)
    ap.add_argument('--strength', type=float, default=0.42)
    ap.add_argument('--hide', nargs='+', default=[])
    ap.add_argument('--look', default='both')
    ap.add_argument('--lod', type=int, default=0)
    a = ap.parse_args()
    model = h.load(a.model)
    tris, material = mesh(model, a.lod, {n.lower() for n in a.hide})
    files = {f.lower(): os.path.join(d, f) for d in reversed(a.maps) for f in os.listdir(d)}
    flags = np.array([0] + [m['flags'] for m in model['materials']])[material]
    both = (flags & 0x10000000) != 0                     # drawn from behind too
    tris, material = np.concatenate((tris, tris[both][:, ::-1])), np.concatenate((material, material[both]))
    empty = {0: None}
    for k, m in enumerate(model['materials'], 1):
        name = (m['diffuse_map'] or '').lower()
        empty[k] = solid(files[name]) if m['flags'] & 0x20000000 and name in files else None
    ahead = unit(a.at - a.eye)
    right = unit(np.cross((0, 1, 0), ahead))
    axes = np.stack((right, np.cross(ahead, right), ahead))
    more = 2                                             # pixels each way for one of the picture
    width, height = (int(x) * more for x in a.size)
    number, share, screen, area = seen(tris, a.eye, axes, width / 2 / math.tan(math.radians(a.fov / 2)), width, height, [empty[k] for k in material])
    on = number >= 0
    t, w = number[on], share[on]
    corner = tris[t]
    place, n, uv = (np.einsum('ni,nij->nj', w, corner[..., k]) for k in (np.s_[:3], np.s_[3:6], np.s_[6:]))
    n = unit(n)
    e1, e2 = corner[:, 1] - corner[:, 0], corner[:, 2] - corner[:, 0]
    # The shader's MappedNormal, with the triangle's sides for the steps to the next pixels.
    across2, across1 = np.cross(e2[:, :3], n), np.cross(n, e1[:, :3])
    side = np.where((e1[:, :3] * across2).sum(1) < 0, -1, 1)[:, None]
    along_u, along_v = ((across2 * e1[:, k:k + 1] + across1 * e2[:, k:k + 1]) * side for k in (6, 7))
    longest = np.sqrt(np.maximum(np.maximum((along_u ** 2).sum(1), (along_v ** 2).sum(1)), 1e-30))[:, None]

    colour = np.full((len(t), 3), 0.25)
    bent, light, power = n.copy(), np.zeros((len(t), 3)), np.zeros(len(t))
    texels = np.abs(np.cross(e1[:, 6:], e2[:, 6:])) / np.maximum(area[t], 1e-9)      # of the texture's area, for a pixel
    for k in np.unique(material[t]):
        here = material[t] == k
        name = (model['materials'][k - 1]['diffuse_map'] or '').lower() if k else ''
        if name not in files:
            print('no texture', name)
            continue
        stem = os.path.splitext(name)[0]
        levels = bmp(files[name])
        which = lambda l: np.log2(np.maximum(texels[here] * l[0].shape[0] * l[0].shape[1], 1)) / 2
        colour[here] = sample(levels, uv[here], which(levels))
        if stem + '_normal.dds' in files:
            levels = surface_maps.read(files[stem + '_normal.dds'])
            b = sample(levels, uv[here], which(levels)) * 2 - 1
            up = np.sqrt(np.clip(1 - (b * b).sum(1), 0, 1))[:, None]
            bent[here] = unit((along_u[here] * b[:, :1] + along_v[here] * b[:, 1:]) / longest[here] + n[here] * up)
        if stem + '_specular.dds' in files:
            levels = surface_maps.read(files[stem + '_specular.dds'])
            s = sample(levels, uv[here], which(levels))
            light[here], power[here] = s[:, :3], 2 ** (1 + 10 * s[:, 3])

    lamps = [(unit(np.tile(a.sun, (len(t), 1))), np.full(len(t), a.strength))]
    if a.lamp is not None:
        d = a.lamp[:3] - place
        half = a.lamp[3] if len(a.lamp) > 3 else 1.0
        lamps.append((unit(d), a.strength / (1 + ((d * d).sum(1) / half ** 2))))
    toward_eye = unit(a.eye - place)

    def picture(normal, texture, shine):
        diffuse, gloss = np.full(len(t), a.ambient), np.zeros(len(t))
        for to, strength in lamps:
            nl = (normal * to).sum(1)
            diffuse += np.maximum(nl, 0) * strength
            gloss += np.where(nl > 0, np.maximum((normal * unit(to + toward_eye)).sum(1), 0) ** np.maximum(power, 1), 0) * strength
        c = np.clip(np.clip(diffuse, 0, 1)[:, None] * texture * 2 + (np.clip(light * gloss[:, None] * 2, 0, 1) if shine else 0), 0, 1)
        return c

    looks = {'off': lambda: picture(n, colour, False), 'on': lambda: picture(bent, colour, True),
             'normal': lambda: picture(bent, colour, False), 'specular': lambda: picture(n, colour, True),
             'gray': lambda: picture(bent, np.full_like(colour, 0.3), True),
             'check': lambda: np.repeat(np.clip(0.5 + 0.5 * bent[:, 1:2], 0, 1), 3, 1)}
    rows = []
    for look in ('off', 'on') if a.look == 'both' else a.look.split(','):
        px = np.full((height, width, 3), 0.62)
        px[on] = looks[look]()
        rows.append(px.reshape(height // more, more, width // more, more, 3).mean((1, 3)))
    px = np.concatenate(rows)
    high, wide = px.shape[:2]
    row = np.zeros((high, (wide * 3 + 3) // 4 * 4), np.uint8)
    row[:, :wide * 3] = (px[::-1, :, ::-1] * 255 + .5).astype(np.uint8).reshape(high, -1)
    with open(a.out, 'wb') as f:
        f.write(struct.pack('<2sIHHI', b'BM', 54 + row.size, 0, 0, 54) + struct.pack('<IiiHHIIiiII', 40, wide, high, 1, 24, 0, row.size, 2835, 2835, 0, 0))
        f.write(row.tobytes())
    print(a.out, '%d x %d, %d triangles' % (wide, high, len(tris)))


if __name__ == '__main__':
    main()
