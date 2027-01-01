"""Builds the Panzerkampfwagen VI Tiger Ausf. E: new meshes and textures on the game's own frames, for its three tanks and their wrecks.

    SCULTA_EXE=.../sculta blender -b --factory-startup -P tools/build_tiger_e.py -- --game MODELS --out DIR [--tank europe] [--stage body,turret,mech,far,wreck,model]
                                                                                    [--draft] [--shape] [--repaint]

--game    the unpacked game's models: La_tiger, La_tigerEv, la_tigerW and what belongs to them. Frames, names, seats and driving stay the game's
--tank    africa (La_tiger, Tunisia 1943), europe (La_tigerEv, late 1943) or winter (la_tigerW, the same under whitewash)
--out     gets Models/<model>.4ds, c<model>.4ds (wreck), DM<model>.4ds (hit zones), s<model>.6ds (shadow) and Maps/<name>.bmp (hull), ..t.bmp (turret), ..m.bmp (wheels, small things),
          ..l.bmp (levels 1 to 3), ..k.bmp and ..h.bmp (the tracks: solid, with holes), c<name>.bmp and cla_tigerk/h.bmp; _normal.dds for hull, turret, m and k, _specular.dds of half their size for the same
The other options are those of build_panzer3.py, which does the work: here are only this tank's names, its frames and how its pieces are laid out.

The game's tank carries its turret half a metre too far back. Here it stands where it belongs, and with it go its cameras, its hit zones and its shadow.
The shape is in tiger_source.py, tiger_parts.py and tiger_tracks.py, the paint in tiger_paint.py. docs/Vehicle_Pipeline.md explains the steps.
"""
import math
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np                  # noqa: E402
from mathutils import Matrix        # noqa: E402

import build_panzer3 as e           # noqa: E402  (first: it sets up the tables of build_tiger and build_jeep)
import build_jeep as j              # noqa: E402
import build_tiger as t             # noqa: E402
import hd2_4ds as h                 # noqa: E402
import paint                        # noqa: E402
import tiger_paint as colours       # noqa: E402
import tiger_parts as plan          # noqa: E402
import tiger_source as shape        # noqa: E402
import tiger_tracks as tracks       # noqa: E402
from build_panzer3j import dome, face_on, planes      # noqa: E402  (what else that file sets, this one sets anew)

M = 1e-3
AHEAD = 0.5                                             # so far the turret moves
e.shape, e.plan, e.tracks, e.colours = shape, plan, tracks, colours
t.shape, t.tracks = shape, tracks
e.WRECK = 'cla_tiger'
e.TANKS = {'africa': ('La_tiger', 'La_tiger', 'tigeraf', colours.AFRICA, 'early'),
           'europe': ('La_tigerEv', 'La_tigerEv', 'tigerev', colours.EUROPE, ''),
           'winter': ('la_tigerW', 'la_tigerW', 'tigerwi', colours.WINTER, 'winter')}
# What one sees from the seats, the driver's wheel: the game's own
t.KEPT = e.KEPT = ('VIEW00', 'Torus01', 'ChamferBox01', 'VIEW01', 'Zamerovac01', 'VIEW02', 'Zamerovac02', 'VIEW03', 'ChamferBox03', 'SWHEEL')
t.STRIPS = e.STRIPS = {'STRIPR00': 1, 'STRIPL00': -1}
e.TURNING = colours.TURRET
e.SURFACE, j.SMALLER = True, 1
j.SURFACES = j.BODY, t.TURRET, j.MECH
j.MOVING = shape.WHEELS
EARLY = '--tank' not in sys.argv or 'africa' in sys.argv      # the tank of Tunisia


def each(frames, pieces):
    return ['%s__%s' % (f, p) for f in (frames.split() if isinstance(frames, str) else frames) for p in pieces.split()]


