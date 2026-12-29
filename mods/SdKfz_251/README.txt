Sd.Kfz. 251/1 Ausf. C: a new model for the game's two half-tracks

Models/la_hakl_Ev.4ds        Europe: dark grey, with the gun shield on the cab's roof
Models/la_hakl_Af.4ds        Africa: sand with bands of olive and brown, without the shield, as the game's has none
                             about 84,000 vertices near (a quarter of them in the wheels), then three coarser levels (from 15, 32 and 62 m)
Models/cla_hakl_*            their wrecks: tyres and paint burnt, seats, glass and tools gone
Models/sla_hakl_*.6ds        their shadows
Maps/la_sk51eb.bmp           hull (2048); i: the crew's room (2048); m: wheels, axles, tools and luggage (2048); l: the far levels (2048); k, h: the tracks
                             the same with d for the desert car
Maps/cla_sk51*.bmp           the wrecks
Test_Range                   Africa 5 with two of each, see below. For testing only.

The game's own and unchanged: places of wheels, doors and guns' mounts, the driving, the hit zones (DMla_hakl_*).
What is changed besides the looks
    In the grey car the two men at the rear sit as high as those in front. In the game's car the one at the rear left sat 18 cm lower than the bench.
    The headlamps' light moved with the lamps: 2 mm in the grey car, 44 mm in the desert one.
    A wall stands between the crew and the driver, and the visors are closed. The real one is open there. The game never shows the driver and the man beside him, and one would see two empty seats.
In a multiplayer game everyone should have the same files.

Test_Range
    Missions/AFRICA5 and Scripts/AFRICA5: no enemies, no scripts of the mission. Four half-tracks side by side on the runway, the team behind them. From left to right:
        Europe
        Africa
        Europe
        Africa
    They drive as in Alps 1 (Europe) and Africa 4 (Africa). Remove both folders after testing.

The numbers on the plates are made up.

Built by tools/build_sdkfz251.py (measures and plates in tools/sdkfz251_source.py, parts in sdkfz251_parts.py, tracks in sdkfz251_tracks.py, paint in sdkfz251_paint.py), on top of
tools/build_opel.py, tools/build_tiger.py and tools/build_jeep.py.
