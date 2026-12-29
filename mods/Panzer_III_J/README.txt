Panzerkampfwagen III Ausf. J: three new vehicles, for missions to place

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
Test_Range                   Africa 5 as a driving range, see below. For testing only.

Nothing of the game or of Panzer_III_E is replaced: a tank of these stands only where a mission places it.

What tells it from the Ausf. E
    A higher hull with one bent plate at the rear, plates of 50 mm in front and behind, the gun in an outer mantlet with one machine gun beside it, the ball mount for the bow gun and the thick visor of the driver,
    the later cupola with five sliding visors, a turret that tapers to the rear, the stowage bin, wider tracks (40 cm), a sprocket with six openings, an idler with eight spokes, air scoops for the brakes on the nose.
    The desert tank has the gun that came in December 1941.

What the game gets from it
    The rig, the driving and the guns are those of the game's Panzer III. So the gun shoots the game's 3.7 cm shell (item 51), although it is a 5 cm one.
    The turret, the guns, the cameras and the hit zones are as much higher as this hull is: the gun 6 cm, the driver's eye 6 cm, the commander's 10 cm; the gunner's eye is at the sight's opening in the mantlet.
    Hull and turret stand more from the front and the rear than the game's Panzer III, for the 50 mm: 2900 instead of 2200 at the hull's front, 1300 instead of 600 at its rear, 1700 instead of 1200 and 1000 instead of 600 at the turret's.
    In a multiplayer game everyone should have the same files.

Placing one
    python tools/place_vehicle.py actors.bin OUT/actors.bin --car NAME --model la_Panzer3J_A
    gives the Panzer III called NAME in a mission this model. Its shells are item 214, the belts of its machine guns 211 (items.dat).

Test_Range
    Missions/AFRICA5 and Scripts/AFRICA5: no enemies, no scripts of the mission. Four tanks side by side on the runway, the team behind them. From left to right:
        Ausf. J, Europe
        Ausf. J, Africa
        Ausf. J, winter
        Ausf. E, Africa (needs Panzer_III_E; without it the game's own model stands there); a target
    Remove both folders after testing.

The numbers on the turrets are made up.

Built by tools/build_panzer3j.py (measures in tools/panzer3j_source.py, parts in panzer3j_parts.py and panzer3j_tracks.py, paint in panzer3j_paint.py), on top of tools/build_panzer3.py.
