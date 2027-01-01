Panzerkampfwagen VI Tiger, Ausf. E: new models for the game's three Tigers

Models/La_tiger.4ds        Africa, an early one of 1942/43: brown sand, drum cupola, smoke dischargers, air filters with their hoses at the rear
Models/La_tigerEv.4ds      Europe, of late 1943: dark yellow, red-brown and green over Zimmerit, cast cupola, spare track links on the turret
Models/la_tigerW.4ds       the same tank with worn whitewash
                           110,000 to 120,000 vertices near, then three coarser levels (from 15, 31 and 62 m) of about 26,000, 7,000 and 4,000
Models/cla_, DMla_         their wrecks (tracks slack, gun hanging) and hit zones
Models/sla_*.6ds           their shadows
Maps/la_tigeraf.bmp        hull (2048); t: turret (2048); m: wheels and gun (2048); l: the far levels; k, h: the tracks, the solid belt and its bars and horns
                           the same with ev for Europe and wi for the winter
Maps/cla_tiger*.bmp        the wrecks; k and h, their tracks, are shared
Maps/la_tiger*_normal.dds, la_tiger*_specular.dds
                           relief and highlights for hull, turret, m and k: the Zimmerit's ridges, joints, gratings, chips, links. OpenHD2 shows them with
                           "Normal and specular maps" switched on; without that the tanks look as before. Models and pictures are the ones of 2026-12-30.
Test_Range                 Africa 5 as a driving range, see below. For testing only.

They need OpenHD2, whose limits for vertices are higher than the original's.
They replace the game's under the same names, so every mission with a Tiger has them. Views from the seats, the way the guns fire, and the driving are the game's.

What changed besides the looks
    The turret and its crew are half a metre further ahead, where they belong. Hit zones and shadow moved with it; the armour is the game's, and so
    are the hits it takes. In a multiplayer game everyone should have the same files: with old and new ones mixed, a shot at the turret's edge can count for one player only.
    The road wheels are the real tank's eight, overlapping. The eighth has no axle in the game's rig and does not turn.

Driving
    How a Tiger drives is in each mission, not in the model. The missions have two sets of values: a soft one (Africa 4 and 5) and a hard one
    whose tracks lock when it brakes (most missions of Sabre Squadron and of players). docs/Vehicle_Pipeline.md, "Driving values", compares them
    and says how to change a mission.

Test_Range
    Missions/AFRICA5 and Scripts/AFRICA5: no enemies, no scripts of the mission. Four Tigers side by side on the runway, the team behind them. From left to right:
        Africa    the soft set, as in Africa 5
        Europe    the hard set
        winter    the soft set
        Africa    the soft set; a target
    Remove both folders after testing.

The numbers on the turrets are made up.

An older version of this mod had its shadows in Models/sla_tiger.4ds, sla_tigerEv.4ds and sla_tigerW.4ds. The game does not read them; they can be deleted.

Built by tools/build_tiger_e.py (measures in tools/tiger_source.py, parts in tiger_parts.py and tiger_tracks.py, paint in tiger_paint.py).
