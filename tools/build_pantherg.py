"""Builds the Panzerkampfwagen V "Panther" Ausf. G in winter paint: a new vehicle on the frames of the game's Panther, and its wreck.

    SCULTA_EXE=.../sculta blender -b --factory-startup -P tools/build_pantherg.py -- --game MODELS --out DIR [--tank winter] [--stage body,turret,mech,far,wreck,model] [--draft] [--shape] [--repaint]

--game    the unpacked game's models: la_panther and what belongs to it
--tank    winter (la_PantherG_W), the only one so far
--out     gets Models/la_PantherG_W.4ds, cla_PantherG_W.4ds (wreck), DMla_PantherG_W.4ds (hit zones), sla_PantherG_W.6ds (shadow), la_PantherG_W_f01_00.5DS and _f02_00.5DS (shots), and
          Maps/la_pantgw.bmp (hull), ..t.bmp (turret), ..m.bmp (running gear, small things), ..l.bmp (levels 1 to 3), ..k.bmp and ..h.bmp (the tracks), cla_pantgw.bmp and cla_pantgk.bmp;
          _normal.dds for hull, turret, m and k, _specular.dds of half their size for the same
The other options are those of build_panzer3.py, which does the work. The frames, the hit zones and the driver's window are those of build_panther.py, whose tables this file changes where the Ausf. G
has other parts. It has a wreck within 8,000 vertices.

The shape is in pantherg_source.py and pantherg_parts.py, the paint in pantherg_paint.py, the tracks are the Ausf. A's. docs/Vehicle_Pipeline.md explains the steps.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_panther as a_         # noqa: E402  (first: it sets up all tables)
import pantherg_paint as colours    # noqa: E402
import pantherg_parts as plan       # noqa: E402
import pantherg_source as shape     # noqa: E402
import pantherg_tracks as tracks    # noqa: E402
from build_panther import dome, e, each, face_on, j, planes, t      # noqa: E402

a_.shape, a_.plan, a_.tracks, a_.colours = shape, plan, tracks, colours
e.shape, e.plan, e.tracks, e.colours = shape, plan, tracks, colours
t.shape, t.tracks = shape, tracks
e.WRECK = 'cla_pantg'
e.TANKS = {'winter': ('la_PantherG_W', 'la_panther', 'pantgw', colours.WINTER, '')}
e.TURNING = colours.TURRET
e.shadow = a_.shadow                                   # (hit zones and shots are made by e.main() for a new vehicle)

NEW_ROUND = each('telo', 'skirthooks heaterbars') + ['Loft14__flangebolts']
t.FLAT += ('ledge', 'skirts', 'ends', 'hood', 'housing', 'shield', 'stays')
j.ROUND = tuple(dict.fromkeys(tuple(j.ROUND) + tuple(NEW_ROUND)))
j.LAYOUTS.update({x: face_on for x in NEW_ROUND + each('telo', 'hood hatchposts') + ['IDL__ribs', 'Loft18__fins', 'Loft14__stays']})
j.LAYOUTS.update({x: planes for x in each('telo', 'ledge skirts ends') + ['Loft14__housing', 'Celo_tankud__shield']})
j.LAYOUTS.update({x: dome(1, True) for x in ('IDL__rims', 'IDL__hub')})
e.SMALL += ('skirthooks', 'heaterbars', 'heaterwell', 'fins', 'hood')
e.LOST += ('skirthooks', 'hood', 'heaterbars', 'fins', 'taillamp', 'linkrails', 'lampfoot', 'sidelinks', 'blades')
e.CLOSE = {'SPR': ('rings', 'hub'), 'Celo_tankud': ('sleeve',)}      # the wreck within 8,000 vertices: near by the second far level, with these parts of the first one
j.TEXELS.update({**{x: 0.45 for x in NEW_ROUND}, 'telo__skirts': 0.75, 'telo__ledge': 0.6, 'telo__ends': 0.8, 'telo__heater': 0.8, 'telo__heaterwell': 0.3, 'Loft18__fins': 0.5, 'Loft18__bores': 0.3, 'IDL__ribs': 0.6,
                 'IDL__rims': 0.7, 'IDL__hub': 0.9, 'telo__sidelinks': 0.6})

placed = j.assembled


def assembled(donor, sets, *rest):
    """Frames that have nothing to show stay, empty: Box11 was the driver's visor, and the wreck has lost small things."""
    there = {frame for arr, _ in sets for frame, _ in arr}
    for f in donor['frames']:
        if f.get('lods') and f['name'] not in t.KEPT and f['name'] not in t.STRIPS and not f['name'].startswith('BILLBOARD') and j.source_of(f['name'])[0] not in there:
            f['lods'] = []
    return placed(donor, sets, *rest)


j.assembled = assembled

if __name__ == '__main__':
    e.main()
