Puma (Sd.Kfz. 234/2): a new model for the game's eight-wheeled armoured car

Models/la_puma.4ds           a Puma in olive with brown and yellow, number 01: about 51,000 vertices near, 7,300 of them the gun and what turns with it, then three coarser levels
Models/cla_puma.4ds          its wreck
Models/DMla_puma.4ds         its hit zones: the game's own, moved to where the armour is now
Models/sla_puma.6ds          its shadow
Models/la_puma_f02_00.5DS    the gun's recoil
Maps/la_puma.bmp             hull and fenders (2048); t: turret and gun (2048); m: wheels and small things (2048); l: the far levels (2048)
Maps/la_puma*_normal.dds, la_puma*_specular.dds
                             for hull, t and m: how the surface is bent and how it shines. Only OpenHD2 reads them, with [Render] SurfaceMaps=1; without them the Puma looks right too
Maps/cla_puma.bmp            the wreck
Test_Range                   Africa 5 with this vehicle, see below. For testing only.

The game's own and unchanged: the driving values, the gun and its shells, the seats, how much each hit zone bears. As in the game's, the lamps throw no beam.
What is changed besides the looks
    Hull, turret and wheels have their real shape and places; hit zones, boxes and eyes have moved to fit.
    The driver's flap is near the middle, as on the real one, and he looks out there.
    The wheels have their real radius (49 cm, the game's have 54), so it can drive a little differently.
The real one had a 5 cm KwK 39. It keeps the game's gun: the missions put that one's shells in it, and our 5 cm guns cannot load them.
In a multiplayer game everyone should have the same files.

Test_Range
    Missions/AFRICA5 and Scripts/AFRICA5: no enemies, no scripts of the mission. Three Pumas with shells on the runway, the team behind them, and a fourth ahead of the first as a target.
    Remove both folders after testing.

The numbers on it are made up.

Built by tools/build_puma.py (measures in tools/puma_source.py, parts in puma_parts.py, paint in puma_paint.py), on top of tools/build_isu152.py, build_tiger.py and build_jeep.py.