def unrolled(o):
    """A layout for what is bent round the turret's axis: the walls and the bin's back in strips along their way round, one for each side, and every other plane as it is. Numbers are painted across."""
    planes(o)
    me, uv = o.data, o.data.uv_layers.active.data
    P = np.array([v.co for v in me.vertices])                       # (Blender's: ahead, left, up)
    P[:, 0] -= shape.AXIS * M
    P[:, 1] -= j.AWAY * np.round(P[:, 1].mean() / j.AWAY)
    t0, turn = float(np.arctan2(shape.SIDEWAY[0], shape.SIDEWAY[2])), np.arctan2(np.abs(P[:, 1]), P[:, 0])
    r = shape.R * M if o['part'] == 'vez__walls' else 1.468
    way = np.where(turn > t0, r * turn, r * t0 - (P[:, 0] - r * np.cos(t0)) / np.sin(t0))
    for f in me.polygons:
        n, q = f.normal, P[list(f.vertices)]
        mid = q.mean(0)
        flat = abs(n[2]) < 0.3 and n[0] < 0.95
        if flat and (o['part'] == 'vez__walls' or (n[0] * mid[0] + n[1] * mid[1]) / math.hypot(mid[0], mid[1]) > 0.97 and mid[0] < -1.2):
            left = mid[1] > 0
            for l in f.loop_indices:
                i = me.loops[l].vertex_index
                uv[l].uv = (way[i] - 60.0 * (1 + left), P[i, 2])


SKIRTS = [n for k in (1, -1) for n, _, _ in plan.SKIRTS[k]]
FLAPS = 'Object03 Mesh01'
# plates: every face is lit by itself
t.FLAT = ('upper', 'sides', 'frontplate', 'rearplate', 'tub', 'cheeks', 'guards', 'skirt', 'binlids', 'enginehatch', 'gridframes', 'vanes', 'roofbox', 'cappads', 'coaming')
# small enough to share their corners' normals: a third of the vertices
j.ROUND = tuple(each('telo', 'drivebolts guardscrews balllugs lampbolts nosebolts pins shackles shackleeyes hatchhandles hatchbolts fanbolts roofbolts domebolts deckhandles hatchscrews gridbolts reardomehinge decklifts rope '
                             'ropeeyes ropebolts thinrope thinhooks rodends rodbolts roofclamps toolclamps glacishandles aerialbolts rearbolts filterbolts jackgear hosebands welds rearwelds lampwires convoywire step cutters')
                + each('vez', 'welds roofbolts lidbolts fanclips eyes portbolts smokebolts smokewires escapebolts escapehandle pistolbolts linkhooks') + each('Cylinder05', 'drumbolts drumweld lidhandle')
                + each(SKIRTS, 'skirtbolts') + each(FLAPS, 'flapbolts') + each('Mesh02', 'shieldbolts lidbolts coverbolts') + each('Box01', 'screws rail') + each('Barr01', 'collarbolts')
                + ['BARREL02_00__brakescrews'] + each('WHO WHI SPR IDL', 'bolts'))
j.SHARP = 61
j.LAYOUTS = {x: face_on for x in j.ROUND}
j.LAYOUTS.update({x: face_on for x in each('telo', 'arms bumps noselinks nosebar nosebrackets hinges guardribs lampfeet shovelblade hatchhinges enginehinges caphandles ropeclamps rodclamps shafts rods heads boxstraps boxlocks '
                                           'gridhinges vanes hitch convoy convoyglass jack jackfeet filterplates filterbands hosestraps roofstrips skirtrail')
                  + each('vez', 'links lidfittings binfittings binbrackets smokearms smoketubes escapehinge scopeblock scopeglass portslits roofstrips') + each('Cylinder05', 'arm lidarm glasses') + each(SKIRTS, 'skirtribs')
                  + each(FLAPS, 'flapribs flaphinges') + each('Mesh02', 'shieldfeet') + each('Box04 Box06', 'scopeblock glass') + ['BARREL01_00__jacket', 'BARREL01_00__sleeve']})
