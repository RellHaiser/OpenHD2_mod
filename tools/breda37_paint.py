"""The Breda M37's paint: blacked steel, the green tripod, the strip and its rounds, in the PaK 40's language (pak40_paint.py). Used by build_breda37.py."""
import math

import bpy
import numpy as np

import pak40_paint as base

GRIME, DUST = (.013, .012, .010), (.150, .128, .090)
TEXT = ('MITRAGLIATRICE BREDA MOD. 37', 'N\u00b0 17308', 'ROMA 1941-XIX')
PLACE = (-224.5, -363.0, -46.0, -12.0)       # the engraving: source x from left to right as one reads it, z from below
FACE = (30, 32)                              # and how far out (y) the side is that has it
ROUNDED = 1.5                                # the edges' radius in the normal maps, millimetres
base.SURFACE.update({'GunBlack': (.30, .34), 'BarrelBlack': (.30, .34), 'Grip': (.16, .34), 'WornSteel': (.42, .40), 'NamePlate': (.35, .42), 'StripSteel': (.30, .36),
                     'Bullet': (.42, .46)})
base.TINT['Bullet'] = base.TINT['Brass']


class Nodes(base.Nodes):
    def finish(self, image, colour, shine=.10, dark=.30, reach=110):
        """As the PaK's, with the shade of nearer things: the parts are smaller."""
        if self.wanted != 'colour':
            return super().finish(image, colour)
        shade = self.add(dark, self.mul(self.op('POWER', self.open(reach), 1.15), 1.0 - dark))
        light = self.add(.86, self.mul(self.nz, .13), self.mul(self.step(self.nz, .1, .8), shine))
        out, glow = self.node('ShaderNodeOutputMaterial'), self.node('ShaderNodeEmission')
        self.put(glow.inputs[0], colour)
        self.put(glow.inputs[1], self.mul(shade, light))
        self.t.links.new(glow.outputs[0], out.inputs[0])
        self.t.nodes.active = self.node('ShaderNodeTexImage', image=image)
        return self.m


def engraving():
    """The text on the receiver's left side as a picture, drawn from Blender's own font."""
    name = 'engraving'
    if name in bpy.data.images:
        return bpy.data.images[name]
    wide, high = 1536, 376
    grid = np.zeros((high, wide), 'f4')
    for line, (text, size) in enumerate(zip(TEXT, (.27, .24, .20))):
        curve = bpy.data.curves.new('line', 'FONT')
        curve.body, curve.align_x, curve.size = text, 'CENTER', size * 376
        o = bpy.data.objects.new('line', curve)
        bpy.context.scene.collection.objects.link(o)
        bpy.context.view_layer.update()
        me = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
        me.calc_loop_triangles()
        v = np.array([p.co[:2] for p in me.vertices])
        v[:, 0] *= min(1.0, .97 * wide / np.ptp(v[:, 0]))
        v += (wide / 2, (.70, .37, .08)[line] * high)
        for t in me.loop_triangles:
            q = v[list(t.vertices)]
            lo, hi = np.floor(q.min(0)).astype(int), np.ceil(q.max(0)).astype(int) + 1
            lo, hi = np.maximum(lo, 0), np.minimum(hi, (wide, high))
            x, y = np.meshgrid(np.arange(lo[0], hi[0]) + .5, np.arange(lo[1], hi[1]) + .5)
            side = [(q[(i + 1) % 3][0] - q[i][0]) * (y - q[i][1]) - (q[(i + 1) % 3][1] - q[i][1]) * (x - q[i][0]) for i in range(3)]
            inside = np.all([s >= 0 for s in side], 0) | np.all([s <= 0 for s in side], 0)
            grid[lo[1]:hi[1], lo[0]:hi[0]][inside] = 1
        bpy.data.objects.remove(o)
    image = bpy.data.images.new(name, wide, high, float_buffer=True, is_data=True)
    image.pixels.foreach_set(np.repeat(grid[..., None], 4, 2).ravel())
    return image


