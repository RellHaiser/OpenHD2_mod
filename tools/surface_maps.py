"""Normal and specular maps beside a texture, as OpenHD2 reads them (docs/Weapon_Pipeline.md, "Normal and specular maps").

    python tools/surface_maps.py FILE.dds ...            what is in such files, and what the game would refuse

For the build scripts (numpy; build_mg34.py has them in its `painted` and `save_maps`):
    bend(o, normals)            a Blender mesh and the directions baked on its layout -> the bend the shader adds, x and y
    save(path, bend, colour, gloss)     PATH_normal.dds (BC5) and PATH_specular.dds (BC3), with all their smaller copies
    read(path)                  such a file's levels, as arrays

Arrays have row 0 at the bottom, as Blender's pictures; the files have it at the top.
"""
import math
import struct
import sys

try:
    import numpy as np
except ImportError:      # `refused` and `about` do without: weapon_check.py needs no more
    np = None

STEEPEST = 0.92          # the most a normal is bent: beyond, the texel shows the side of a hole that the model does not have


# ---- directions --------------------------------------------------------------------------------------------

def frames(o, size):
    """For each texel of `o`'s layout: the model's own normal there, and the directions in which u and the file's v (down in the
    picture) grow, as the shader finds them (ls3df's fixed_function.hlsl, MappedNormal), and how many times the texture goes into a
    metre along each. Texels up to two beside a triangle have the nearest place on it."""
    me = o.data
    me.calc_loop_triangles()
    if hasattr(me, 'calc_normals_split'):
        me.calc_normals_split()
    uv = np.array([l.uv[:] for l in me.uv_layers.active.data])
    normals = np.array([n.vector[:] for n in me.corner_normals])
    co = np.array([v.co[:] for v in me.vertices])
    out = np.zeros((size, size, 9), 'f4')
    scale = np.zeros((size, size, 2), 'f4')
    tris = [(list(t.loops), list(t.vertices)) for t in me.loop_triangles]
    for inside in (False, True):                         # the texels beside the triangles first, those in them over that
        for loops, corners in tris:
            t = uv[loops] * size
            a, b, c = t
            d = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
            if abs(d) < 1e-9:
                continue
            reach = 0 if inside else 2
            lo = np.clip(np.floor(t.min(0) - reach).astype(int), 0, size - 1)
            hi = np.clip(np.ceil(t.max(0) + reach).astype(int), 0, size - 1)
            x, y = np.meshgrid(np.arange(lo[0], hi[0] + 1) + .5, np.arange(lo[1], hi[1] + 1) + .5)
            w = []
            for p, q in ((b, c), (c, a), (a, b)):        # twice the area across from each corner, as a share
                w.append(((q[0] - p[0]) * (y - p[1]) - (q[1] - p[1]) * (x - p[0])) / d)
            w = np.stack(w, -1)
            if inside:
                hit = (w >= 0).all(-1)
            else:                                        # in texels from each edge
                away = [abs(d) / max(math.dist(p, q), 1e-6) for p, q in ((b, c), (c, a), (a, b))]
                hit = (w * away >= -reach).all(-1)
            if not hit.any():
                continue
            w = np.clip(w[hit], 0, 1)
            w /= w.sum(1, keepdims=True)
            n = w @ normals[loops]
            n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
            p = co[corners]
            e1, e2 = p[1] - p[0], p[2] - p[0]
            # Along the surface: what grows with u and v between the corners. (The file's v is 1 - Blender's.)
            across2, across1 = np.cross(e2, n), np.cross(n, e1)
            det = across2 @ e1
            det = np.where(np.abs(det) < 1e-16, 1e-16, det)[:, None]
            (u1, v1), (u2, v2) = (b - a) / size, (c - a) / size
            along_u = (across2 * u1 + across1 * u2) / det
            along_v = -(across2 * v1 + across1 * v2) / det
            long_u, long_v = np.linalg.norm(along_u, axis=1), np.linalg.norm(along_v, axis=1)
            longest = np.maximum(np.maximum(long_u, long_v), 1e-9)[:, None]
            rows, cols = np.nonzero(hit)
            rows, cols = rows + lo[1], cols + lo[0]
            out[rows, cols] = np.concatenate((n, along_u / longest, along_v / longest), 1)
            scale[rows, cols] = np.stack((long_u, long_v), 1)
    return out, scale