j.LAYOUTS.update({x: dome(1, True) for x in each('WHO WHI', 'tyres dish middle inner') + each('SPR', 'rings spokes ribs drum hub') + each('IDL', 'disc hub ribs drum')})
j.LAYOUTS.update({x: dome(1) for x in ('telo__drives', 'telo__lastdish', 'telo__lasttyres', 'telo__lastwheel')})
j.LAYOUTS.update({x: dome(2) for x in each('telo', 'hatches fan dome caps reardome rearcap aerialfoot') + each('vez', 'fan charger') + each('Cylinder05', 'lid rail')})
j.LAYOUTS.update({x: dome(0) for x in each('telo', 'ball lampglass') + each('Barr01', 'collars holes eyes')})
j.LAYOUTS.update({x: planes for x in each('telo', 'upper sides frontplate rearplate tub cheeks guards enginehatch gridframes gridwells intakes outlets roofbox cappads domestar starter')
                  + each('vez', 'binlids binribs coaming lid') + each(SKIRTS, 'skirt') + each(FLAPS, 'flap') + ['Mesh02__coverflange', 'Barr01__plate', 'Box01__block']})
j.LAYOUTS.update({x: unrolled for x in each('vez', 'walls bin binstraps')})
e.SMALL = tuple('drives drivebolts arms bumps hinges guardscrews balllugs lampfeet lampbolts lamps toolclamps glacishandles nosebar nosebrackets nosebolts step pins shackles shackleeyes hatchhandles hatchhinges hatchbolts fanbolts '
                'roofbolts domebolts domestar enginehinges deckhandles hatchscrews gridbolts gridhinges caphandles reardomehinge decklifts ropeclamps ropebolts thinhooks rodclamps rodbolts roofclamps aerialfoot aerialbolts '
                'hitch rearbolts convoy filterbolts filterplates filterbands hosestraps jack jackfeet jackgear welds rearwelds skirtbolts skirtribs flapbolts flaphinges flapribs shieldbolts shieldfeet coverbolts boxlocks'.split())
e.LOST = tuple('lampwires lampglass glass scopeglass glasses hoses hosebands hosestraps shovelhandle rods shafts boxstraps thinrope convoywire convoyglass smokewires aerialrubber'.split())
j.TEXELS = {**{x: 0.5 for x in j.ROUND if '__' in x and not x.startswith(('WH', 'SPR', 'IDL'))},
            **{x: 0.5 for x in each('telo', 'arms bumps nosebar nosebrackets hinges guardribs lampfeet ropeclamps rodclamps rods shafts gridhinges filterplates filterbands jackfeet skirtrail lastdish') + each('vez', 'binbrackets smokearms')
               + each(FLAPS, 'flapribs flaphinges') + each(SKIRTS, 'skirtribs')},
            **{x: 0.3 for x in ('telo__gridwells', 'telo__ballport', 'telo__starterport', 'telo__lastwheel', 'telo__lasttyres', 'Mesh02__outlets', 'Mesh02__pipemouths', 'vez__ring', 'vez__smokemouths', 'BARREL02_00__brakebore', 'BARREL02_00__bore',
                                'Cylinder05__inside', 'Box01__slit')},
            'telo__tub': 0.45, 'telo__cheeks': 0.7, 'telo__drives': 0.45, 'telo__vanes': 0.55, 'telo__noselinks': 0.7, 'vez__links': 0.7, 'telo__hoses': 0.7, 'telo__filters': 0.7, 'Mesh02__mufflers': 0.6, 'Mesh02__shields': 0.8,
            'WHO__middle': 0.4, 'WHO__inner': 0.35, 'WHI__middle': 0.4, 'WHI__inner': 0.35, 'WHO__tyres': 0.7, 'WHI__tyres': 0.6, 'WHO__dish': 1.3, 'WHI__dish': 1.1, 'WHO__bolts': 0.45, 'WHI__bolts': 0.4, 'SPR__bolts': 0.5,
            'IDL__bolts': 0.5, 'SPR__drum': 0.35, 'IDL__drum': 0.4, 'SPR__rings': 0.7, 'SPR__spokes': 1.1, 'SPR__hub': 1.2, 'IDL__disc': 1.2, 'vez__walls': 1.1, 'BARREL02_00__tube': 0.9}


