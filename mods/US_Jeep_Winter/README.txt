US Jeep, winter: a new model for the game's Jeep with its hood up (la_JeepW)

Models/la_JeepW.4ds          the Jeep in whitewash over olive drab, with snow on it: about 36,000 vertices near, then three coarser levels
Models/cla_JeepW.4ds         its wreck: the hood has burnt away, its bows have sagged
Models/sla_JeepW.6ds         its shadow
Maps/la_usjeepw.bmp          body, windscreen, wings (2048); m: wheels, seats, instruments, engine, chassis (2048); h: the hood (2048); l: the far levels (2048)
Maps/la_usjeepw*_normal.dds, la_usjeepw*_specular.dds
                             for body, m and h: how the surface is bent and how it shines. Only OpenHD2 reads them, with [Render] SurfaceMaps=1; without them the Jeep looks right too
Maps/cla_usjeepw.bmp         the wreck
Test_Range                   Africa 5 with this vehicle, see below. For testing only.

The game's own and unchanged: frames, driving values, seats, wheels' size, hit zones (DMla_JeepW) and window panes.
It has the body of the US Jeep (mod US_Jeep), but needs nothing of that mod. The windscreen is higher here, as in the game's, and the rear window is an open hole, as there.
The game has it in one mission: Ardens1_obj, in multiplayer. There everyone should have the same files.

Whoever had this Jeep before 2026-12-31: delete the old textures' caches from the game's Maps folder, if there are any (la_usjeepw* and cla_usjeepw* that end in .DX1, .DX3,
.DX5 or .565). The game makes them again.

Test_Range
    Missions/AFRICA5 and Scripts/AFRICA5: no enemies, no scripts of the mission. Three of these Jeeps on the runway, the team behind them.
    Remove both folders after testing.

The numbers on it are made up.

Built by tools/build_jeep.py --jeep winter from source_models/JeepMB.sculta, JeepMB_moving.sculta and JeepWinter.sculta, painted by tools/jeep_paint.py.