def bend(o, normals, height=None, known=None):
    """What the normal map holds so that the shader gets the directions `normals` (size x size x 3, in the mesh's space) from the
    model's own normals: x and y of size x size x 2. `height`: finer relief on top, in metres. `known`: what frames() gave for `o`."""
    size = normals.shape[0]
    f, scale = known or frames(o, size)
    n, u, v = f[..., :3], f[..., 3:6], f[..., 6:]
    want = normals / np.maximum(np.linalg.norm(normals, axis=2, keepdims=True), 1e-6)
    up = (want * n).sum(2)
    side = want - n * up[..., None]
    # side = u x + v y, both in the plane across n. They need not be square to each other.
    uu, vv, uv = (u * u).sum(2), (v * v).sum(2), (u * v).sum(2)
    su, sv = (side * u).sum(2), (side * v).sum(2)
    det = uu * vv - uv * uv
    good = det > 1e-3
    det = np.where(good, det, 1)
    x, y = np.where(good, (su * vv - sv * uv) / det, 0), np.where(good, (sv * uu - su * uv) / det, 0)
    up = np.maximum(up, 0.05)
    x, y = x / up, y / up                                # as slopes: relief can be added to those
    if height is not None:
        for ax, s, sign, slope in ((1, scale[..., 0], 1, x), (0, scale[..., 1], -1, y)):
            step = (np.roll(height, -1, ax) - np.roll(height, 1, ax)) / 2
            slope -= np.clip(step * size * s * sign, -0.6, 0.6)
    k = 1 / np.sqrt(1 + x * x + y * y)
    out = np.stack((x * k, y * k), -1)
    length = np.linalg.norm(out, axis=2, keepdims=True)
    return (out * np.minimum(1, STEEPEST / np.maximum(length, 1e-6))).astype('f4')


# ---- highlights --------------------------------------------------------------------------------------------

def gloss_of(rough):
    """The gloss (0 to 1) for a roughness."""
    return np.clip(-0.4 * np.log2(np.clip(rough, 0.16, 1)), 0, 1)


def shine(base, rough, steel, covered, m):
    """The specular map of texels that surf.metal painted: colour (0 to 1) and gloss (0 to 1). Dark, as the picture has a highlight of
    its own. `base`: the colour before that paint, `steel`: where it is metal, `covered`: the baked shade in gaps, `m`: metal's `keep`."""
    bare = np.clip((base.mean(1) - 85) / (150 - 85), 0, 1)
    bare = bare * bare * (3 - 2 * bare) * steel          # bright: bare steel or brass, the rest is blued
    light = np.where(steel, 0.32 + 0.24 * bare, 0.13)
    light = light * (0.80 + 0.40 * m['macro']) + 0.07 * m['rubbed']
    light += (0.62 - light) * 0.80 * m['worn']
    light += (0.45 - light) * 0.45 * m['scratched']
    light *= (1 - 0.55 * m['rusty']) * (1 - 0.65 * m['dirty']) * np.clip(covered, 0, 1) ** 0.8
    # Bare metal colours its highlight (brass), blued steel and paint do not.
    tint = base / np.maximum(base.max(1), 1)[:, None]
    tint = 1 + (tint - 1) * (0.75 * bare * (1 - m['worn']))[:, None]
    uneven = 0.5 * m['macro'] + 0.3 * m['brush'] + 0.2 * m['grit'] - 0.5
    r = rough + 0.22 * uneven * np.where(steel, 1, 0.5) + 0.20 * m['dirty'] + 0.15 * m['rusty'] - 0.10 * m['worn']
    return light[:, None] * tint, gloss_of(r)


def teller(shown):
    """For a gun's `paint`: tell(where, light, rough, deep) puts into paint.py's SHOWN how strong the highlight is there (0 to 1, or a
    colour), how rough the surface, and how many millimetres it lies deeper. It does nothing when `shown` is None."""
    def tell(where, light, rough, deep=0.0):
        if shown is None:
            return
        light = np.asarray(light, float)
        shown['light'][where] = np.clip(light if light.ndim == 2 else np.broadcast_to(light, int(where.sum()))[:, None], 0, 1)
        shown['gloss'][where] = gloss_of(rough)
        shown['height'][where] = np.asarray(deep) * -1e-3
    return tell


