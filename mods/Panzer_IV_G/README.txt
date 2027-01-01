Panzerkampfwagen IV Ausf. G: four new vehicles, for missions to place (items 367, 368 and 208)

Models/la_Panzer4G_E.4ds     Europe, 1942: dark grey, the 7.5 cm gun L/43
Models/la_Panzer4G_A.4ds     Africa, 1942: sand, L/43 with the first, round muzzle brake, spare track across the nose, jerry cans, the big fire extinguisher's bottle
Models/la_Panzer4G_W.4ds     Russia, the winter of 1942: worn whitewash over the grey, L/43, smoke launchers on the turret, spare track across the nose
Models/la_Panzer4G_S.4ds     1943: dark yellow with green and brown, the longer gun L/48, plates round hull and turret, the later cupola lid in one piece
                             58,900 to 59,700 vertices near (3,000 of them what the crew sees from inside), then three coarser levels (from 15, 31 and 62 m)
Models/cla_*                 their wrecks (tracks slack, gun hanging)
Models/DMla_*                their hit zones
Models/sla_*.6ds             their shadows
Models/*_f01_00.5DS, *_f02_00.5DS
                             their shots
Maps/la_pz4ge.bmp            hull (2048); t: turret (2048); m: wheels and small things (2048); l: the far levels; k, h: the tracks, the solid belt and its bars and horns
                             the same with ga for the desert, gw for the winter and gs for the one with plates
Maps/cla_pz4g*.bmp           the wrecks; k and h, their tracks, are shared
Maps/la_pz4g*_normal.dds, la_pz4g*_specular.dds
                             relief and highlights for hull, turret, m and k: the fenders' tread, joints, gratings, chips, links. OpenHD2 shows them
                             with "Normal and specular maps" switched on; without that the tanks look as before. Models and pictures are the ones of 2026-12-29.
Tables/items.sav             the game's own table (PatchX01.dta) with items 367 and 368, the guns, and 208, their shell
Tables/OpenHD2/items.toml    the same for OpenHD2
Text/<language>/TEXTY_KWK40.txt     their names
Test_Range                   Africa 5 as a driving range, see below. For testing only.

The game has no Panzer IV and nothing of it is replaced: a tank of these stands only where a mission places it.
Other mods have a "la_Panzer IV" of their own; this is another model with other names, and both can be in the same game.

The guns
    367  7.5 cm KwK 40 L/43, on the grey, the desert and the winter tank    a hit of 3600, 300 m/s
    368  7.5 cm KwK 40 L/48, on the one with plates                         a hit of 3700, 300 m/s
    208  the shell of both
    They are the game's tank gun (item 51) with a hit and a speed of their own. Sounds, flash, blast and the 5.5 seconds between two shots are the same.
    To compare: the Panzer III Ausf. J's 5 cm guns hit with 3250 and 3400, the PaK 40 with 3750, the Tiger with 4000.
    Without the tables the tanks have no gun: take the ones here, or put the three items into the ones you have (tools/add_kwk40.py for an items.sav). In a multiplayer game everyone needs the same.

What the game gets from it
    The rig, the seats and the machine guns are those of the game's Panzer III, moved to this tank's places, with two axles more: eight road wheels on each side.
    Hit zones as large as this hull and this turret. Before the hull stand 50 mm on the grey and the desert tank and 80 mm on the other two, before the turret 50 mm, at the sides 30 mm; the plates round the last one
    are only seen, they stop nothing.
    In a multiplayer game everyone should have the same files.

Placing one
    python tools/place_vehicle.py actors.bin OUT/actors.bin --car NAME --model la_Panzer4G_A --axles 10 --set mass=23500 power=300 centre_z=0.51 inertia_yaw=57000 inertia_roll=36000 inertia_pitch=35000 spring1=130 spring2=130 spring3=130 spring4=130 spring5=130 spring6=130 spring7=130 spring8=130
    makes the Panzer III called NAME in a mission this tank. The driving values have to be changed with it (--axles, --set): the game's Panzer III has two axles less, and with its values the last wheels do not give.
    Its shells are item 208, the belts of its machine guns 211 (items.dat). The game's Panzer III has shells 214 in its place, which this gun cannot load.

Test_Range
    Missions/AFRICA5 and Scripts/AFRICA5: no enemies, no scripts of the mission. Four tanks side by side on the runway, the team behind them. From left to right:
        Europe
        Africa
        winter
        the last one, with plates
    Remove both folders after testing.

The numbers on the turrets are made up.

Built by tools/build_panzer4g.py (measures in tools/panzer4g_source.py, parts in panzer4g_parts.py and panzer4g_tracks.py, paint in panzer4g_paint.py), on top of tools/build_panzer3.py. The guns: tools/add_kwk40.py.
