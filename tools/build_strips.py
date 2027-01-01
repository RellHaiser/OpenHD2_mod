"""The strips that OpenHD2 slides through the Breda M37 and the Type 92 with the shots: a model file for each, with the bare strip, a round and, for the Breda,
an empty case, in three levels that share a texture. The game makes the places from them (OpenHD2_game, src/game/weapon_strip.h).

    blender -b --factory-startup -P tools/build_strips.py -- --gun breda37|type92 --glb source_models --game <unpacked Models> --out <folder> [--maps]
    python tools/build_strips.py mark <gun's model .4ds> ...

The first makes Models/strip_*.4ds and Maps/w_*strip*. The second gives finished gun models what tells the game of the strip (`mark`), as the guns' build scripts do:
the dummy STRIP00_00, where the strip's first round is while the strip is full, and the property "fixedbelt" on the old fixed strip, which the game hides then. The
original game knows neither and shows the fixed one, as before."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hd2_4ds as h              # noqa: E402


class Gun:
    """`frame`: the fixed strip. `places`: on the strip. `first`: the number that the source gives to the first one, and `taken`: a place to take the parts from,
    `gap`: those without their windows, as the gun hides them. `chamber`: the middle of the round in it, in the space of the gun's frame, metres."""

    def __init__(self, strip, texture, frame, pitch, places, first, taken, gap, chamber):
        self.strip, self.texture, self.frame, self.pitch, self.places = strip, texture, frame, pitch, places
        self.first, self.taken, self.gap, self.chamber = first, taken, gap, chamber


GUNS = {'breda37': Gun('strip_breda37', 'w_bredastrip.bmp', 'brpas', 0.015, 20, -6, 5, range(-2, 3), (0.0, 0.1381, -0.1735)),
        'type92': Gun('strip_type92', 'w_type92strip.bmp', 'mag3', 0.0127, 30, -8, 0, (), (0.0, -0.0228, -0.159))}


def mark(frames, gun):
    """Adds the strip's dummy to a gun's frames and marks the fixed one. They may have both already."""
    fixed = next(f for f in frames if f['name'] == gun.frame)
    fixed['params'] = 'fixedbelt'
    like = next(f for f in frames if f['name'].upper() == 'SHDUM00')
    new = dict(like, name='STRIP00_00', pos=gun.chamber, rot=(0.0, 0.0, 0.0, 1.0), params='strip=%s,pitch=%g' % (gun.strip, gun.pitch))
    at = next((i for i, f in enumerate(frames) if f['name'] == new['name']), None)
    if at is None:
        frames.append(new)
    else:
        frames[at] = new


def mark_files(paths):
    for path in paths:
        model = h.load(path)
        names = {f['name'] for f in model['frames']}
        mark(model['frames'], next(g for g in GUNS.values() if g.frame in names))
        h.save(model, path)
        print('%s: marked' % path)