class Shown:
    """The usual materials of the guns of tools/guns, for their `paint` (surf.py): puts them into paint.py's SHOWN, or does nothing when that is None.
    `on` is a mask of all points, `ao` the shade for all of them; lengths are millimetres."""
    def __init__(self, shown):
        self.shown, self.tell = shown, teller(shown)
        self.kept = None if shown is None else {}        # the `keep` of surf.metal and surf.used_wood

    def deeper(self, on, mm):
        """On top of what is there already: a stamp, a groove."""
        if self.shown is not None:
            self.shown['height'][on] -= np.asarray(mm) * 1e-3

    def steel(self, on, base, rough, ao):
        """What surf.metal painted with keep=kept, all points or only those of `on`. `base` is the colour before it, brighter than 85 for steel that is not blued."""
        if self.shown is None:
            return
        only = lambda a: a[on] if len(a) == len(on) else a
        kept = {k: only(v) for k, v in self.kept.items()}
        base = only(base)
        self.shown['light'][on], self.shown['gloss'][on] = shine(base, np.broadcast_to(rough, len(on))[on], np.ones(len(base), bool), ao[on], kept)
        self.deeper(on, 0.03 * kept['scratched'])

    def rubbed(self, on, much, ao, light=0.46):
        """Blueing worn thin on top of `steel`: `much` 0 to 1, for the points of `on`."""
        if self.shown is not None:
            now = self.shown['light'][on]
            self.shown['light'][on] = now + np.maximum(light * ao[on, None] ** 0.8 - now, 0) * np.broadcast_to(much, len(now))[:, None]

    def lacquer(self, on, ao, chip=0.0, dirt=0.0, light=0.13, rough=0.46, bare=0.36, worn=1.0):
        """Paint on metal, instead of `steel` for the points of `on`: `chip` 0 to 1 where it is off down to the metal, which lies a little deeper, and `dirt`
        where something covers it. `worn`: how much of the worn edges that surf.metal painted there still shows."""
        if self.shown is not None:
            chip = np.maximum(chip, worn * self.kept['worn'][on])
            self.tell(on, (light * (1 - chip) + bare * chip) * (1 - 0.6 * np.asarray(dirt)) * ao[on] ** 0.8, rough - 0.04 * chip + 0.25 * np.asarray(dirt), 0.05 * chip)

    def dull(self, on, k):
        """Less highlight than what is there: soot, rust, the faces of the sights."""
        if self.shown is not None:
            self.shown['light'][on] *= np.broadcast_to(k, int(on.sum()))[:, None]

    def hole(self, c, on, colour, mm=0.0):
        """Paints a dark opening into the colours `c`, map or no map; nothing shines there."""
        c[on] = colour
        self.tell(on, 0.03, 0.75, mm)

    def bright(self, on, p, ao, noise, light=0.46, rough=0.36):
        """Bare steel or aluminium with lengthwise grain (surf.bare)."""
        if self.shown is not None:
            grain = noise(p[on] * (1, 1, 0.03), 2600, 3)
            self.tell(on, light * (0.82 + 0.32 * grain) * ao[on] ** 0.8, rough + 0.14 * (grain - 0.5))

    def brass(self, on, colour, p, ao, noise):
        """Cartridges: the highlight has their colour."""
        if self.shown is not None:
            tint = colour / np.maximum(colour.max(1), 1)[:, None]
            self.tell(on, tint * (0.52 * (0.75 + 0.4 * noise(p[on], 130, 3)) * ao[on] ** 0.8)[:, None], 0.36 + 0.16 * (noise(p[on], 210, 4) - 0.5))

    def wood(self, on, ao, cut=0.0):
        """Oiled wood, from what surf.used_wood kept for just these points: dull where it is dirty or worn through."""
        if self.shown is not None:
            k = self.kept
            self.tell(on, 0.14 * (0.75 + 0.5 * k['cloud']) * (1 - 0.45 * k['dirty']) * (1 - 0.5 * k['bare']) * ao[on] ** 0.8,
                      0.50 + 0.18 * (k['cloud'] - 0.5) + 0.14 * k['bare'] + 0.10 * k['dirty'], cut + 0.05 * k['scratched'] + 0.10 * k['dented'])


# ---- files -------------------------------------------------------------------------------------------------

