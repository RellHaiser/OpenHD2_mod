"""The leFH 18/40's paint, in the game's green and as a whitewashed gun in the snow. The way it is made is pak40_paint.py's. Used by build_lefh18.py."""
import pak40_paint as p

GREEN, GREEN_LIGHT = (.066, .071, .042), (.118, .124, .078)
WASH, WASH_LIGHT = (.36, .365, .35), (.60, .605, .60)
SNOW, SNOW_SHADE = (.76, .79, .83), (.52, .56, .62)
MUD, SOOT = (520, 110), (1960, 2060)


def winter(share):
    """Whitewash put on with a brush, rubbed off where the gun is handled, and snow on what looks up and low down. `share`: how much of the wash is left."""
    def cover(g, colour, edge, corner):
        big, mid, fine = g.noise(.0032, 3, off=83), g.noise(.013, 4, .66, off=87), g.noise(.16, 3, .6, off=89)
        brush = g.noise((.050, .050, .0055), 4, .6, 91)
        left = g.add(g.mul(big, .52), g.mul(mid, .30), g.mul(brush, .26), g.mul(fine, .12), g.mul(edge, -.85), g.mul(corner, .10))
        wash = g.step(left, .70 - .40 * share, 1.02 - .40 * share)
        wash = g.mul(wash, .90)
        colour = g.mix(wash, colour, g.mix(g.add(g.mul(fine, .5), g.mul(brush, .5)), WASH, WASH_LIGHT))
        colour = g.mix(g.mul(g.step(g.noise((.06, .06, .0035), 3, .6, 53), .62, .88), g.step(g.op('ABSOLUTE', g.nz), .75, .35), .35), colour, (.10, .085, .060))
        lying = g.mul(g.step(g.nz, .50, .86), g.step(g.add(g.mul(big, .55), g.mul(mid, .45), g.mul(corner, .30)), .40, .60))
        low = g.mul(g.step(g.add(g.z, g.mul(mid, 260), g.mul(fine, 60)), 420, 150), g.step(g.add(mid, g.mul(corner, .6)), .42, .70))
        lies = g.op('MAXIMUM', lying, low)
        if g.wanted != 'colour':
            g.note(wash=wash, snow=lies, relief=g.add(g.mul(wash, .12), g.mul(lies, g.add(2.0, g.mul(mid, 1.5), g.mul(fine, .25)))))
        return g.mix(lies, colour, g.mix(g.add(g.mul(mid, .6), g.mul(fine, .4)), SNOW_SHADE, SNOW))
    return cover


def frost(g, colour, edge, corner):
    """Snow in the tyres' groove and in patches."""
    mid, fine = g.noise(.011, 4, .66, off=87), g.noise(.16, 3, .6, off=89)
    lies = g.mul(g.step(g.add(mid, g.mul(corner, .75), g.mul(fine, .2)), .78, 1.10), .85)
    g.note(snow=lies)
    return g.mix(lies, colour, g.mix(fine, SNOW_SHADE, SNOW))


def make(cover=None, low=None, tyre=None):
    return {**p.MAKE,
            'PakPaint': lambda i, n: p.paint(i, n, GREEN, GREEN_LIGHT, cover=cover),
            'Barrel': lambda i, n: p.paint(i, n, GREEN, GREEN_LIGHT, soot=SOOT, wear=.01, cover=cover),
            'LowPaint': lambda i, n: p.paint(i, n, GREEN, GREEN_LIGHT, mud=MUD, wear=.02, cover=low or cover),
            'Rubber': lambda i, n: p.rubber(i, n, tyre)}


COATS = {'g': make(), 'w': make(winter(.80), winter(.70), frost)}         # by the letter in the textures' names
bake = p.bake
