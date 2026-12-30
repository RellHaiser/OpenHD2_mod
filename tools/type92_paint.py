"""The Type 92's paint: blacked steel worn brown, the olive tripod, wooden grips, the strip and its rounds, after the Breda M37's (breda37_paint.py). Used by build_type92.py."""
import breda37_paint as base

base.TEXT = ('\u4e5d\u4e8c\u5f0f\u91cd\u6a5f\u95a2\u9283   No. 6382',)
base.PLACE = (-287.0, -426.0, -23.0, 16.0)   # on the receiver's left side: source x from left to right as one reads it, z from below

base.base.SURFACE.update({'CoverBrown': (.28, .34), 'GripWood': (.14, .30), 'KnobWood': (.14, .30), 'StripSteel': (.42, .42)})
base.base.TINT['StripSteel'] = base.base.TINT['Brass']
ROUNDED = base.ROUNDED


def wood(image, name, dark, light, bare):
    """Oiled wood with its grain along z, dark where hands held it."""
    g = base.Nodes(name)
    mid, fine = g.noise(.05, 4, off=7), g.noise(.4, 3, .6, off=3)
    grain = g.noise((.42, .42, .035), 4, .62, 21)
    colour = g.mix(g.add(g.mul(grain, .7), g.mul(mid, .3)), dark, light)
    colour = g.mix(g.mul(g.step(g.noise((.9, .9, .05), 3, .6, 51), .60, .74), .55), colour, tuple(.45 * v for v in dark))
    edge, corner = g.less(g.open(2.5, inside=True)), g.less(g.open(8))
    colour = g.mix(g.mul(g.step(g.add(edge, g.about(mid, .5)), .25, .6), .45), colour, bare)
    dirt = g.mul(g.step(g.add(corner, g.about(mid, .5)), .34, .85), .6)
    colour = g.mix(dirt, colour, base.GRIME)
    if g.wanted != 'colour':
        g.note(dull=dirt, relief=g.mul(grain, .05))
    return g.finish(image, colour, .13, .30, 60)


GREEN = dict(dark=(.037, .046, .024), light=(.071, .083, .046))
MAKE = dict(base.MAKE)
MAKE.update({
    'GunBlack': lambda i, n: base.black(i, n, patina=.35, text=True),
    'BarrelBlack': lambda i, n: base.black(i, n, (.015, .0145, .0145), (.036, .034, .033), wear=.05, patina=.40),
    'CoverBrown': lambda i, n: base.black(i, n, (.021, .0165, .0135), (.046, .036, .028), wear=.08, patina=.55),
    'GripWood': lambda i, n: wood(i, n, (.040, .019, .010), (.105, .052, .026), (.150, .082, .042)),
    'KnobWood': lambda i, n: wood(i, n, (.110, .056, .020), (.230, .130, .050), (.300, .190, .085)),
    'MountPaint': lambda i, n: base.green(i, n, mud=False, **GREEN),
    'TripodPaint': lambda i, n: base.green(i, n, mud=(-790, -905), **GREEN),
    'StripSteel': lambda i, n: base.metal(i, n, (.085, .066, .034), (.170, .134, .070), (.030, .023, .013)),
})


def bake(objects, size, samples=16):
    base.base.MAKE.update(MAKE)
    return base.base.bake(objects, size, samples)