def frames_of(world):
    """j.source_of for this tank: X of a wheel is from the tank's middle, height and place along come from its frame."""
    def source_of(frame):
        m = re.match(r'WH([LR])(\d\d)$', frame)
        if not m:
            return frame, np.eye(3), 'vehicle'
        axle = int(m.group(2))
        _, y, z = world[frame][1]
        return {0: 'SPR', shape.LAST: 'IDL'}.get(axle, 'WHO' if axle % 2 else 'WHI'), j.half_turn(180 if m.group(1) == 'L' else 0), (0.0, y, z)
    return source_of


def rebuilt(model):
    """The seats that carry the turret and the commander go ahead; exhausts go to the new mufflers.
    The early cupola is a drum with a thick lid, which the commander would see below his slit: his eye and slit are 90 mm higher."""
    for f in model['frames']:
        x, y, z = f['pos']
        if f['name'] in ('SEAT02', 'SEAT03'):
            f['pos'] = (x, y, z + AHEAD)
        if f['name'] in ('EXHAUST00', 'EXHAUST01'):
            f['pos'] = (math.copysign(plan.MUFFLER * M, x), y, z)
        if EARLY and f['name'] in ('CAMERAFPVSed', 'VIEW03'):
            f['pos'] = (x, y + 0.09, z)


def zones(a):
    """The hit zones are the game's, with the turret's share moved."""
    name = 'DM%s.4ds' % a.like
    m = h.load(os.path.join(a.game, name))
    done = []
    for f in m['frames']:
        if f['name'] in ('SEAT02', 'SEAT03'):
            assert not f['parent'] or m['frames'][f['parent'] - 1]['name'] not in ('SEAT02', 'SEAT03')
            f['pos'] = (f['pos'][0], f['pos'][1], f['pos'][2] + AHEAD)
            done.append(f['name'])
    print('  %s: moved %s' % (name, ', '.join(done)))
    h.save(m, os.path.join(a.out, 'Models', name))


def beaten(o):
    """What the fire leaves: thin sheet that has warped, and the gun hanging down. Armour stays as it was."""
    frame, piece = o['part'].split('__')
    side = j.AWAY * o['level']
    if frame.startswith(('blatnik', 'Object03', 'Mesh01')) or piece in ('shields', 'shieldrims', 'guards', 'guardribs', 'filters', 'filterbands', 'filterplates', 'bin', 'binlids'):
        P = np.array([v.co for v in o.data.vertices])
        P[:, 1] -= side
        P += np.stack([paint.noise(P, 2.6, 30 + i) - 0.5 for i in range(3)], 1) * 0.10 + np.stack([paint.noise(P, 8, 40 + i) - 0.5 for i in range(3)], 1) * 0.03
        P[:, 1] += side
        o.data.vertices.foreach_set('co', P.ravel())
    if frame in ('Barr01', 'BARREL02_00'):
        _, y, z = (v * M for v in shape.GUN)
        o.data.transform(Matrix.Translation((z, side, y)) @ Matrix.Rotation(math.radians(6.5), 4, 'Y') @ Matrix.Translation((-z, -side, -y)))


shadow, see_through, wreck = e.shadow, t.see_through, e.wreck


def companions(a, model, world, wheels):
    shadow(a, model, world, wheels)
    zones(a)


def burnt_out(a, *q):
    """(the game's name for the wreck of La_tiger is cla_Tiger)"""
    wreck(a, *q)
    if a.model == 'La_tiger':
        old = os.path.join(a.out, 'Models', 'cLa_tiger.4ds')
        os.replace(old, old + '_')
        os.replace(old + '_', os.path.join(a.out, 'Models', 'cla_Tiger.4ds'))


packing = j.layout


def layout(o, margin):
    """The search for the margin takes minutes with so many pieces: those in one pass."""
    one = {t.TURRET: 0.45, j.BODY: 0.22, j.MECH: 0.20}.get(o.name)
    j.MARGIN = 'SCALED' if one else 'FRACTION'
    packing(o, margin * (one or 1.0))


j.layout = layout
t.see_through = lambda model, places, **_: see_through(model, places, reach=0.66)      # (the plate and its visor, not the shovel on the glacis)
e.frames_of, e.rebuilt, e.beaten, e.shadow, e.wreck = frames_of, rebuilt, beaten, companions, burnt_out

if __name__ == '__main__':
    e.main()
