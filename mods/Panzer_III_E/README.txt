Panzerkampfwagen III Ausf. E: a new model for the game's two Panzer IIIs, and a third one for the winter

Models/la_Panzer III.4ds     Europe: dark grey, spare track across the nose
Models/la_Panzer IIIAf.4ds   Africa: sand over the grey, jerry cans at the rear
Models/la_Panzer IIIW.4ds    winter: worn whitewash over the grey. The game has none, so this one is new: only a mission that places it has it
                             41,400 to 41,600 vertices near (3,000 of them what the crew sees from inside), then three coarser levels (from 15, 31 and 62 m)
Models/cla_*                 their wrecks (tracks slack, gun hanging)
Models/sla_*.6ds             their shadows
Models/DMla_Panzer IIIW.4ds, la_Panzer IIIW_f01_00.5DS, la_Panzer IIIW_f02_00.5DS
                             hit zones and shots of the winter tank; the other two keep the game's
Maps/la_pz3e.bmp             hull (2048); t: turret (2048); m: wheels and small things (2048); l: the far levels; k, h: the tracks, the solid belt and its bars and horns
                             the same with af for the desert and w for the winter
Maps/cla_pz3e*.bmp           the wrecks; k and h, their tracks, are shared
Test_Range                   Africa 5 as a driving range, see below. For testing only.

The first two replace the game's under the same names, so every mission with a Panzer III has them. Views from the seats, armour, guns and driving are the game's.

Why an Ausf. E
    The game's Panzer III has the 3.7 cm KwK 36 behind an inner mantlet and six road wheels. That is the Ausf. E of 1938/39, of which 96 were built.
    So: a drum with three windows across the turret's front, two machine guns beside the gun, the early cupola, sprockets with eight round holes, escape hatches
    in the hull's sides, and none of the air scoops for the brakes that came with the Ausf. F.
    By 1941 most of those in Africa had the 5 cm gun. The desert tank keeps the 3.7 cm one, as the game's shells and hits are made for it.

What changed besides the looks
    The road wheels have the real size (52 cm) and stand where the real ones do, on the right 12 cm further ahead than on the left: they hang on bars across the hull.
    Their places in the model are 35 mm higher, by as much as they are larger, so the tank stands as high as before.
    Between them are the brackets with rubber blocks that stop the wheels' arms, the arms and the shock absorbers of the first and last wheel.
    The machine gun beside the driver is 23 cm further to the right, in its mount in the plate, and its view moved with it.
    The driver looks past the left headlamp, which was in the middle of his slit.
    The exhaust smoke comes from the two pipes below the muffler.
    In a multiplayer game everyone should have the same files.

Placing the winter tank
    python tools/place_vehicle.py actors.bin OUT/actors.bin --car NAME --model "la_Panzer IIIW"
    gives the Panzer III called NAME in a mission this model. Its shells are item 214, the belts of its machine guns 211 (items.dat).

Test_Range
    Missions/AFRICA5 and Scripts/AFRICA5: no enemies, no scripts of the mission. Four tanks side by side on the runway, the team behind them. From left to right:
        Europe
        Africa
        winter
        Africa; a target
    Remove both folders after testing.

The numbers on the turrets are made up.

Built by tools/build_panzer3.py (measures in tools/panzer3_source.py, parts in panzer3_parts.py and panzer3_tracks.py, paint in panzer3_paint.py).
