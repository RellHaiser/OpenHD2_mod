Bedford OYD: a new model for the game's Bedford lorry

Models/la_Bedford.4ds        a Bedford OYD, the three-tonner of the British army, with canvas over the bed: about 49,800 vertices near, then three coarser levels (from 17, 38 and 75 m)
Models/cla_Bedford.4ds       its wreck: roof sunk in, panes and canvas burnt, the hoops still standing
Models/DMla_Bedford.4ds      its hit zones: the game's own, made as high and as wide as this cab, bed and canvas
Models/sla_Bedford.6ds       its shadow
Maps/la_bedoydb.bmp          cab, bonnet, wings, tanks and boxes (2048); c: bed and canvas (2048); m: inside, wheels, frame and engine (2048); l: the far levels (2048)
Maps/la_bedoyd?_normal.dds, la_bedoyd?_specular.dds
                             for the first three: how the surface is bent and how it shines. Only OpenHD2 reads them, with [Render] SurfaceMaps=1; without them the lorry looks right too
Maps/cla_bedoyd.bmp          the wreck
Test_Range                   Africa 5 with this lorry, see below. For testing only.

The game's own and unchanged: the places of the wheels, the driving, how much each hit zone bears.
What is changed besides the looks
    The real cab is 17 cm higher than the game's. The driver, his neighbour, their eyes and the steering wheel have moved up with it, and the four places on the bed by 18 cm with its floor.
    The headlamps' and side lamps' light, the brake lights and the exhaust's smoke are where the lamps and the pipe are. The pipe ends on the left.
    The boxes that stop shots and soldiers are as high as cab and canvas.
In a multiplayer game everyone should have the same files.

Test_Range
    Missions/AFRICA5 and Scripts/AFRICA5: no enemies, no scripts of the mission. Three lorries on the runway, the team behind them.
    Remove both folders after testing.

The number on the doors, the signs in front and at the back and the figure on them are made up. The game's lorry has the blue plates "292FLJ", which the army's did not have.

Built by tools/build_bedford.py (curves in tools/bedford_source.py, parts in bedford_parts.py, paint in bedford_paint.py), on top of tools/build_opel.py and tools/build_jeep.py.
