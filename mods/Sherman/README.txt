Medium Tank M4A1 "Sherman": a new model for the game's three Shermans

Models/la_sherman.4ds        Europe: olive drab, crates and a rolled sheet on the engine's deck
Models/la_shermanAf.4ds      Africa and Sicily: earth brown over the olive drab, worn through here and there, three jerry cans on the deck
Models/la_shermanW.4ds       winter: whitewash with the stars left out
                             about 66,000 vertices near (7,400 of them in the tracks), then three coarser levels
Models/cla_sherman*.4ds      their wrecks (burnt out, the gun hanging)
Models/DMla_sherman*.4ds     their hit zones
Models/sla_sherman*.6ds      their shadows
Models/*_f01_00.5DS, *_f02_00.5DS
                             their shots
Maps/la_m4e.bmp              hull (2048); t: turret (2048); m: wheels, suspension and small things (2048); l: the far levels; k, h: the tracks, the solid belt and its bars and horns
                             the same with m4a for Africa and m4w for the winter
Maps/la_m4*_normal.dds, _specular.dds
                             normal and specular maps of the near level (hull, turret, wheels and small things, the solid belt), for OpenHD2 with "Normal and specular maps" on
Maps/cla_m4*.bmp             the wrecks; k and h, their tracks, are shared
Test_Range                   Africa 5 as a driving range, see below. For testing only.

The game's own and unchanged: the names, the seats, the guns (items 48 and 51), the driving in each mission, and what each hit zone stands.

What is changed besides the looks
    The game's Sherman is 60 cm longer than a real one. This one has the real tank's size, so the wheels stand closer together, and the hit zones and the boxes that meet the world are shorter with it.
    The road wheels have the real 51 cm instead of 57. The model stands on the ground as before.
    The turret, the guns and their sights stand where they do on the real tank: the gun's pivot 18 cm from the game's, the gunner looks through the sight beside the gun, the commander over his hatch's rim.
    The exhausts are where the real ones are, under the overhang at the rear.
In a multiplayer game everyone should have the same files.

Test_Range
    Missions/AFRICA5 and Scripts/AFRICA5: no enemies, no scripts of the mission. Four tanks side by side on the runway, the team behind them. From left to right:
        Europe, driving as in Normandy 2
        Africa, driving as in Sicily 2
        winter, driving as in Ardennes 1
        Europe, with the heavier driving of Burma 2; also a target
    Remove both folders after testing.

The registration and the numbers on the tanks are made up.

Built by tools/build_sherman.py (measures and castings in tools/sherman_source.py, parts in sherman_parts.py, tracks in sherman_tracks.py, paint in sherman_paint.py), on top of tools/build_panzer3.py.
