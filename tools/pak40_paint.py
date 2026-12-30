"""The PaK 40's paint: procedural materials by place (millimetres, x to the muzzle, z up), with their own dirt, wear and shade in the colour, as the game
shows nothing else. Used by build_pak40.py; lefh18_paint.py takes its parts for another gun.

`bake_surface` makes OpenHD2's normal and specular maps from the same materials: they note where they show bare steel, dirt, chips or snow."""
import math

import bpy
import numpy as np

GRIME, DUST, MUD = (.021, .018, .013), (.185, .160, .115), (.105, .080, .052)
ROUNDED = 3.5                                                # the radius the normal map gives to sharp edges, millimetres
# The highlight of a clean place (0 to 1: 150 of 255 is bare metal) and its gloss, by material; the others are PAINTED.
PAINTED, BARE = (.13, .24), (.55, .42)
SURFACE = {'GunSteel': (.30, .34), 'BareSteel': (.50, .42), 'Rails': (.42, .46), 'DarkSteel': (.30, .36), 'Dial': (.24, .66), 'Glass': (.45, .90), 'Brass': (.46, .46),
           'Rubber': (.06, .10), 'Pad': (.12, .24), 'Wood': (.13, .28), 'WoodGrip': (.13, .28), 'Inside': (.15, .40), 'Net': (.03, .05)}
TINT = {'Brass': (1, .78, .42)}
DEEP = 20.0                                                  # millimetres that a relief can span


