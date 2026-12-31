M3 half-track: a new model for the game's American half-track

Models/la_halftruck.4ds      a US M3 half-track with winch, ten seats in the back, mine racks and hoops for the canvas: about 49,800 vertices near, tracks included, then three coarser levels (from 15, 32 and 62 m)
Models/cla_halftruck.4ds     its wreck: the plate at the windscreen fallen, seats and small things gone
Models/DMla_halftruck.4ds    its hit zones: the game's own, the boxes of the five passengers moved along with them
Models/sla_halftruck.6ds     its shadow
Maps/la_m3htb.bmp            body and plates (2048); i: inside and seats (2048); m: wheels, bogies, frame and engine (2048); l: the far levels (2048)
Maps/la_m3htk.bmp, la_m3hth.bmp
                             the track: its band, and its bars and guides with holes between them
Maps/la_m3ht?_normal.dds, la_m3ht?_specular.dds
                             for b, i, m and k: how the surface is bent and how it shines. Only OpenHD2 reads them, with [Render] SurfaceMaps=1; without them the half-track looks right too
Maps/cla_m3htl.bmp, cla_m3htk.bmp, cla_m3hth.bmp
                             the wreck and its track
Test_Range                   Africa 5 with this half-track, see below. For testing only.

The game's own and unchanged: the driving, the wheels' radii as the game reads them, how much each hit zone bears.
What is changed besides the looks
    The three men in the back sit facing inwards with their feet on the floor. In the game's they looked out, their legs through the side.
    The two passengers in front sit 4 and 8 cm further in: the outer one's leg went through the door.
    Road wheels, sprocket and idler are drawn in their real sizes. They drive as before.
    The rear lights are where the new model has them.
In a multiplayer game everyone should have the same files.

Test_Range
    Missions/AFRICA5 and Scripts/AFRICA5: no enemies, no scripts of the mission. Three half-tracks on the runway, the team behind them.
    Remove both folders after testing.

The registration number and the marks on the bumpers are made up.

Built by tools/build_halftrack.py (measures in tools/halftrack_source.py, parts in halftrack_parts.py, tracks in halftrack_tracks.py, paint in halftrack_paint.py), on top of tools/build_bedford.py, build_opel.py, build_jeep.py,
build_panzer3j.py, build_kuebel.py and build_tiger.py.
