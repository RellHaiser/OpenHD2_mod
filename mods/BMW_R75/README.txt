BMW R 75 with sidecar: a new model for the game's motorcycle, and a second one with our MG 34 on the sidecar

Models/la_BmwR75.4ds         the game's motorcycle: grey, about 68,700 vertices near, then three coarser levels (from 11, 24 and 48 m)
Models/cla_bmwR75.4ds        its wreck
Models/sla_BmwR75.6ds        its shadow
Models/la_BmwR75M.4ds        the same with the MG 34, for missions to place: about 100,000 vertices near with the gun, its drum and two spare ones
Models/cla_BmwR75M.4ds, DMla_BmwR75M.4ds, sla_BmwR75M.6ds
                             its wreck, hit zones and shadow
Models/la_BmwR75M_f02_00.5DS its shot
Maps/la_bmr75b.bmp           tank, sidecar, mudguards, boxes (2048); m: engine, frame, wheels, seats (2048); l: the far levels (2048)
Maps/la_bmr75g.bmp           the gun's mount and the carrier for the drums (1024)
Maps/cla_bmr75.bmp           the wreck; g: the burnt mount; h: the burnt gun
Test_Range                   Africa 5 as a driving range, see below. For testing only.

la_BmwR75
    The game's own and unchanged: the names, the seats, the driving in each mission and the hit zones.
    The rubber gaiters of the fork are the game's two struts, which it stretches between handlebar and wheel. The light and the exhaust's smoke stand where lamp and exhaust are now.
    The game's motorcycle is about 8 % larger than a real one, for its riders. So is this one.

la_BmwR75M
    A new vehicle beside the game's: no mission has it until someone places it.
    It needs the mods MG34 and MG34_Ground for the textures of gun and drum (w_mg34gnd, w_mg34gndlod, w_mg34drum, w_mg34lod) and the item table of MG34_Lafette for the gun, item 361.
    Crew    the driver, one behind him, and the gunner in the sidecar.
    Gun     MG 34 (item 361) with drums of 50 rounds (item 201). 35 degrees to each side, 25 up, 12 down: within that it touches neither the sidecar nor the handlebar, however it is turned.
    The belt in the gun's drum runs out with the shots in OpenHD2, with belt_gurt34.4ds from the mod MG34. Without that, and in the original game, there is none to be seen.
    In a mission    a car with this model, drums (201) in its store, and the driving values of the game's motorcycle.
In a multiplayer game everyone should have the same files.

Test_Range
    Missions/AFRICA5 and Scripts/AFRICA5: no enemies, no scripts of the mission. Three motorcycles side by side on the runway, the team behind them, all driving as in Africa 1.
    From left to right: two with the MG 34 and a store full of drums, and the plain one.
    Remove both folders after testing.

The registration on the plates is made up.

Built by tools/build_bmw.py (shape in tools/bmw_source.py, parts in bmw_parts.py, paint in bmw_paint.py), and with the gun by tools/build_bmw_mg34.py (parts in bmw_mg34_parts.py), then tools/build_belts.py.