class Nodes:
    """A small language for shader nodes: values are sockets, numbers or colours."""

    wanted = 'colour'                                        # or what `bake_surface` asks for: 'normal', 'light', 'relief'
    rounded = ROUNDED

    def __init__(self, name):
        self.kind, self.seen = name[1:], {}
        self.m = bpy.data.materials.new(name)
        self.m.use_nodes = True
        self.t = self.m.node_tree
        self.t.nodes.clear()
        geo = self.node('ShaderNodeNewGeometry')
        self.p = self.vector('SCALE', geo.outputs['Position'], scale=1000)
        self.x, self.y, self.z = self.split(self.p)
        self.nx, self.ny, self.nz = self.split(geo.outputs['Normal'])

    def node(self, kind, **settings):
        n = self.t.nodes.new(kind)
        for k, v in settings.items():
            setattr(n, k, v)
        return n

    def put(self, socket, v):
        if isinstance(v, bpy.types.NodeSocket):
            self.t.links.new(v, socket)
        elif isinstance(v, tuple) and socket.type == 'RGBA':
            socket.default_value = (*v, 1)
        else:
            socket.default_value = v

    def op(self, kind, a, b=0.0, clamp=False):
        n = self.node('ShaderNodeMath', operation=kind, use_clamp=clamp)
        self.put(n.inputs[0], a)
        self.put(n.inputs[1], b)
        return n.outputs[0]

    def add(self, *v):
        r = v[0]
        for w in v[1:]:
            r = self.op('ADD', r, w)
        return r

    def mul(self, *v):
        r = v[0]
        for w in v[1:]:
            r = self.op('MULTIPLY', r, w)
        return r

    def most(self, a, b):
        return self.op('MAXIMUM', a, b)

    def less(self, a):
        return self.op('SUBTRACT', 1.0, a, True)

    def about(self, a, share):
        """`a` (0..1) as a swing of +-share/2 about 0."""
        return self.mul(self.op('SUBTRACT', a, .5), share)

    def vector(self, kind, a, b=(0, 0, 0), scale=1.0):
        n = self.node('ShaderNodeVectorMath', operation=kind)
        self.put(n.inputs[0], a)
        if kind == 'SCALE':
            n.inputs['Scale'].default_value = scale
        else:
            self.put(n.inputs[1], b)
        return n.outputs['Value'] if kind == 'DISTANCE' else n.outputs[0]

    def split(self, v):
        n = self.node('ShaderNodeSeparateXYZ')
        self.put(n.inputs[0], v)
        return tuple(n.outputs)

    def step(self, v, lo, hi):
        """0 at `lo`, 1 at `hi` (also the other way round)."""
        n = self.node('ShaderNodeMapRange', interpolation_type='SMOOTHSTEP', clamp=True)
        for k, w in zip(('From Min', 'From Max', 'To Min', 'To Max'), (lo, hi, 0, 1) if lo < hi else (hi, lo, 1, 0)):
            n.inputs[k].default_value = w
        self.put(n.inputs['Value'], v)
        return n.outputs[0]

    def mix(self, f, a, b):
        n = self.node('ShaderNodeMix', data_type='RGBA', clamp_factor=True)
        for i, v in ((0, f), (6, a), (7, b)):
            self.put(n.inputs[i], v)
        return n.outputs[2]

    def noise(self, freq, detail=3.0, rough=.55, off=0.0):
        """`freq`: cycles a millimetre, for all axes or each; about 0..1."""
        f = freq if isinstance(freq, tuple) else (freq,) * 3
        n = self.node('ShaderNodeTexNoise')
        self.put(n.inputs['Vector'], self.vector('ADD', self.vector('MULTIPLY', self.p, f), (off, off * 1.7, off * .6)))
        n.inputs['Scale'].default_value = 1
        n.inputs['Detail'].default_value = detail
        n.inputs['Roughness'].default_value = rough
        return self.op('ADD', self.op('MULTIPLY', n.outputs[0], 1.8), -.4, True)

    def open(self, mm, inside=False):
        """How open a place is to what lies within `mm`; `inside` the part, for its edges."""
        n = self.node('ShaderNodeAmbientOcclusion', samples=12, inside=inside, only_local=inside)
        n.inputs['Distance'].default_value = mm / 1000
        return n.outputs['AO']

    def note(self, **seen):
        """For `bake_surface`, 0 to 1 each: `bare` steel, `primer`, `dull` dirt, white`wash`, `snow`; and `relief`, in millimetres."""
        for k, v in seen.items():
            self.seen.setdefault(k, []).append(v)

    def surface(self):
        """What `wanted` asks for, as a colour: the normal with rounded edges; the highlight; gloss and relief."""
        join = self.node('ShaderNodeCombineXYZ')
        if self.wanted == 'normal':
            n = self.node('ShaderNodeBevel', samples=16)
            n.inputs['Radius'].default_value = self.rounded / 1000
            return self.vector('ADD', self.vector('SCALE', n.outputs[0], scale=.5), (.5, .5, .5))
        if self.wanted == 'relief':
            self.put(join.inputs[0], self.add(.5, self.mul(self.add(0.0, *self.seen.get('relief', ())), 1 / DEEP)))
            return join.outputs[0]
        most = lambda k: self.op('MINIMUM', self.add(0.0, *self.seen.get(k, ())), 1.0)       # noqa: E731
        light, gloss = SURFACE.get(self.kind, PAINTED)
        for k, (to, sharp), share in (('primer', (.08, .14), 1.0), ('bare', BARE, 1.0), ('dull', (.03, .08), .75), ('wash', (.05, .10), 1.0), ('snow', (.09, .16), 1.0)):
            m = self.mul(most(k), share)
            light, gloss = (self.add(self.mul(v, self.less(m)), self.mul(m, w)) for v, w in ((light, to), (gloss, sharp)))
        light = self.mul(light, self.add(.25, self.mul(self.op('POWER', self.open(120), 1.25), .75)))
        self.put(join.inputs[0], light)
        self.put(join.inputs[1], gloss)
        self.put(join.inputs[2], 1.0 if self.kind in TINT else 0.0)
        return join.outputs[0]

    def finish(self, image, colour, shine=.10, dark=.30):
        """Shade in the gaps, light from above, a dull shine on what looks up."""
        out, glow = self.node('ShaderNodeOutputMaterial'), self.node('ShaderNodeEmission')
        if self.wanted == 'colour':
            shade = self.add(dark, self.mul(self.op('POWER', self.open(260), 1.25), 1.0 - dark))
            light = self.add(.86, self.mul(self.nz, .13), self.mul(self.step(self.nz, .1, .8), shine))
            self.put(glow.inputs[0], colour)
            self.put(glow.inputs[1], self.mul(shade, light))
        else:
            self.put(glow.inputs[0], self.surface())
        self.t.links.new(glow.outputs[0], out.inputs[0])
        self.t.nodes.active = self.node('ShaderNodeTexImage', image=image)
        return self.m