def blocks(c):
    """height x width x channels -> 4 x 4 texels a row, the sides filled up to multiples of 4."""
    h, w = c.shape[:2]
    c = np.pad(c, ((0, -h % 4), (0, -w % 4), (0, 0)), 'edge')
    h, w = c.shape[:2]
    return c.reshape(h // 4, 4, w // 4, 4, -1).swapaxes(1, 2).reshape(-1, 16, c.shape[2])


def packed(numbers, bits):
    out = np.zeros(len(numbers), np.uint64)
    for k in range(16):
        out |= numbers[:, k].astype(np.uint64) << np.uint64(bits * k)
    return out


def bc4(b):
    """One channel (blocks x 16, 0 to 255): two ends and 3 bits a texel."""
    b = b.astype('f4')
    hi, lo = b.max(1), b.min(1)
    step = np.rint((hi[:, None] - b) / np.maximum(hi - lo, 1)[:, None] * 7).astype(np.uint8)      # 0: hi, 7: lo
    index = np.where(step == 0, 0, np.where(step == 7, 1, step + 1))
    index[hi == lo] = 0
    return hi.astype(np.uint64) | lo.astype(np.uint64) << np.uint64(8) | packed(index, 3) << np.uint64(16)


def bc1(b):
    """Three channels (blocks x 16 x 3): two colours of 16 bits on the line the block's colours lie along, and 2 bits a texel."""
    b = b.astype('f4')
    middle = b.mean(1, keepdims=True)
    q = b - middle
    spread = np.einsum('nki,nkj->nij', q, q)
    axis = np.ones((len(b), 3), 'f4')
    for _ in range(6):
        axis = np.einsum('nij,nj->ni', spread, axis) + 1e-6
        axis /= np.linalg.norm(axis, axis=1, keepdims=True)
    t = np.einsum('nki,ni->nk', q, axis)
    top = np.array([31, 63, 31])
    ends = [np.rint(np.clip(middle[:, 0] + axis * e[:, None], 0, 255) * top / 255).astype(np.uint32) for e in (t.max(1), t.min(1))]
    words = [e[:, 0] << 11 | e[:, 1] << 5 | e[:, 2] for e in ends]
    first, second = np.maximum(*words), np.minimum(*words)       # the larger first, or it would be the kind with a hole
    c0, c1 = (np.stack((w >> 11, w >> 5 & 63, w & 31), 1) * 255 / top for w in (first, second))
    palette = np.stack((c0, c1, (2 * c0 + c1) / 3, (c0 + 2 * c1) / 3), 1).astype('f4')
    index = ((b[:, :, None] - palette[:, None]) ** 2).sum(3).argmin(2)
    index[first == second] = 0
    return first.astype(np.uint64) | second.astype(np.uint64) << np.uint64(16) | packed(index, 2) << np.uint64(32)


def bytes_of(x):
    return np.clip(np.rint(x), 0, 255).astype(np.uint8)


def halved(a):
    h, w = a.shape[:2]
    return a.reshape(max(h // 2, 1), min(h, 2), max(w // 2, 1), min(w, 2), -1).mean((1, 3))


def write_dds(path, kind, levels):
    """`levels`: each one's blocks, two 64-bit words. The header is the old one: the game refuses `DX10` files."""
    height, width, first = levels[0][0], levels[0][1], levels[0][2]
    header = struct.pack('<7I44x', 124, 0xA1007, height, width, first.nbytes, 0, len(levels))
    header += struct.pack('<2I4s5I', 32, 4, kind, 0, 0, 0, 0, 0) + struct.pack('<5I', 0x401008, 0, 0, 0, 0)
    with open(path, 'wb') as f:
        f.write(b'DDS ' + header)
        for _, _, data in levels:
            f.write(data.tobytes())


def save(path, bent, colour, gloss, smaller=0):
    """PATH_normal.dds and PATH_specular.dds. `bent`: x and y, or None for a texture that gets no normal map; `colour`: 0 to 1, three
    channels; `gloss`: 0 to 1. Where a smaller copy's texel takes in normals that point apart, its highlight is broader and as much
    weaker: far bumps would glitter otherwise. `smaller`: how many times the specular map is half as large as the arrays."""
    assert all(k & (k - 1) == 0 for k in gloss.shape)
    bent = np.zeros((*gloss.shape, 2), 'f4') if bent is None else bent
    has_normal = bent.any()
    n = np.concatenate((bent, np.sqrt(np.clip(1 - (bent * bent).sum(2, keepdims=True), 0, 1))), 2)[::-1]
    c, g = colour[::-1], gloss[::-1, :, None]
    normals, speculars = [], []
    while True:
        h, w = g.shape[:2]
        length = np.linalg.norm(n, axis=2, keepdims=True)
        flat = blocks(bytes_of((n[..., :2] / np.maximum(length, 1e-6) + 1) * 127.5))
        normals.append((h, w, np.stack((bc4(flat[..., 0]), bc4(flat[..., 1])), 1)))
        power = 2.0 ** (1 + 10 * g)
        keep = np.clip(length, 0.05, 1)
        broad = keep * power / (keep + power * (1 - keep))
        level = np.concatenate((c * np.sqrt((1 + broad) / (1 + power)), np.clip((np.log2(np.maximum(broad, 1e-3)) - 1) / 10, 0, 1)), 2)
        b = blocks(bytes_of(level * 255))
        speculars.append((h, w, np.stack((bc4(b[..., 3]), bc1(b[..., :3])), 1)))
        if h == w == 1:
            break
        n, c, g = halved(n), halved(c), halved(g)
    if has_normal:
        write_dds(path + '_normal.dds', b'ATI2', normals)
    write_dds(path + '_specular.dds', b'DXT5', speculars[smaller:])


def refused(data):
    """Why the game would not take the file (its rules: ls3df/src/igraph/dds_file.cpp), or None."""
    if len(data) < 128 or data[:4] != b'DDS ':
        return 'no .dds file'
    height, width, _, _, levels = struct.unpack_from('<5I', data, 12)
    kind = data[84:88]
    if kind == b'DX10':
        return 'a DX10 header: save it as DX9 (texconv: -dx9)'
    if kind not in (b'ATI2', b'BC5U', b'DXT1', b'DXT3', b'DXT5') and kind != bytes(4):
        return 'pixels of the kind %r' % kind
    if kind != bytes(4):
        if width % 4 or height % 4:
            return '%d x %d: not multiples of 4' % (width, height)
        need = sum(max((width >> k) + 3, 4) // 4 * (max((height >> k) + 3, 4) // 4) * (8 if kind == b'DXT1' else 16) for k in range(max(levels, 1)))
        if len(data) - 128 < need:
            return 'cut short'
    return None


def about(data):
    """Width, height, levels, the pixels' kind."""
    height, width, _, _, levels = struct.unpack_from('<5I', data, 12)
    return width, height, max(levels, 1), data[84:88].decode('latin-1').strip('\0') or '32 bits'


def read(path):
    """The levels of a file that `save` wrote, 0 to 255, row 0 at the top."""
    with open(path, 'rb') as f:
        data = f.read()
    width, height, levels, kind = about(data)
    assert kind in ('ATI2', 'DXT5'), kind
    at, out = 128, []

    def one(words):
        hi, lo = (words & np.uint64(255)).astype(float), (words >> np.uint64(8) & np.uint64(255)).astype(float)
        steps = [np.where(hi > lo, ((8 - i) * hi + (i - 1) * lo) / 7, ((6 - i) * hi + (i - 1) * lo) / 5) for i in range(2, 8)]
        steps[4], steps[5] = np.where(hi > lo, steps[4], 0), np.where(hi > lo, steps[5], 255)
        palette = np.stack([hi, lo] + steps, 1)
        index = np.stack([(words >> np.uint64(16 + 3 * k) & np.uint64(7)).astype(int) for k in range(16)], 1)
        return np.take_along_axis(palette, index, 1)

    def three(words):
        ends = [words >> np.uint64(s) & np.uint64(0xffff) for s in (0, 16)]
        c0, c1 = (np.stack(((w >> np.uint64(11)) * 255.0 / 31, (w >> np.uint64(5) & np.uint64(63)) * 255.0 / 63,
                            (w & np.uint64(31)) * 255.0 / 31), 1) for w in ends)
        palette = np.stack((c0, c1, (2 * c0 + c1) / 3, (c0 + 2 * c1) / 3), 1)
        index = np.stack([(words >> np.uint64(32 + 2 * k) & np.uint64(3)).astype(int) for k in range(16)], 1)
        return np.take_along_axis(palette, index[..., None], 1)

    for k in range(levels):
        w, h = max(width >> k, 1), max(height >> k, 1)
        bw, bh = (w + 3) // 4, (h + 3) // 4
        words = np.frombuffer(data, np.uint64, bw * bh * 2, at).reshape(-1, 2)
        at += words.nbytes
        b = np.stack((one(words[:, 0]), one(words[:, 1])), -1) if kind == 'ATI2' else \
            np.concatenate((three(words[:, 1]), one(words[:, 0])[..., None]), -1)
        out.append(b.reshape(bh, bw, 4, 4, -1).swapaxes(1, 2).reshape(bh * 4, bw * 4, -1)[:h, :w])
    return out


def main():
    bad = 0
    for path in sys.argv[1:]:
        with open(path, 'rb') as f:
            data = f.read()
        why = refused(data)
        bad += why is not None
        print('%s: %s' % (path, why or '%d x %d, %d levels, %s' % about(data)))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