def build():
    import bmesh
    import bpy
    import numpy as np
    from mathutils import Matrix

    which = sys.argv[sys.argv.index('--gun') + 1]
    del sys.argv[sys.argv.index('--gun'):sys.argv.index('--gun') + 2]
    import build_breda37 as w
    if which == 'type92':
        import build_type92      # noqa: F401 (sets w up for its own source and paint)
    import build_mg34 as b
    import build_mg34_lafette as l
    import build_pak40 as k

    a, gun, levels, size = w.options(), GUNS[which], 3, 1024
    size = a.size or size
    share = {'strip': (1.0, .45, .25), 'round': (1.8, .8, .45), 'case': (1.8, .8, .45)}      # of the texture: how large a level's parts are laid out

    def moved(o, x=0.0, y=0.0, z=0.0):
        o.data.transform(Matrix.Translation((x, y, z)))

    def part_between(o, low, high):
        """A copy of `o` from y = `low` to `high`, open where it is cut."""
        c = b.duplicate(o)
        m = bmesh.new()
        m.from_mesh(c.data)
        for y, up in ((low, -1), (high, 1)):
            bmesh.ops.bisect_plane(m, geom=m.verts[:] + m.edges[:] + m.faces[:], dist=1e-7, plane_co=(0, y, 0), plane_no=(0, up, 0), clear_outer=True)
        m.to_mesh(c.data)
        m.free()
        return c

    made, groups = [], []
    for level in range(levels):
        by = load(w, b, a, level, [o for _, o in made])
        P = gun.pitch

        plate = by['strip_plate']
        if level == 0 and gun.gap:
            lo, hi = (gun.gap[0] - .5) * P, (gun.gap[-1] + .5) * P
            pieces = [part_between(plate, -9, lo), part_between(plate, hi, 9)]
            for i in gun.gap:
                c = part_between(plate, (gun.taken - .5) * P, (gun.taken + .5) * P)
                moved(c, y=(i - gun.taken) * P)
                pieces.append(c)
        else:
            pieces = [b.duplicate(plate)]
        clip = by.get('clip_%d' % (gun.taken + 20))
        if clip is None and 'strip_clips' in by:                                 # all in one: those of one place
            clip = part_between(by['strip_clips'], (gun.first + .5 - .02) * P, (gun.first + 1.5 - .02) * P)
            moved(clip, y=(gun.taken - gun.first - 1) * P)
        if clip is not None:
            for i in range(gun.first, gun.first + gun.places):
                c = b.duplicate(clip)
                moved(c, y=(i - gun.taken) * P)
                pieces.append(c)
            if clip not in by.values():
                bpy.data.objects.remove(clip)
        strip = b.join(pieces, 'strip')
        x, z = gun.chamber[2], gun.chamber[1] + w_pin(which) / 1000              # the round's middle in the source
        moved(strip, -x, -gun.first * P, -z)
        new = [('strip', strip)]
        for name, sources in (('round', ('round_%d' % gun.taken, 'bullet_%d' % gun.taken)), ('case', ('case_%d' % 3,))):
            if all(s in by for s in sources):
                o = b.join([b.duplicate(by[s]) for s in sources], name)
                at = np.array([v.co for v in o.data.vertices])
                moved(o, -x, -(at[:, 1].min() + at[:, 1].max()) / 2, -z)
                new.append((name, o))
        for o in by.values():
            bpy.data.objects.remove(o)
        for name, o in new:
            k.weld(o)
            for slot in o.material_slots:
                kind = slot.material.name.split('.')[0].lstrip('=')
                slot.material = bpy.data.materials.get('=' + kind) or bpy.data.materials.new('=' + kind)
            b.shade(o, 40 if level < 2 else 55)
            o.data.attributes.new('group', 'INT', 'FACE').data.foreach_set('value', [len(groups)] * len(o.data.polygons))
            groups.append('%s_%d' % (name, level))
            made.append((share[name][level], o))

    # Laid out as large as its share, painted in its own size, each part too far from the others to shade them.
    counts = [len(o.data.vertices) for _, o in made]
    for n, (scale, o) in enumerate(made):
        o.data.transform(Matrix.Scale(scale, 4))
        moved(o, y=3.0 * n)
    page = b.join([o for _, o in made], 'page0')
    page['groups'], page['texture'] = ' '.join(groups), gun.texture
    for shape in ('CONCAVE', 'CONVEX'):
        k.lay_out(page, 0.003, shape)
        shared = w.overlaps(page)
        print('  %s: %d texels shared' % (shape, shared), flush=True)
        if shared < 20:
            break
    first = 0
    for n, ((scale, _), count) in enumerate(zip(made, counts)):
        for v in page.data.vertices[first:first + count]:
            v.co = ((v.co.x) / scale, (v.co.y - 3.0 * n) / scale + 3.0 * n, v.co.z / scale)
        first += count
    page.data.update()
    b.shade(page, 40)
    path, own = os.path.join(a.out, 'Maps', gun.texture), [s.material for s in page.material_slots]
    b.save_bmp(w.paint.bake([page], size), path)
    if a.maps:
        for s, n in zip(page.material_slots, own):
            s.material = n
        k.surface(page, size, path[:-4], relief=True, rounded=w.paint.ROUNDED)

    whole = k.Level.__new__(k.Level)
    whole.groups = {}
    whole.read(page)
    rig = h.load(os.path.join(a.game, 'w_1919Crouch.4ds'))
    donor = next(m for m in rig['materials'] if m['diffuse_map'].upper() == 'W_1919FPV.BMP')
    like = next(f for f in rig['frames'] if f['name'] == 'BARREL00_00')
    rig['materials'] = [b.textured(donor, gun.texture)]
    rig['frames'] = []
    for name in ('strip', 'round', 'case'):
        lods = []
        for level in range(levels):
            g = '%s_%d' % (name, level)
            if g in groups:
                aside = (np.eye(3), np.array((3.0 * groups.index(g), 0.0, 0.0)))         # back again: to the left is -x in the game
                lods.append(whole.mesh([g], (np.eye(3), np.zeros(3)), w.DISTANCES[level], {gun.texture: 1}, aside))
        if lods:
            rig['frames'].append(l.visual(like, name, 0, (0, 0, 0), lods))
            box = np.concatenate([np.frombuffer(m['vertices'], '<f4').reshape(-1, 8)[:, :3] for m in lods])
            print('%s %s: %s vertices, from %s to %s mm' % (gun.strip, name, [len(m['vertices']) // 32 for m in lods], (box.min(0) * 1000).round(1),
                                                             (box.max(0) * 1000).round(1)), flush=True)
    h.save(rig, os.path.join(a.out, 'Models', gun.strip + '.4ds'))


def w_pin(which):
    """The pin of the gun's frame in the source, millimetres (the builds' PIN)."""
    if which == 'type92':
        import build_type92
        return build_type92.PIN
    import build_breda37
    return build_breda37.PIN


def load(w, b, a, level, made):
    """{name: object} of a source level's strip and case. w.load empties the scene and takes all that is in it, so what is `made` already stands aside."""
    import bpy
    if made:
        aside, reset = bpy.data.collections.new('aside'), b.reset
        aside.use_fake_user = True
        for o in made:
            bpy.context.scene.collection.objects.unlink(o)
            aside.objects.link(o)
        b.reset = lambda: None
        try:
            parts = w.load(a, level)
        finally:
            b.reset = reset
        for o in made:
            aside.objects.unlink(o)
            bpy.context.scene.collection.objects.link(o)
        bpy.data.collections.remove(aside)
    else:
        parts = w.load(a, level)
    for g, _, o in parts:
        if g != 'strip':
            bpy.data.objects.remove(o)
    return {n: o for g, n, o in parts if g == 'strip'}


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'mark':
        mark_files(sys.argv[2:])
    else:
        build()