def paint(image, name, dark, light, bare=(.225, .215, .195), primer=(.085, .050, .034), wear=0.0, mud=None, soot=None, cover=None, uneven=1.0):
    """Paint over steel: clouded, rubbed at the edges down to primer and steel, chipped, with streaks, dust and dirt in the corners.
    `mud`: the heights between which it fades out; `soot`: where along the barrel it begins and is full; `cover`: what lies over all that;
    `uneven`: the relief's share, less for machined parts."""
    g = Nodes(name)
    big, mid, fine = g.noise(.0045, 3), g.noise(.022, 4, off=7), g.noise(.13, 3, .6, off=3)
    edge, corner = g.less(g.open(3.8, inside=True)), g.less(g.open(38))
    colour = g.mix(g.add(g.mul(big, .55), g.mul(mid, .45)), dark, light)
    colour = g.mix(g.mul(g.step(g.noise(.009, 4, .6, 19), .5, .85), .30), colour, tuple(.62 * v for v in dark))
    rubbed = g.add(g.mul(g.step(edge, .12, .5), .62), g.about(mid, .55), g.about(fine, .34), g.about(big, .45), wear)
    colour = g.mix(g.mul(g.step(rubbed, .26, .56), .38), colour, tuple(min(1, 1.75 * v) for v in light))
    chips = g.mul(g.step(g.noise(.055, 3, .62, 41), .80, .86), g.step(g.noise(.006, 2, .5, 43), .48, .70))
    worn = g.most(g.step(rubbed, .47, .60), chips)
    colour = g.mix(g.mul(worn, .85), colour, g.mix(g.step(fine, .35, .65), primer, tuple(.45 * v for v in bare)))
    steel_ = g.mul(g.step(rubbed, .60, .74), .85)
    colour = g.mix(steel_, colour, g.mix(fine, tuple(.7 * v for v in bare), bare))
    if g.wanted != 'colour':                                 # chips go through the paint; sheets and castings are never quite flat
        g.note(primer=worn, bare=steel_, relief=g.add(g.mul(chips, -.22 * uneven), g.mul(mid, .45 * uneven), g.mul(fine, .05 * uneven)))
    upright = g.step(g.op('ABSOLUTE', g.nz), .75, .35)
    streaks = g.mul(g.step(g.noise((.045, .045, .0028), 3, .6, 53), .58, .86), g.step(g.noise(.006, 2, .5, 57), .40, .65), upright)
    colour = g.mix(g.mul(streaks, .42), colour, (.040, .028, .018))
    pale = g.mul(g.step(g.noise((.06, .06, .0035), 3, .6, 71), .66, .9), g.step(g.noise(.005, 2, .5, 73), .45, .7), upright)
    colour = g.mix(g.mul(pale, .22), colour, DUST)
    dust = g.mul(g.step(g.nz, .35, .95), g.step(g.add(mid, g.mul(big, .6)), .55, 1.35), .42)
    colour = g.mix(dust, colour, DUST)
    grime = g.mul(g.step(g.add(corner, g.about(mid, .5)), .34, .85), .68)
    colour = g.mix(grime, colour, GRIME)
    g.note(dull=dust)
    g.note(dull=grime)
    if soot:                                                 # what the brake's blast leaves
        black = g.mul(g.step(g.add(g.x, g.mul(mid, 60)), *soot), .62)
        colour = g.mix(black, colour, (.017, .015, .013))
        g.note(dull=black)
    if mud:
        low = g.step(g.add(g.z, g.mul(mid, 210), g.mul(fine, 60)), *mud)
        g.note(dull=low)
        colour = g.mix(g.mul(low, .72), colour, g.mix(fine, tuple(.6 * v for v in MUD), tuple(1.25 * v for v in MUD)))
    if cover:
        colour = cover(g, colour, edge, corner)
    return g.finish(image, colour)


