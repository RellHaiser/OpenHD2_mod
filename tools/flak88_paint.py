"""The 8.8 cm Flak 36's paint: sand for the desert, dark grey for Europe, whitewash and snow over the grey for the winter, as the 2 cm Flak 38's
(flak38_paint.py), and the dark yellow of 1943 for the guns that stand in the game's missions. Used by build_flak88.py."""
import math

import flak38_paint as f
import lefh18_paint as snow
import pak40_paint as p

YELLOW, YELLOW_LIGHT = (.176, .140, .068), (.300, .246, .132)
SOOT = (3780, 3960)
# The dials' hands and marks: middle (x, z), the marks' inner and outer radius, their number round, millimetres. (tools/flak88_source.py: `dials`, `quadrant`)
DIALS = (((-165, 1369), 48, 67, 40), ((-25, 1369), 48, 67, 60), ((170, 1346), 34, 48, 36), ((270, 1346), 34, 48, 48), ((-580, 1585), 424, 446, 240))


def dial(image, name):
    """Black faces with pale marks and a hand; those that look up stay plain."""
    g = p.Nodes(name)
    fine, mid = g.noise(.11, 3), g.noise(.02, 4, off=7)
    colour = g.mix(fine, (.010, .010, .011), (.026, .026, .027))
    aside = g.step(g.op('ABSOLUTE', g.ny), .7, .9)
    for i, ((x, z), r0, r1, n) in enumerate(DIALS):
        u, v = g.add(g.x, -float(x)), g.add(g.z, -float(z))
        r, turn = g.op('POWER', g.add(g.mul(u, u), g.mul(v, v)), .5), g.op('ARCTAN2', v, u)
        width = min(.24, 1.6 / (2 * math.pi * r1 / n))
        marks = g.step(g.op('ABSOLUTE', g.op('SUBTRACT', g.op('FRACT', g.add(g.mul(turn, n / (2 * math.pi)), 10.0)), .5)), .5 - width, .5 - .5 * width)
        ring = g.mul(g.step(r, r0 - .6, r0 + .6), g.step(r, r1 + .6, r1 - .6))
        on = g.mul(marks, ring)
        if n < 100:                                          # the hand
            a = 1.1 + 1.7 * i
            along, off = g.add(g.mul(u, math.cos(a)), g.mul(v, math.sin(a))), g.add(g.mul(u, -math.sin(a)), g.mul(v, math.cos(a)))
            on = g.most(on, g.mul(g.step(g.op('ABSOLUTE', off), 3.0, 2.0), g.step(along, -8, -6), g.step(along, r0 + 2, r0)))
        else:                                                # the quadrant, which the dials are not far from
            on = g.mul(on, g.step(g.x, -290, -300))
        colour = g.mix(g.mul(on, aside, g.step(mid, .15, .35)), colour, (.50, .49, .44))
    return g.finish(image, colour, .14)


def make(dark, light, cover=None, low=None, metal=None, around=lambda m: m):
    own = f.make(dark, light, cover=cover, low=low, metal=metal, around=around, soot=SOOT)
    own.update({'LowPaint': around(lambda i, n: p.paint(i, n, dark, light, mud=(230, 20), wear=.03, cover=low or cover)),
                'Barrel': around(lambda i, n: p.paint(i, n, dark, light, soot=SOOT, wear=.01, cover=cover)),
                'Wood': around(lambda i, n: p.steel(i, n, (.050, .020, .013), (.110, .050, .032), (.022, .012, .008), .10)),
                'Dial': dial})
    return own


COATS = {'d': make(f.SAND, f.SAND_LIGHT, cover=f.patches, around=f.in_sand),
         'e': make(f.GREY, f.GREY_LIGHT),
         'w': make(f.GREY, f.GREY_LIGHT, cover=snow.winter(.80), low=snow.winter(.70), metal=snow.winter(.02)),
         'y': make(YELLOW, YELLOW_LIGHT)}
bake = p.bake
