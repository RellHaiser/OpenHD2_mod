Panzerkampfwagen III Ausf. J: three new vehicles, for missions to place, or to put in the place of the game's Panzer III

Models/la_Panzer3J_E.4ds     Europe: dark grey, the 5 cm gun L/42
Models/la_Panzer3J_A.4ds     Africa: sand, the long 5 cm gun L/60, raised covers over the engine's hatches, spare track across the nose, jerry cans
Models/la_Panzer3J_W.4ds     winter: worn whitewash over the grey, L/42, spare track across nose and glacis
                             57,700 to 59,700 vertices near (3,000 of them what the crew sees from inside), then three coarser levels (from 15, 31 and 62 m)
Models/cla_*                 their wrecks (tracks slack, gun hanging)
Models/DMla_*                their hit zones
Models/sla_*.6ds             their shadows
Models/*_f01_00.5DS, *_f02_00.5DS
                             their shots
Maps/la_pz3je.bmp            hull (2048); t: turret (2048); m: wheels and small things (2048); l: the far levels; k, h: the tracks, the solid belt and its bars and horns
                             the same with ja for the desert and jw for the winter
Maps/cla_pz3j*.bmp           the wrecks; k and h, their tracks, are shared
Maps/la_pz3j*_normal.dds, _specular.dds
                             normal and specular maps of the near level (hull, turret, wheels and small things, the solid belt), for OpenHD2 with "Normal and specular maps" on
Tables, Text                 5 cm guns as items of their own, which these tanks no longer need, see below
Test_Range                   Africa 5 as a driving range, see below. For testing only.

Nothing of the game or of Panzer_III_E is replaced: a tank of these stands only where a mission places it.

What tells it from the Ausf. E
    A higher hull with one bent plate at the rear, plates of 50 mm in front and behind, the gun in an outer mantlet with one machine gun beside it, the ball mount for the bow gun and the thick visor of the driver,
    the later cupola with five sliding visors, a turret that tapers to the rear, the stowage bin, wider tracks (40 cm), a sprocket with six openings, an idler with eight spokes, air scoops for the brakes on the nose.
    The desert tank has the gun that came in December 1941.

The gun
    All three have the game's tank gun, item 51, with its shells 214, as the Panzer III Ausf. E and the game's own model have. So an Ausf. J goes into any mission in the place of a Panzer III
    without a change to its shells or to a table: its hit, its speed and the 5.5 seconds between two shots are the same.
    The first version had guns of its own, 365 (5 cm KwK 38 L/42) and 366 (5 cm KwK 39 L/60) with the shell 207. Those items are still in Tables (the game's own items.sav of PatchX01.dta with these three, and the
    same for OpenHD2) and their names in Text, for a mission that was made with them or for who wants such a gun: the number is "itemid" in the parameters of the frame BARREL02_00. Nothing here needs them.

What the game gets from it
    The rig, the driving and the machine guns are those of the game's Panzer III.
    The turret, the guns, the cameras and the hit zones are as much higher as this hull is: the gun 6 cm, the driver's eye 6 cm, the commander's 10 cm; the gunner's eye is at the sight's opening in the mantlet.
    Hull and turret stand more from the front and the rear than the game's Panzer III, for the 50 mm: 2900 instead of 2200 at the hull's front, 1300 instead of 600 at its rear, 1700 instead of 1200 and 1000 instead of 600 at the turret's.
    In a multiplayer game everyone should have the same files.

Placing one
    python tools/place_vehicle.py actors.bin OUT/actors.bin --car NAME --model la_Panzer3J_A
    gives the Panzer III called NAME in a mission this model. Its shells (item 214) and the belts of its machine guns (211) stay as they are.
    A mission that had an Ausf. J of the first version has shells 207 in its items.dat: change them back to 214.

Instead of the Ausf. E, in all missions
    Copy the files of one tank under the names of the game's: la_Panzer3J_E.4ds as "la_Panzer III.4ds", cla_ and DMla_ as "cla_Panzer III.4ds" and "DMla_Panzer III.4ds", sla_ as "sla_Panzer III.6ds", the two shots as
    "la_Panzer III_f01_00.5DS" and "la_Panzer III_f02_00.5DS". For Africa take la_Panzer3J_A and the name la_Panzer IIIAf. The pictures keep their names.

Test_Range
    Missions/AFRICA5 and Scripts/AFRICA5: no enemies, no scripts of the mission. Four tanks side by side on the runway, the team behind them. From left to right:
        Ausf. J, Europe
        Ausf. J, Africa
        Ausf. J, winter
        Ausf. E, Africa (needs Panzer_III_E; without it the game's own model stands there); a target
    Remove both folders after testing.

The numbers on the turrets are made up.

Built by tools/build_panzer3j.py (measures in tools/panzer3j_source.py, parts in panzer3j_parts.py and panzer3j_tracks.py, paint in panzer3j_paint.py), on top of tools/build_panzer3.py. The guns: tools/add_kwk5cm.py.