def steel(image, name, dark, light, oil, shine=.16):
    g = Nodes(name)
    mid, fine = g.noise(.03, 4, off=7), g.noise(.2, 3, .6, off=3)
    edge, corner = g.less(g.open(5, inside=True)), g.less(g.open(26))
    colour = g.mix(g.add(g.mul(mid, .6), g.mul(fine, .4)), dark, light)
    rubbed, dirt = g.mul(g.step(edge, .15, .5), .6), g.mul(g.step(g.add(corner, g.about(mid, .7)), .25, .75), .75)
    colour = g.mix(rubbed, colour, tuple(min(1, 1.9 * v) for v in light))
    colour = g.mix(dirt, colour, oil)
    g.note(dull=dirt)
    if g.kind in ('GunSteel', 'BareSteel', 'Rails', 'DarkSteel'):
        g.note(bare=rubbed)
    return g.finish(image, colour, shine)


def rubber(image, name, cover=None):
    g = Nodes(name)
    mid, fine = g.noise(.02, 4, off=7), g.noise(.12, 3, .6, off=3)
    corner = g.less(g.open(16))
    colour = g.mix(g.add(g.mul(mid, .6), g.mul(fine, .4)), (.017, .0165, .0155), (.036, .034, .031))
    dirt = g.mul(g.step(g.add(corner, g.about(mid, .8)), .15, .7), .65)
    colour = g.mix(dirt, colour, tuple(.75 * v for v in MUD))
    g.note(dull=dirt)
    colour = g.mix(g.mul(g.step(g.add(mid, g.mul(fine, .4)), .72, 1.1), .5), colour, MUD)
    if cover:
        colour = cover(g, colour, g.less(g.open(3.8, inside=True)), corner)
    return g.finish(image, colour, .05)


def cradle_inside(image, name):
    """Red primer, greasy."""
    g = Nodes(name)
    mid, fine = g.noise(.012, 4, off=7), g.noise(.10, 3, .6, off=3)
    colour = g.mix(g.add(g.mul(mid, .7), g.mul(fine, .3)), (.075, .029, .019), (.165, .068, .042))
    colour = g.mix(g.mul(g.step(mid, .55, .9), .7), colour, (.024, .018, .013))
    return g.finish(image, colour, .06, .22)


def dial(image, name, dark, light):
    """The sight's range drum: a pale scale about its rim."""
    g = Nodes(name)
    round_ = g.step(g.op('ABSOLUTE', g.ny), .35, .2)
    turn = g.op('ARCTAN2', g.add(g.z, -916.0), g.add(g.x, 318.0))
    marks = g.step(g.op('ABSOLUTE', g.op('SUBTRACT', g.op('FRACT', g.mul(turn, 60 / (2 * math.pi))), .5)), .36, .44)
    fine = g.noise(.12, 3)
    scale = g.mix(g.mul(marks, .8), g.mix(fine, (.30, .27, .18), (.46, .42, .30)), (.03, .03, .03))
    ring = g.mul(round_, g.step(g.y, 305, 306), g.step(g.y, 333, 332), g.step(g.vector('DISTANCE', g.vector('MULTIPLY', g.p, (1, 0, 1)), (-318, 0, 916)), 64, 65))
    return g.finish(image, g.mix(ring, g.mix(fine, dark, light), scale), .12)


GREY, GREY_LIGHT = (.110, .107, .090), (.172, .167, .140)
DARK, DARK_LIGHT = (.020, .020, .020), (.043, .042, .040)
MAKE = {
    'PakPaint': lambda i, n: paint(i, n, GREY, GREY_LIGHT),
    'Barrel': lambda i, n: paint(i, n, GREY, GREY_LIGHT, soot=(2300, 2420), wear=.01),
    'LowPaint': lambda i, n: paint(i, n, GREY, GREY_LIGHT, mud=(440, 90), wear=.02),
    'BareSteel': lambda i, n: steel(i, n, (.135, .130, .120), (.260, .250, .232), (.050, .036, .024)),
    'Rails': lambda i, n: steel(i, n, (.085, .080, .072), (.180, .172, .158), (.030, .024, .017)),
    'DarkSteel': lambda i, n: steel(i, n, DARK, DARK_LIGHT, (.010, .009, .008)),
    'Dial': lambda i, n: dial(i, n, DARK, DARK_LIGHT),
    'Inside': cradle_inside,
    'Rubber': rubber,
    'WoodGrip': lambda i, n: steel(i, n, (.060, .026, .012), (.115, .055, .026), (.020, .011, .007), .10),
    'Glass': lambda i, n: steel(i, n, (.008, .010, .014), (.022, .028, .036), (.004, .005, .006), .2),
    'Brass': lambda i, n: steel(i, n, (.24, .155, .050), (.40, .275, .100), (.080, .046, .017), .2),
}


