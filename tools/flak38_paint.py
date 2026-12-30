"""The 2 cm Flak 38's paint: sand for the desert, dark grey for Europe, whitewash and snow over the grey for the winter. The way it is made is
pak40_paint.py's; the snow is lefh18_paint.py's. Used by build_flak38.py and build_flakvierling.py."""
import lefh18_paint as snow
import pak40_paint as p

SAND, SAND_LIGHT = (.228, .162, .087), (.360, .268, .156)
GREY, GREY_LIGHT = (.030, .032, .0355), (.064, .068, .073)
BLACK, BLACK_LIGHT = (.012, .012, .013), (.034, .034, .036)
SOOT = (1840, 1960)


def in_sand(make):
    """The dust and the dirt are sand there, too."""
    def made(image, name):
        kept = p.DUST, p.MUD, p.GRIME
        p.DUST, p.MUD, p.GRIME = (.44, .335, .205), (.33, .245, .145), (.060, .042, .025)
        try:
            return make(image, name)
        finally:
            p.DUST, p.MUD, p.GRIME = kept
    return made


def patches(g, colour, edge, corner):
    """The second colour of 1942, grey-green, thinly sprayed in large patches and mostly weathered."""
    where, fine = g.noise(.0052, 3, .5, off=61), g.noise(.05, 3, .6, off=67)
    return g.mix(g.mul(g.step(g.add(where, g.about(fine, .12)), .60, .68), .42), colour, g.mix(fine, (.085, .080, .046), (.150, .140, .085)))


def floor(image, name, dark, light, cover=None):
    """The turntable's plate: rows of small diamonds, trodden bare, dirt between them."""
    g = p.Nodes(name)
    mid, fine = g.noise(.010, 4, .6, off=7), g.noise(.13, 3, .6, off=3)
    corner = g.less(g.open(38))
    u, v = g.mul(g.add(g.x, g.y), 1 / 17.0), g.mul(g.add(g.x, g.mul(g.y, -1.0)), 1 / 17.0)
    cell = lambda a: g.op('ABSOLUTE', g.op('SUBTRACT', g.op('FRACT', g.add(a, 400.0)), .5))      # noqa: E731
    knob = g.mul(g.step(g.op('MAXIMUM', cell(u), cell(v)), .37, .27), g.step(g.nz, .6, .9))
    colour = g.mix(g.add(g.mul(mid, .6), g.mul(fine, .4)), tuple(.55 * c for c in dark), tuple(.62 * c for c in light))
    trodden = g.step(g.add(mid, g.about(fine, .5)), .42, .70)
    colour = g.mix(g.mul(knob, .85), colour, g.mix(trodden, light, (.21, .20, .18)))
    dirt = g.mul(g.step(g.add(mid, g.mul(corner, .7)), .50, .95), .60)
    colour = g.mix(dirt, colour, p.MUD)
    if g.wanted != 'colour':
        g.note(bare=g.mul(knob, trodden, .6), dull=dirt, relief=g.mul(knob, .9))
    if cover:
        colour = cover(g, colour, 0.0, corner)
    return g.finish(image, colour, .08)


def net(image, name, dark, light):
    g = p.Nodes(name)
    fine = g.noise(.08, 3, .6, off=3)
    return g.finish(image, g.mix(fine, dark, light), .05)


def make(dark, light, cover=None, low=None, metal=None, string=((.085, .076, .050), (.150, .135, .092)), around=lambda f: f, soot=SOOT):
    def black(**more):
        return around(lambda i, n: p.paint(i, n, BLACK, BLACK_LIGHT, bare=(.17, .165, .16), primer=(.045, .044, .044), wear=-.02, cover=metal, **more))
    own = {'FlakPaint': lambda i, n: p.paint(i, n, dark, light, cover=cover),
           'LowPaint': lambda i, n: p.paint(i, n, dark, light, mud=(250, 40), wear=.03, cover=low or cover),
           'Floor': lambda i, n: floor(i, n, dark, light, metal and snow.winter(.25)),
           'Net': lambda i, n: net(i, n, *string),
           'Pad': lambda i, n: p.steel(i, n, (.016, .015, .014), (.036, .034, .031), (.055, .050, .042), .05)}
    return {**p.MAKE, **{k: around(v) for k, v in own.items()}, 'GunSteel': black(), 'Barrel': black(soot=soot)}


def coats(soot=SOOT):
    """By the letter in the textures' names. `soot`: where the barrel is blackened, in millimetres."""
    return {'d': make(SAND, SAND_LIGHT, cover=patches, string=((.20, .155, .095), (.32, .255, .165)), around=in_sand, soot=soot),
            'e': make(GREY, GREY_LIGHT, soot=soot),
            'w': make(GREY, GREY_LIGHT, cover=snow.winter(.80), low=snow.winter(.70), metal=snow.winter(.02), string=((.20, .20, .19), (.42, .43, .44)),
                      soot=soot)}


COATS = coats()
bake = p.bake