def black(image, name, dark=(.0125, .0125, .0135), light=(.030, .030, .031), bare=(.150, .143, .132), wear=0.0, patina=.25, text=False, soot=False):
    """Blacked steel: rubbed grey at the edges, brownish where hands and heat were, scratched, dusty in the corners."""
    g = Nodes(name)
    big, mid, fine = g.noise(.012, 3), g.noise(.055, 4, off=7), g.noise(.33, 3, .6, off=3)
    edge, corner = g.less(g.open(1.5, inside=True)), g.less(g.open(14))
    colour = g.mix(g.add(g.mul(big, .45), g.mul(mid, .55)), dark, light)
    colour = g.mix(g.mul(g.step(g.noise(.018, 4, .6, 19), .5, .85), patina), colour, (.036, .025, .017))
    rubbed = g.add(g.mul(g.step(edge, .10, .5), .60), g.about(mid, .50), g.about(fine, .30), g.about(big, .50), wear)
    colour = g.mix(g.mul(g.step(rubbed, .22, .55), .45), colour, tuple(2.2 * v for v in light))
    steel = g.mul(g.step(rubbed, .50, .74), .80)
    colour = g.mix(steel, colour, g.mix(fine, tuple(.6 * v for v in bare), bare))
    scratch = g.mul(g.step(g.noise((.022, .8, .8), 2, .5, 47), .84, .92), g.step(g.noise(.02, 2, .5, 43), .45, .7))
    colour = g.mix(g.mul(scratch, .45), colour, tuple(.75 * v for v in bare))
    dust, dirt = g.mul(g.step(g.nz, .5, .95), g.step(mid, .5, 1.1), .16), g.mul(g.step(g.add(corner, g.about(mid, .6)), .38, .9), .5)
    colour = g.mix(dust, colour, DUST)
    colour = g.mix(dirt, colour, g.mix(fine, GRIME, tuple(.35 * v for v in DUST)))
    if g.wanted != 'colour':
        g.note(bare=g.add(steel, g.mul(scratch, .45)), dull=g.add(dust, dirt), relief=g.add(g.mul(scratch, -.04), g.mul(mid, .06)))
    if soot:
        black_ = g.mul(g.step(g.add(g.x, g.mul(mid, 30)), 660, 770), .6)
        colour = g.mix(black_, colour, (.010, .009, .009))
        g.note(dull=black_)
    if text:
        u = g.op('DIVIDE', g.op('SUBTRACT', g.x, PLACE[0]), PLACE[1] - PLACE[0])
        v = g.op('DIVIDE', g.op('SUBTRACT', g.z, PLACE[2]), PLACE[3] - PLACE[2])
        at = g.node('ShaderNodeCombineXYZ')
        g.put(at.inputs[0], u)
        g.put(at.inputs[1], v)
        letters = g.node('ShaderNodeTexImage', image=engraving(), extension='CLIP')
        g.put(letters.inputs[0], at.outputs[0])
        on = g.mul(letters.outputs[0], g.step(g.y, *FACE), g.step(g.ny, .8, .95), g.add(.55, g.mul(mid, .45)))
        colour = g.mix(on, colour, (.215, .205, .185))
        if g.wanted != 'colour':
            g.note(relief=g.mul(on, -.25))
    return g.finish(image, colour, .12)


def green(image, name, dark=(.040, .046, .026), light=(.076, .083, .049), bare=(.120, .112, .098), mud=True):
    """The tripod's grey green: chipped to rust and steel, dirty below. `mud`: also the heights (mm) between which the mud begins, from above."""
    g = Nodes(name)
    big, mid, fine = g.noise(.010, 3), g.noise(.045, 4, off=7), g.noise(.26, 3, .6, off=3)
    edge, corner = g.less(g.open(1.8, inside=True)), g.less(g.open(20))
    colour = g.mix(g.add(g.mul(big, .55), g.mul(mid, .45)), dark, light)
    rubbed = g.add(g.mul(g.step(edge, .10, .5), .62), g.about(mid, .55), g.about(fine, .34), g.about(big, .5))
    colour = g.mix(g.mul(g.step(rubbed, .24, .54), .35), colour, tuple(1.7 * v for v in light))
    chips = g.mul(g.step(g.noise(.11, 3, .62, 41), .78, .84), g.step(g.noise(.013, 2, .5, 43), .46, .68))
    worn = g.most(g.step(rubbed, .47, .60), chips)
    colour = g.mix(g.mul(worn, .85), colour, g.mix(g.step(fine, .35, .65), (.052, .030, .020), tuple(.4 * v for v in bare)))
    steel = g.mul(g.step(rubbed, .62, .76), .8)
    colour = g.mix(steel, colour, g.mix(fine, tuple(.7 * v for v in bare), bare))
    rust = g.mul(g.step(g.noise(.030, 4, .65, 61), .66, .86), .55)
    colour = g.mix(rust, colour, (.060, .034, .021))
    dust, dirt = g.mul(g.step(g.nz, .35, .95), g.step(g.add(mid, g.mul(big, .6)), .6, 1.35), .30), g.mul(g.step(g.add(corner, g.about(mid, .5)), .34, .85), .62)
    colour = g.mix(dust, colour, DUST)
    colour = g.mix(dirt, colour, GRIME)
    if g.wanted != 'colour':
        g.note(primer=worn, bare=steel, dull=g.add(dust, dirt, rust), relief=g.add(g.mul(chips, -.12), g.mul(mid, .15), g.mul(fine, .03)))
    if mud:                                              # (`low` stands higher in the source than the other: both feet are below this)
        low = g.step(g.add(g.z, g.mul(mid, 90), g.mul(fine, 25)), *(mud if isinstance(mud, tuple) else (-560, -690)))
        flat = 0.0 if isinstance(mud, tuple) else g.mul(g.step(g.y, 1500, 1600), g.step(g.y, 4500, 4400), g.step(g.add(g.z, g.mul(mid, 60)), -185, -235))
        lies = g.most(low, flat)
        g.note(dull=lies)
        colour = g.mix(g.mul(lies, .65), colour, g.mix(fine, tuple(.6 * v for v in base.MUD), tuple(1.2 * v for v in base.MUD)))
    return g.finish(image, colour, .10)


