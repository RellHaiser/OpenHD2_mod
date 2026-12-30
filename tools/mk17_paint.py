"""The paint of the PT boats' twin .50 in the Arctic: the boat's blue-grey, black guns, frost and snow. The way it is made is pak40_paint.py's. Used by build_mk17.py."""
import pak40_paint as p

p.SURFACE['Cartridge'] = p.SURFACE['Brass']
p.TINT['Cartridge'] = p.TINT['Brass']
p.SURFACE['Canvas'] = (.04, .06)

GREY, GREY_LIGHT = (.060, .067, .083), (.112, .123, .148)
BLACK, BLACK_LIGHT = (.013, .013, .0145), (.036, .036, .039)
SNOW, SNOW_SHADE, RIME = (.74, .77, .81), (.47, .51, .57), (.42, .46, .52)


def icy(snow, rime):
    """Snow on what looks up and in the corners, rime in patches. `snow`, `rime`: how much, 0..1."""
    def cover(g, colour, edge, corner):
        big, mid, fine = g.noise(.0042, 3, off=83), g.noise(.016, 4, .66, off=87), g.noise(.17, 3, .6, off=89)
        breath = g.add(g.mul(big, .45), g.mul(mid, .40), g.mul(fine, .22), g.mul(corner, .22), g.mul(edge, -.25))
        hoar = g.mul(g.step(breath, .92 - .50 * rime, 1.20 - .50 * rime), .72)
        colour = g.mix(hoar, colour, g.mix(fine, tuple(.6 * v for v in RIME), RIME))
        heap = g.add(g.mul(big, .45), g.mul(mid, .45), g.mul(corner, .38), g.mul(fine, .10))
        lying = g.mul(g.step(g.nz, .45, .85), g.step(heap, .86 - .52 * snow, .98 - .52 * snow))
        nook = g.mul(g.step(g.nz, -.35, .2), g.step(g.add(corner, g.about(mid, .7)), 1.02 - .30 * snow, 1.20 - .30 * snow))
        lies = g.most(lying, nook)
        if g.wanted != 'colour':
            g.note(wash=hoar, snow=lies, relief=g.mul(lies, g.add(1.2, g.mul(mid, 1.2), g.mul(fine, .2))))
        return g.mix(lies, colour, g.mix(g.add(g.mul(mid, .6), g.mul(fine, .4)), SNOW_SHADE, SNOW))
    return cover


def tub_ice(g, colour, edge, corner):
    """As the boat is: ice hanging down from the tub's rim, and snow against its foot (the lid is at z = -318)."""
    colour = icy(1.05, .95)(g, colour, edge, corner)
    place, drawn = g.p, g.node('ShaderNodeCombineXYZ')
    for socket, v in zip(drawn.inputs, (g.x, g.y, g.mul(g.z, .10))):
        g.put(socket, v)
    g.p = drawn.outputs[0]
    streak = g.noise(.030, 4, .62, off=95)
    g.p = place
    mid = g.noise(.012, 4, .62, off=97)
    hanging = g.step(g.add(streak, g.mul(g.z, 1 / 520)), .44, .50)               # shorter or longer from place to place
    foot = g.step(g.add(mid, g.mul(g.add(g.z, 318), -1 / 260)), .30, .38)
    ice = g.mix(g.noise(.09, 3, .6, off=99), SNOW_SHADE, SNOW)
    lies = g.mul(g.most(hanging, foot), .92)
    if g.wanted != 'colour':
        g.note(snow=lies, relief=g.mul(lies, g.add(2.0, g.mul(mid, 1.5), g.mul(streak, g.step(g.op('ABSOLUTE', g.nz), .8, .3), 1.5))))
    return g.mix(lies, colour, ice)


def cartridge(image, name):
    """Brass, from its neck on the bullet's copper, with a black tip."""
    g = p.Nodes(name)
    mid, fine = g.noise(.03, 4, off=7), g.noise(.2, 3, .6, off=3)
    brass = g.mix(g.add(g.mul(mid, .6), g.mul(fine, .4)), (.24, .155, .050), (.42, .295, .105))
    copper = g.mix(g.add(g.mul(mid, .6), g.mul(fine, .4)), (.20, .080, .034), (.34, .150, .068))
    tip = g.step(g.x, 57, 58)
    colour = g.mix(g.step(g.x, 30, 31.5), brass, g.mix(tip, copper, (.018, .018, .019)))
    g.note(primer=tip)
    return g.finish(image, g.mix(g.step(g.op('ABSOLUTE', g.add(g.x, 65.5)), 1.4, .6), colour, (.05, .032, .012)), .2)


MAKE = {**p.MAKE,
        'NavyGrey': lambda i, n: p.paint(i, n, GREY, GREY_LIGHT, cover=icy(.42, .34)),
        'TubPaint': lambda i, n: p.paint(i, n, GREY, GREY_LIGHT, wear=.02, cover=tub_ice),
        'TubFloor': lambda i, n: p.paint(i, n, tuple(.6 * v for v in GREY), GREY, wear=.05, cover=icy(.70, .45)),
        'GunSteel': lambda i, n: p.paint(i, n, BLACK, BLACK_LIGHT, bare=(.17, .17, .175), primer=(.050, .050, .054), wear=-.02, cover=icy(.10, .06), uneven=.25),
        'Pad': lambda i, n: p.steel(i, n, (.012, .012, .012), (.028, .027, .026), (.050, .050, .048), .05),
        'Cartridge': cartridge,
        'Canvas': lambda i, n: p.paint(i, n, (.110, .105, .080), (.185, .175, .135), bare=(.30, .29, .24), primer=(.07, .066, .05), wear=-.05, cover=icy(.80, .45)),
        'RedLabel': lambda i, n: p.steel(i, n, (.24, .018, .014), (.36, .035, .026), (.12, .02, .015), .05)}


def bake(objects, size):
    return p.bake(objects, size, make=MAKE)
