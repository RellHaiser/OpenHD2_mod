ISU-152: a new model for the game's Soviet self-propelled gun

Models/la_Isu152.4ds         an ISU-152 of 1943/44 in dark green, number 102: about 58,600 vertices near, tracks included, then three coarser levels
Models/cla_Isu152.4ds        its wreck
Models/DMla_Isu152.4ds       its hit zones: the game's own, moved to where the armour is now
Models/sla_Isu152.6ds        its shadow
Models/la_Isu152_f01_00.5DS  the gun's recoil
Maps/la_isu.bmp              hull and casemate (2048); t: gun, shield and fuel drums (2048); m: running gear and small things (2048); l: the far levels (2048)
Maps/la_isuk.bmp, la_isuh.bmp
                             the track: its links, and its ribs and teeth with holes between them
Maps/la_isu*_normal.dds, la_isu*_specular.dds
                             for hull, t, m and k: how the surface is bent and how it shines. Only OpenHD2 reads them, with [Render] SurfaceMaps=1; without them the ISU looks right too
Maps/cla_isu.bmp, cla_isuk.bmp
                             the wreck and its track
Test_Range                   Africa 5 with this vehicle, see below. For testing only.

The game's own and unchanged: the driving values, the gun and its shells, the seats, how much each hit zone bears.
What is changed besides the looks
    It has its real size. The game's is about a tenth too large; hull, wheels, hit zones, boxes and eyes have moved to fit.
    The gun's shield moves with the gun. In the game's it stood still.
    The wheels have their real radii (27.5 cm for the road wheels, 37 cm for the sprocket; the game's have 30 cm), so it can pull a little differently.
In a multiplayer game everyone should have the same files.

Test_Range
    Missions/AFRICA5 and Scripts/AFRICA5: no enemies, no scripts of the mission. Two ISU-152s with their shells and an M3 half-track on the runway, the team behind them, and a second half-track ahead of one gun as a target.
    Remove both folders after testing.

Built by tools/build_isu152.py (measures in tools/isu152_source.py, parts in isu152_parts.py, tracks in isu152_tracks.py, paint in isu152_paint.py), on top of tools/build_panzer3.py, build_tiger.py and build_jeep.py.