def on_the_gpu():
    s = bpy.context.scene
    s.render.engine = 'CYCLES'
    try:
        p = bpy.context.preferences.addons['cycles'].preferences
        p.compute_device_type = 'OPTIX'
        p.get_devices()
        for d in p.devices:
            d.use = d.type == 'OPTIX'
        if any(d.use for d in p.devices):
            s.cycles.device = 'GPU'
    except TypeError:                                        # no such card: the processor does it, slowly
        pass


def bake(objects, size, samples=16, make=None):
    """Paints `objects`, which share one layout and have faces of the materials named in `make` (MAKE); everything else in the scene shades them.
    Returns size x size x 3 (sRGB, row 0 at the bottom), with the paint bled into the gaps."""
    s = bpy.context.scene
    image = bpy.data.images.new('paint', size, size, alpha=True, float_buffer=True, is_data=True)
    image.pixels.foreach_set(np.full(size * size * 4, -1, 'f4'))
    made = {}
    for o in objects:
        for slot in o.material_slots:
            n = slot.material.name.split('.')[0].lstrip('=')
            if n not in made:
                made[n] = (make or MAKE)[n](image, 'x' + n)
            slot.material = made[n]
    on_the_gpu()
    s.cycles.samples, s.cycles.use_denoising, s.cycles.use_adaptive_sampling = samples, False, False
    bpy.ops.object.select_all(action='DESELECT')
    for o in objects:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]
    bpy.ops.object.bake(type='EMIT', margin=0, use_clear=False)
    px = np.empty(size * size * 4, 'f4')
    image.pixels.foreach_get(px)
    px = px.reshape(size, size, 4)[..., :3].astype(float)
    if Nodes.wanted != 'colour':
        bpy.data.images.remove(image)
        return px
    used = px[..., 0] > -.5
    px = np.where(px <= .0031308, px * 12.92, 1.055 * np.maximum(px, 1e-8) ** (1 / 2.4) - .055)
    px[~used] = 0
    mean, filled = px[used].mean(0), used.copy()
    for _ in range(max(4, size // 170)):
        total, count = np.zeros_like(px), np.zeros((size, size))
        for d in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            total += np.roll(px * filled[..., None], d, (0, 1))
            count += np.roll(filled, d, (0, 1))
        new = ~filled & (count > 0)
        px[new] = total[new] / count[new][:, None]
        filled |= new
    px[~filled] = mean
    print('paint %d: %.0f%% used, mean %s' % (size, 100 * used.mean(), (mean * 255).round()), flush=True)
    bpy.data.images.remove(image)
    return px


def bake_surface(objects, size, make=None, relief=True, rounded=ROUNDED):
    """What the picture's materials say about the surface, on the same layout: `light` (size x size x 3) and `gloss` for the specular map, 0 to 1; with `relief`
    also `normal`, the direction of the surface with its sharp edges rounded, and `height`, in metres; and `used`, the texels that a face has.
    `rounded`: the edges' radius, millimetres."""
    own, out = [[s.material for s in o.material_slots] for o in objects], {}
    try:
        Nodes.rounded = rounded
        for wanted, samples in (('light', 16), ('normal', 64), ('relief', 4))[:3 if relief else 1]:
            for o, materials in zip(objects, own):
                for s, m in zip(o.material_slots, materials):
                    s.material = m
            Nodes.wanted = wanted
            out[wanted] = bake(objects, size, samples, make)
    finally:
        Nodes.wanted, Nodes.rounded = 'colour', ROUNDED
        for o, materials in zip(objects, own):
            for s, m in zip(o.material_slots, materials):
                s.material = m
    q = out['light']
    used = q[..., 0] > -.5
    light = np.where(q[..., 2:] > .5, TINT['Brass'], 1.0) * q[..., :1]
    made = {'used': used, 'light': np.clip(light, 0, 1) * used[..., None], 'gloss': np.clip(q[..., 1], 0, 1) * used}
    if relief:
        made['normal'] = (out['normal'] * 2 - 1) * used[..., None]
        made['height'] = (out['relief'][..., 0] - .5) * DEEP / 1000 * used
    return made
