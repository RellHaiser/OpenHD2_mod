Opel Blitz 3.6-36: a new model for the game's seven lorries

Models/La_OpelE.4ds          Europe: dark grey, plain canvas
Models/la_OpelAfK.4ds        Africa: sand with patches of olive and brown, canvas painted to match
Models/la_opelAfK_duo.4ds    the same, the one of Sabre Squadron's missions
Models/La_OpelAf.4ds         Africa, open: the boards and the empty sockets of the bows
Models/la_OpelFAf.4ds        Africa, with a 2 cm Flak 38 on a flat bed
Models/La_OpelWin.4ds        winter: worn whitewash over the grey, snow on the canvas
Models/La_OpelWDuo.4ds       the same, the one of Sabre Squadron's missions
                             about 48,800 vertices near, with canvas 76,500 (its laced rope alone has 17,300), with the gun 69,700 (the gun has 18,000), then three coarser levels (from 17, 38 and 75 m)
Models/cla_*                 their wrecks: roof sunk in, panes and canvas burnt, the bows still standing
Models/sla_*.6ds             their shadows
Models/la_opelFAf_f02_00.5DS the gun's shot
Maps/la_opel36eb.bmp         cab, bonnet and wings (2048); c: bed and canvas (2048); m: inside, wheels, frame and engine (2048); l: the far levels (2048)
                             the same with d for the desert and w for the winter
Maps/cla_opel36*.bmp         the wrecks
Maps/la_opel36*_normal.dds, _specular.dds
                             normal and specular maps of the near level (cab, bed and canvas, inside and wheels), for OpenHD2 with "Normal and specular maps" on
Maps/la_flak38*, cla_flak38*.bmp
                             the gun's, the same files as in mods/Flak38, with its normal and specular maps
Test_Range                   Africa 5 with one of each, see below. For testing only.

The game's own and unchanged: places of wheels, seats, doors and steering wheel, the driving, the hit zones (DMla_opel*).
What is changed besides the looks
    The headlamps' light and the exhaust's smoke moved with the lamps and the pipe.
    The gun is our Flak 38 of mods/Flak38: its gunner sits at the left of the gun and looks through its sight. Gun (item 46), shells and the limits of its swing are the game's.
    On the desert lorries with canvas the front and rear wings now dent. The game's have a misspelt word there ("[DEFORM WING[").
    All seven throw a shadow that fits. In the game's archives only one of them has one.
In a multiplayer game everyone should have the same files.

Test_Range
    Missions/AFRICA5 and Scripts/AFRICA5: no enemies, no scripts of the mission. Seven lorries side by side on the runway, the team behind them. From left to right:
        Europe
        Africa
        Africa, the one of Sabre Squadron
        Africa, open
        winter
        winter, the one of Sabre Squadron
        Africa, with the Flak 38
    Remove both folders after testing.

Insignia, each where a reference has it:
    Africa              the Africa Corps' palm with the swastika on both doors, on a patch of the old grey that was left free when the lorry was painted sand: so a profile shows an
                        Opel Blitz of Flak Regiment 33, Africa 1942 (truck-encyclopedia.com), and three others have the palm in the same place. The red triangle of the 15th Panzer
                        Division is beside the tactical sign on the left front wing and the tailgate.
    Europe, winter      the yellow sign of the 3rd Panzer Division, 10 to 12 cm high, beside the tactical sign on the left front wing and the tailgate, as an order of November 1940
                        for the armoured divisions wants it (panzerworld.com). The crosses are the game's: lorries seldom had any.
They are historical markings on historical vehicles. The tactical sign, a box on two wheels, is the one of a motorised supply column.

The numbers on the plates are made up. The badge says "OPEL BLITZ" as the real one did.

Built by tools/build_opel.py (curves in tools/opel_source.py, parts in opel_parts.py, paint in opel_paint.py, the gun in opel_flak.py), on top of tools/build_jeep.py.
