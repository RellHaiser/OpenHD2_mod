Krupp Protze: a new model for the game's Krupp lorry

Models/la_krupp.4ds          a Krupp L 2 H 143 "Protze" as a Kfz. 70, the German army's light six-wheeled lorry for soldiers, open: about 43,300 vertices near, then three coarser levels (from 17, 38 and 75 m)
Models/cla_krupp.4ds         its wreck: bonnet and wings buckled, the boards charred
Models/DMla_krupp.4ds        its hit zones: the game's own, moved to where the lorry is
Models/sla_krupp.6ds         its shadow
Maps/la_kruppb.bmp           cab, bonnet, wings and grille (2048); c: the bed (2048); m: inside, wheels, frame and engine (2048); l: the far levels (2048)
Maps/la_krupp?_normal.dds, la_krupp?_specular.dds
                             for the first three: how the surface is bent and how it shines. Only OpenHD2 reads them, with [Render] SurfaceMaps=1; without them the lorry looks right too
Maps/cla_kruppl.bmp          the wreck
Test_Range                   Africa 5 with this lorry, see below. For testing only.

The game's own and unchanged: the places of the wheels, the driving, how much each hit zone bears. All six wheels have the same radius now; the game's differ by up to 9 mm.
What is changed besides the looks
    The hit zones. The game's stand 40 cm too far back, and the box of the front passenger has the name of a seat on the bed. Now shots meet the lorry and its people where one sees them.
    The cab is 12 cm higher, as the real one is. The driver, his neighbour and their eyes have moved up by 6 cm, and the steering wheel is where the driver's hands are.
    The box that stops shots and soldiers at the windscreen is as high as the new windscreen.
In a multiplayer game everyone should have the same files.

Test_Range
    Missions/AFRICA5 and Scripts/AFRICA5: no enemies, no scripts of the mission. Three lorries on the runway, the team behind them.
    Remove both folders after testing.

The number on the plates is that of the game's lorry. The company's sign on the wing and at the back is made up.

la_Krupp163 is another mod's lorry and has nothing to do with this one.

Built by tools/build_krupp.py (curves in tools/krupp_source.py, parts in krupp_parts.py, paint in krupp_paint.py), on top of tools/build_bedford.py, tools/build_opel.py and tools/build_jeep.py.
