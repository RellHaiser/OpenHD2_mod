"""The TK vz. 37's paint: a blacked gun with brown wooden grips on the light grey mount of a Czechoslovak bunker, olive boxes and telescope, and the sketch of the terrain,
after the Breda M37's and the Type 92's (breda37_paint.py, type92_paint.py). Used by build_tkvz37.py."""
import bpy
import numpy as np

import type92_paint as wooden
import breda37_paint as base

base.TEXT = ('ZBROJOVKA BRNO   VZ. 37', '\u010c. 4817')
base.PLACE = (-726.8, -815.5, -38.4, -16.7)   # on the receiver's left side, behind the belt: source x from left to right as one reads it (the muzzle is on the left), z from below
base.FACE = (28.0, 29.6)                     # and how far out the side is
ROUNDED = base.ROUNDED
base.base.SURFACE.update({'GreyPaint': (.15, .30), 'BoxPaint': (.15, .30), 'ScopePaint': (.15, .30), 'BrightSteel': (.50, .42), 'BeltSteel': (.40, .40), 'Hose': (.06, .12),
                          'Sketch': (.04, .10)})
SKETCH = (17.0, 192.0, 334.0)                # the sheet: degrees to each side, its lower and upper edge


def landscape():
    """What the gun can see, as a soldier draws it: ridges, a wood, houses, a road, and the lines of the degrees with aiming points. As a picture: how much ink."""
    if 'landscape' in bpy.data.images:
        return bpy.data.images['landscape']
    wide, high = 1024, 512
    r, ink = np.random.RandomState(37), np.zeros((high, wide), 'f4')
    x = np.arange(wide)

    def line(y, dark, thick=1.6):
        rows = np.arange(high)[:, None]
        np.maximum(ink, dark * np.clip(thick + .5 - abs(rows - y[None]), 0, 1), out=ink)

    def ridge(at, rough, seed):
        q, y = np.random.RandomState(seed), np.full(wide, float(at))
        for i in range(1, 7):
            y += rough / i * np.sin(x / wide * 6.283 * i * q.uniform(.6, 1.4) + q.uniform(0, 6.3))
        return y

    far, mid, near = ridge(392, 22, 1), ridge(306, 18, 5), ridge(212, 16, 9)
    for y, dark in ((far, .55), (mid, .75), (near, .9), (ridge(128, 11, 12), .6)):
        line(y, dark)
    for i in range(90):                                  # the woods: hatching under a ridge
        c = int(r.uniform(90, 430) if i < 55 else r.uniform(640, 930))
        top = (far if i < 55 else mid)[c]
        for k in range(int(r.uniform(14, 34))):
            q = int(top) - k
            ink[q, min(wide - 1, c + k // 3):c + k // 3 + 2] = .5
    for c, w, h in ((560, 30, 17), (606, 22, 13), (240, 28, 16), (820, 34, 19)):       # houses
        y = int(mid[c])
        ink[y:y + h, [c, c + w]] = ink[[y, y + h], c:c + w] = .9
        for k in range(w // 2):
            ink[y + h + k * 2 // 3, [c + k, c + w - k]] = .9
    road = 512 + 120 * np.sin(np.arange(60, 290) / 62.0)
    for y, c in zip(range(60, 290), road):
        ink[y, int(c):int(c) + 2] = ink[y, int(c + 26 - y / 15):int(c + 26 - y / 15) + 2] = .6
    for i, c in enumerate(np.linspace(38, wide - 40, 11)):                              # the degrees
        ink[40:462, int(c)] = np.maximum(ink[40:462, int(c)], .30)
        ink[452:474, int(c):int(c) + 3] = .9
    ink[[40, 41, 472, 473]] = .8
    for c, y in ((250, 282), (575, 292), (700, 190), (835, 330), (430, 150), (130, 190)):       # the aiming points
        rows, columns = np.mgrid[0:high, 0:wide]
        d = np.hypot(rows - y, columns - c)
        ink[abs(d - 13) < 1.6] = .95
        ink[y - 7:y + 8, c:c + 2] = .95
    image = bpy.data.images.new('landscape', wide, high, float_buffer=True, is_data=True)
    image.pixels.foreach_set(np.repeat(ink[..., None], 4, 2).ravel())
    return image


def sketch(image, name):
    g = base.Nodes(name)
    big, fine = g.noise(.012, 3), g.noise(.3, 3, .6, off=3)
    colour = g.mix(g.add(g.mul(big, .7), g.mul(fine, .3)), (.47, .43, .33), (.66, .62, .51))
    angle = g.mul(g.op('ARCTAN2', g.y, g.mul(g.x, -1.0)), 57.29578)
    u = g.add(.5, g.mul(angle, -.5 / SKETCH[0]))
    v = g.op('DIVIDE', g.op('SUBTRACT', g.z, SKETCH[1]), SKETCH[2] - SKETCH[1])
    at = g.node('ShaderNodeCombineXYZ')
    g.put(at.inputs[0], u)
    g.put(at.inputs[1], v)
    drawn = g.node('ShaderNodeTexImage', image=landscape(), extension='CLIP')
    g.put(drawn.inputs[0], at.outputs[0])
    colour = g.mix(g.mul(drawn.outputs[0], g.step(g.nx, .3, -.3), .85), colour, (.040, .036, .050))
    colour = g.mix(g.mul(g.step(g.noise(.022, 3, .6, 71), .62, .8), .35), colour, (.30, .25, .15))
    return g.finish(image, colour, .04, .55, 60)


def paint(image, name, dark, light, bare=(.130, .122, .108), wear=0.0, dust=base.DUST):
    """Oil paint kept in a clean room: chipped at the edges only, a little dust above and grease in the corners."""
    g = base.Nodes(name)
    big, mid, fine = g.noise(.010, 3), g.noise(.045, 4, off=7), g.noise(.26, 3, .6, off=3)
    edge, corner = g.less(g.open(1.8, inside=True)), g.less(g.open(18))
    colour = g.mix(g.add(g.mul(big, .55), g.mul(mid, .45)), dark, light)
    colour = g.mix(g.mul(g.step(g.noise((.05, .05, .006), 4, .6, 27), .55, .85), .22), colour, tuple(.55 * v for v in dark))      # run down
    rubbed = g.add(g.mul(g.step(edge, .10, .5), .60), g.about(mid, .60), g.about(fine, .36), g.about(big, .5), wear)
    colour = g.mix(g.mul(g.step(rubbed, .24, .5), .30), colour, tuple(min(1, 1.35 * v) for v in light))
    chips = g.mul(g.step(g.noise(.10, 3, .62, 41), .79, .85), g.step(g.noise(.013, 2, .5, 43), .48, .70))
    worn = g.most(g.step(rubbed, .52, .64), chips)
    colour = g.mix(g.mul(worn, .85), colour, g.mix(g.step(fine, .35, .65), (.050, .033, .024), tuple(.45 * v for v in bare)))
    steel = g.mul(g.step(rubbed, .66, .80), .8)
    colour = g.mix(steel, colour, bare)
    above, dirt = g.mul(g.step(g.nz, .5, .95), g.step(mid, .5, 1.1), .18), g.mul(g.step(g.add(corner, g.about(mid, .5)), .34, .85), .55)
    colour = g.mix(above, colour, dust)
    colour = g.mix(dirt, colour, base.GRIME)
    if g.wanted != 'colour':
        g.note(primer=worn, bare=steel, dull=g.add(above, dirt), relief=g.add(g.mul(chips, -.12), g.mul(mid, .12), g.mul(fine, .03)))
    return g.finish(image, colour, .10)


def fat(image, name):
    """The ribbed hose: painted cloth and wire, light on the ridges."""
    g = base.Nodes(name)
    mid, fine = g.noise(.05, 4, off=7), g.noise(.4, 3, .6, off=3)
    colour = g.mix(g.add(g.mul(mid, .6), g.mul(fine, .4)), (.020, .019, .018), (.046, .043, .039))
    corner = g.less(g.open(9))
    colour = g.mix(g.mul(g.less(g.step(corner, .05, .35)), g.step(mid, .4, .8), .5), colour, (.088, .080, .068))
    dirt = g.mul(g.step(corner, .3, .8), .7)
    colour = g.mix(dirt, colour, (.008, .0075, .007))
    g.note(dull=dirt)
    return g.finish(image, colour, .10, .30, 50)


GREY = dict(dark=(.235, .262, .262), light=(.345, .375, .368))
OLIVE = dict(dark=(.062, .053, .024), light=(.110, .094, .046))
MAKE = dict(base.MAKE)
MAKE.update({
    'GunBlack': lambda i, n: base.black(i, n, patina=.20, text=True),
    'BarrelBlack': lambda i, n: base.black(i, n, (.015, .0145, .0145), (.036, .034, .033), wear=.05, patina=.40),
    'GripWood': lambda i, n: wooden.wood(i, n, (.046, .022, .011), (.118, .056, .027), (.170, .092, .048)),
    'GreyPaint': lambda i, n: paint(i, n, **GREY),
    'BoxPaint': lambda i, n: paint(i, n, wear=.06, **OLIVE),
    'ScopePaint': lambda i, n: paint(i, n, (.058, .054, .028), (.098, .090, .049), wear=.03),
    'BrightSteel': lambda i, n: base.metal(i, n, (.120, .115, .108), (.240, .230, .215), (.030, .026, .020), .2),
    'BeltSteel': lambda i, n: base.metal(i, n, (.070, .066, .060), (.150, .142, .130), (.022, .019, .015), .18),
    'Glass': lambda i, n: base.metal(i, n, (.010, .014, .024), (.022, .032, .052), (.006, .008, .012), .5),
    'Rubber': lambda i, n: base.metal(i, n, (.012, .0118, .0112), (.026, .025, .024), (.006, .006, .006), .06),
    'Hose': fat,
    'Sketch': sketch,
})


def bake(objects, size, samples=16):
    base.base.MAKE.update(MAKE)
    return base.base.bake(objects, size, samples)
