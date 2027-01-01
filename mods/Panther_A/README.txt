Panzerkampfwagen V "Panther" Ausf. A: a new model for the game's Panther

Models/la_panther.4ds        dark yellow under olive green and red-brown, Zimmerit in small squares, number 985
                             about 87,500 vertices near (10,800 of them in the tracks), then three coarser levels
Models/cla_panther.4ds       its wreck (burnt out, the gun hanging)
Models/DMla_panther.4ds      its hit zones
Models/sla_panther.6ds       its shadow
Models/la_panther_f01_00.5DS, la_panther_f02_00.5DS
                             its shots
Maps/la_panta.bmp            hull (2048); t: turret (2048); m: wheels, spare links and small things (2048); l: the far levels; k, h: the tracks, the solid belt and its bars and horns
Maps/cla_panta.bmp           the wreck; k and h: its tracks
Maps/la_panta*_normal.dds, la_panta*_specular.dds
                             relief and highlights for hull, turret, m and k: the Zimmerit's squares, welds, chips, cast parts, links. OpenHD2 shows them
                             with "Normal and specular maps" switched on; without that the tank looks as before. Models and pictures are the ones of 2026-12-30.
Test_Range                   Africa 5 as a driving range, see below. For testing only.

The game's own and unchanged: the names, the seats, the guns (items 48 and 50), the driving in each mission, and what each hit zone stands.

What is changed besides the looks
    The game's Panther is too wide and too high: 3.80 m and a hull roof at 2.01 m. This one has the real tank's size. The hit zones and the boxes that meet the world are smaller with it.
    It has eight overlapping road wheels of 86 cm on each side, one row in front of the other, and the track lies on their tops.
    The turret, the guns and their sights stand where they do on the real tank: the gun is 23 cm lower, the gunner looks through the sight beside it, the commander over his cupola, the driver through
    his flap in the glacis.
    The exhausts are where the real ones are. The game's swastika on the turret's roof is gone.
In a multiplayer game everyone should have the same files.

Test_Range
    Missions/AFRICA5 and Scripts/AFRICA5: no enemies, no scripts of the mission. Four tanks side by side on the runway, the team behind them. From left to right:
        Panther, driving as in Czech 6 and Normandy 4
        Panther, with the lighter driving of Alps 3
        Sherman, as a target
        Panther, driving as in Czech 6; also a target
    Remove both folders after testing.

The numbers on the tank are the game's.

Built by tools/build_panther.py (measures in tools/panther_source.py, parts in panther_parts.py, tracks in panther_tracks.py, paint in panther_paint.py), on top of tools/build_panzer3.py.