def metal(image, name, dark, light, oil, shine=.16):
    g = Nodes(name)
    mid, fine = g.noise(.07, 4, off=7), g.noise(.45, 3, .6, off=3)
    edge, corner = g.less(g.open(1.5, inside=True)), g.less(g.open(9))
    colour = g.mix(g.add(g.mul(mid, .6), g.mul(fine, .4)), dark, light)
    rubbed, dirt = g.mul(g.step(edge, .15, .5), .5), g.mul(g.step(g.add(corner, g.about(mid, .7)), .28, .8), .7)
    colour = g.mix(rubbed, colour, tuple(min(1, 1.7 * v) for v in light))
    colour = g.mix(dirt, colour, oil)
    g.note(dull=dirt)
    if g.kind.endswith('Steel') and g.kind not in base.TINT:
        g.note(bare=rubbed)
    return g.finish(image, colour, shine, .30, 40)


def grip(image, name):
    """Cord under black lacquer, brown where the hands wore it."""
    g = Nodes(name)
    mid, fine = g.noise(.06, 4, off=7), g.noise(.5, 3, .6, off=3)
    colour = g.mix(g.add(g.mul(mid, .6), g.mul(fine, .4)), (.0105, .010, .0095), (.026, .023, .020))
    high = g.less(g.open(3))
    colour = g.mix(g.mul(g.less(high), g.step(mid, .45, .85), .55), colour, (.066, .042, .026))
    dirt = g.mul(g.step(high, .25, .7), .6)
    colour = g.mix(dirt, colour, (.007, .006, .005))
    g.note(dull=dirt)
    return g.finish(image, colour, .14, .32, 60)


def plate(image, name):
    g = Nodes(name)
    mid, fine = g.noise(.06, 4, off=7), g.noise(.4, 3, .6, off=3)
    colour = g.mix(g.add(g.mul(mid, .6), g.mul(fine, .4)), (.075, .048, .026), (.150, .100, .056))
    lines = g.mul(g.step(g.op('ABSOLUTE', g.op('SUBTRACT', g.op('FRACT', g.mul(g.add(g.x, g.mul(g.z, -1.19)), .115)), .5)), .30, .38), g.step(g.noise((.5, .5, .5), 2, .5, 77), .40, .46))
    colour = g.mix(g.mul(lines, .55), colour, (.24, .19, .12))
    if g.wanted != 'colour':
        g.note(relief=g.mul(lines, .10))
    return g.finish(image, colour, .10)


MAKE = {
    'GunBlack': lambda i, n: black(i, n, text=True),
    'BarrelBlack': lambda i, n: black(i, n, (.015, .0145, .0145), (.036, .034, .033), wear=.05, patina=.45, soot=True),
    'Grip': grip,
    'MountPaint': lambda i, n: green(i, n, mud=False),
    'TripodPaint': green,
    'WornSteel': lambda i, n: metal(i, n, (.040, .036, .031), (.092, .083, .072), (.016, .013, .010)),
    'NamePlate': plate,
    'Inside': lambda i, n: metal(i, n, (.012, .012, .012), (.030, .029, .028), (.006, .005, .005), .05),
    'StripSteel': lambda i, n: metal(i, n, (.018, .018, .019), (.044, .043, .043), (.010, .009, .008)),
    'Brass': lambda i, n: metal(i, n, (.24, .150, .046), (.40, .265, .092), (.090, .052, .018), .2),
    'Bullet': lambda i, n: metal(i, n, (.170, .085, .044), (.290, .155, .085), (.070, .036, .020), .2),
}


def bake(objects, size, samples=16):
    base.MAKE.update(MAKE)
    return base.bake(objects, size, samples)
