VW Type 82 "Kübelwagen": a new model for the game's six cars

Models/la_kubelEv.4ds        Europe: dark grey, top and side windows up
Models/la_kubelAf.4ds        Africa: sand with patches of olive and brown, top up
Models/la_kubelW.4ds         winter: worn whitewash over the grey, snow on the top
Models/la_kubelEvbez.4ds     Europe, top folded and strapped down behind the rear seat
Models/la_kubelAfbez.4ds     Africa, top folded
Models/la_Kubel_rus.4ds      captured by the Red Army: grey with red stars, top folded
                             about 52,300 vertices near with the top up, 49,500 with it folded, then three coarser levels (from 13, 28 and 55 m)
Models/cla_*                 their wrecks: tyres and paint burnt, canvas and panes gone, the bare hoops standing
Models/sla_*.6ds             their shadows
Maps/la_kb82eb.bmp           body, doors and wings (2048); c: canvas, seats and luggage (2048); m: inside, wheels, axles and engine (2048); l: the far levels (2048)
                             the same with d for Africa, w for the winter and r for the Russian one (it has the grey one's c and m)
Maps/cla_kb82*.bmp           the wrecks
Maps/la_kb82*_normal.dds, _specular.dds
                             normal and specular maps of the near level (body, canvas, inside and wheels), for OpenHD2 with "Normal and specular maps" on
Test_Range                   Africa 5 with one of each, see below. For testing only.

The game's own and unchanged: places of wheels, seats, doors and steering wheel, the driving, the hit zones (DMla_kubel*).
What is changed besides the looks
    The headlamps' light and the exhaust's smoke moved with the lamps and the pipe. (The game never switches the headlamps of any car on; the places are right for the day something does.)
    The doors of the open cars turn about their hinges. The game's turn about a point beside them.
    The door windows of the grey and the desert car have plain glass like the windscreen's: the frame is modelled and no longer painted on the pane.
In a multiplayer game everyone should have the same files.

Test_Range
    Missions/AFRICA5 and Scripts/AFRICA5: no enemies, no scripts of the mission. Six cars side by side on the runway, the team behind them. From left to right:
        Europe
        Africa
        winter
        Europe, open
        Africa, open
        the Russian one
    Remove both folders after testing.

Insignia, each where a surviving car has it:
    Africa              the Africa Corps' palm with the swastika on both front doors and on the engine's lid, the red triangle of the 15th Panzer Division and the white sign of
                        motorised artillery with the battery's number 4, after the car from Bardia in the Australian War Memorial (REL/12478.001). It has no cross.
    Europe, winter      the yellow sign of the 3rd Panzer Division on the right front wing and the lid, the rhomboid of a tank regiment on the left wing, after a car of 1944
                        once in the Patton Museum. The crosses on doors and lid are the game's: cars without armour seldom had any.
    the Russian one     red stars, as in the game
They are historical markings on historical vehicles.

The numbers on the plates are made up.

Built by tools/build_kuebel.py (curves in tools/kuebel_source.py, parts in kuebel_parts.py, paint in kuebel_paint.py), on top of tools/build_opel.py and tools/build_jeep.py.
