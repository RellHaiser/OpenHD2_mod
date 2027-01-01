"""The German box for a belt of 250 rounds (Patronenkasten) that stands beside the mounted MG 34s and MG 42s: made here, of sheet steel with two beads,
a rolled rim, hinge, latch and handle. Its lid is off.

    blender -b --factory-startup -P tools/build_mgbox.py -- --glb source_models --game mods/MG42/Models --out mods/MG42 --maps

--out   gets Models/w_mgkasten.4ds, the box alone in four levels, and Maps/w_mgkasten.bmp with its normal and specular maps. tools/build_belts.py
        puts the box into the guns' models. The other mods with these guns have copies of the three maps.

The box lies along x in the model: its right side at x = 0, on the ground y = 0, z = 0 through the middle of its width."""
import math
import os
import sys

import bmesh
import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_mg34 as b           # noqa: E402
import build_mg34_ground as g    # noqa: E402
import hd2_4ds as h              # noqa: E402

LENGTH, WIDTH, HEIGHT, CORNER = 0.345, 0.098, 0.168, 0.010
# From the bottom's edge up the outside, over the rim and down the inside: (height, out of the sheet).
PROFILE = ((0.0, -0.004), (0.003, 0.0), (0.040, 0.0), (0.042, 0.0020), (0.049, 0.0020), (0.051, 0.0), (0.110, 0.0), (0.112, 0.0020), (0.119, 0.0020),
           (0.121, 0.0), (0.157, 0.0), (0.1585, 0.0030), (0.1650, 0.0030), (HEIGHT, 0.0012), (HEIGHT, -0.0010), (0.160, -0.0015), (0.004, -0.0015))
SHARES = (0.45, 0.14, 0.05)                  # of the triangles in the next levels
SIZE = 1024


def outline(out, sides):
    """The box's outline with round corners, (source x, source z), `out` of the sheet."""
    half, r = WIDTH / 2 + out, max(CORNER + out, 0.002)
    points = []
    for x, z, start in ((half - r, out - r, 0), (r - half, out - r, 1), (r - half, r - out - LENGTH, 2), (half - r, r - out - LENGTH, 3)):
        for k in range(sides + 1):
            t = math.radians(90 * (start + k / sides))
            points.append((x + r * math.cos(t), z + r * math.sin(t)))
    return points


def shell(bm, sides):
    rings = [[bm.verts.new(g.at(x, y, z)) for x, z in outline(out, sides)] for y, out in PROFILE]
    n = len(rings[0])
    for p, q in zip(rings, rings[1:]):
        for k in range(n):
            bm.faces.new((p[k], p[(k + 1) % n], q[(k + 1) % n], q[k]))
    bm.faces.new(rings[0][::-1])
    bm.faces.new(rings[-1])


def box(sides):
    g.ROUNDER[0] = 1
    paint = b.source_material('paint', (0.074, 0.082, 0.066), (0.85, 0.55, 1.0))
    bare = b.source_material('bare', (0.085, 0.083, 0.080), (0.85, 0.42, 1.0))
    body, fittings = bmesh.new(), bmesh.new()
    shell(body, sides)
    # The hinge at the far end, what is left of it without the lid.
    end, top = -LENGTH - 0.0035, HEIGHT - 0.007
    for x in (-0.026, 0.026):
        g.rod(fittings, (x - 0.011, top, end - 0.003), (x + 0.011, top, end - 0.003), ((0, 0.0036), (0.001, 0.0042), (0.021, 0.0042), (0.022, 0.0036)), 10)
        g.bar(body, (x - 0.010, top - 0.026, end + 0.0005), (x + 0.010, top, end + 0.0045), 0.0008)
    # The latch at the near end.
    g.bar(body, (-0.014, top - 0.045, -0.001), (0.014, top - 0.004, 0.0030), 0.0010)
    g.rod(fittings, (-0.017, top - 0.012, 0.0060), (0.017, top - 0.012, 0.0060), ((0, 0.0026), (0.001, 0.0032), (0.033, 0.0032), (0.034, 0.0026)), 8)
    g.bar(fittings, (-0.0075, top - 0.040, 0.0030), (0.0075, top - 0.012, 0.0055), 0.0008)
    # A wire handle on the gunner's side, hanging.
    side = -WIDTH / 2
    for z in (-LENGTH / 2 - 0.055, -LENGTH / 2 + 0.055):
        g.bar(body, (side - 0.0060, 0.136, z - 0.008), (side + 0.0010, 0.148, z + 0.008), 0.0012)
        g.rod(fittings, (side - 0.0055, 0.142, z), (side - 0.0060, 0.088, z), ((0, 0.0024), (0.054, 0.0024)), 8)
    g.rod(fittings, (side - 0.0060, 0.088, -LENGTH / 2 - 0.0565), (side - 0.0060, 0.088, -LENGTH / 2 + 0.0565), ((0, 0.0020), (0.001, 0.0026), (0.112, 0.0026), (0.113, 0.0020)), 8)
    return [g.finished(body, g.solid('body', paint)), g.finished(fittings, g.solid('fittings', bare))]


def main():
    a = b.parse_args()
    b.reset().cycles.samples = 4
    sources, plain = box(6), box(3)
    o = b.join(plain, 'w_mgkasten')
    b.shade(o, 45)
    b.unwrap(o, 0.004, angle=74)
    room = a.size or SIZE, 0.0020, 0.0055

    def smoothed():
        round_ = [b.duplicate(s) for s in sources]
        for s in round_:
            b.shade(s, 32)
        normals = b.bake(o, round_, *room, ('normal',))[0]['normal']
        for s in round_:
            bpy.data.objects.remove(s)
        return normals

    b.texture(a, o, b.bake(o, sources, *room), sources, 0.215, 'w_mgkasten', nicks=0.5, relief=smoothed)
    place, levels = b.placer(0, 0), [o]
    for share in SHARES:
        x = b.duplicate(o)
        b.decimate(x, share)
        b.shade(x, 60)
        levels.append(x)
    donor = h.load(os.path.join(a.game, 'w_mg42Crouch.4ds'))
    like = b.by_name(donor, 'lafeta')
    lods = [dict(b.level(x, place, 1), distance=l['distance']) for x, l in zip(levels, like['lods'])]
    frame = dict(like, name='kasten', parent=0, pos=(0.0, 0.0, 0.0), rot=(0.0, 0.0, 0.0, 1.0), params='matid12', lods=lods)
    h.save(dict(donor, materials=[b.textured(donor['materials'][0], 'w_mgkasten.bmp')], frames=[frame]), os.path.join(a.out, 'Models', 'w_mgkasten.4ds'))
    print('w_mgkasten: %s vertices' % [len(l['vertices']) // 32 for l in lods])


if __name__ == '__main__':
    main()
