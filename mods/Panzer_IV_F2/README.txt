Panzerkampfwagen IV Ausf. F2: a new vehicle, for missions to place (items 367 and 208)

Models/la_Panzer4F2.4ds      spring of 1942: dark grey, the 7.5 cm gun L/43 with the first, round muzzle brake, no plates round it
                             58,200 vertices near, then three coarser levels (from 15, 31 and 62 m)
Models/cla_Panzer4F2.4ds     its wreck (tracks slack, gun hanging)
Models/DMla_Panzer4F2.4ds    its hit zones
Models/sla_Panzer4F2.6ds     its shadow
Models/la_Panzer4F2_f01_00.5DS, _f02_00.5DS
                             its shots
Maps/la_pz4f2.bmp            hull (2048); t: turret (2048); m: wheels and small things (2048); l: the far levels; k, h: the tracks, the solid belt and its bars and horns
Maps/cla_pz4f2*.bmp          the wreck; k, its tracks
Maps/*_normal.dds, *_specular.dds
                             relief and highlights. OpenHD2 shows them with "Normal and specular maps" switched on.
Tables/items.sav             the game's own table (PatchX01.dta) with item 367, the gun, and 208, its shell: the same as in Panzer_IV_G
Tables/OpenHD2/items.toml    the same for OpenHD2
Text/<language>/TEXTY_KWK40.txt     their names
Test_Range                   Africa 1 as a driving range, see below. For testing only.

The game has no Panzer IV and nothing of it is replaced: a tank of these stands only where a mission places it.

What is different from our Ausf. G (mods/Panzer_IV_G)
    The F2 was the first Panzer IV with the long gun, built from March 1942. From that summer on the same tank was called Ausf. G, and the first of them still looked like this one.
    The muzzle brake is round and has one chamber. The smoke candles are in an armoured box on the rear plate, left of the tow rope; later launchers on the turret took their place.
    The turret has vision ports in both sides and in both halves of its front. Two spare wheels stand in a rack on the left fender, a tool case lies behind on the right one.

The gun
    367, the 7.5 cm KwK 40 L/43 of our Ausf. G, with its shell 208 (a hit of 3600, 300 m/s).
    Without the tables the tank has no gun. In a multiplayer game everyone needs the same.

What the game gets from it
    The rig, the seats and the machine guns are those of our Ausf. G, which has them from the game's Panzer III: eight road wheels on each side, ten axles.
    Hit zones as large as this hull and this turret: 50 mm in front, 30 mm at the sides.

Placing one
    python tools/place_vehicle.py actors.bin OUT/actors.bin --car NAME --model la_Panzer4F2 --axles 10 --set mass=23500 power=300 centre_z=0.51 inertia_yaw=57000 inertia_roll=36000 inertia_pitch=35000 spring1=130 spring2=130 spring3=130 spring4=130 spring5=130 spring6=130 spring7=130 spring8=130
    makes the Panzer III called NAME in a mission this tank. The driving values have to be changed with it (--axles, --set), as for the Ausf. G.
    Its shells are item 208, the belts of its machine guns 211 (items.dat). The game's Panzer III has shells 214 in its place, which this gun cannot load.

Test_Range
    Missions/AFRICA1 and Scripts/AFRICA1: no enemies, no scripts of the mission. One tank on the airfield, the team behind it.
    Remove both folders after testing.

The number 521 is made up.

Built by tools/build_panzer4g.py --tank f2 (measures in tools/panzer4g_source.py, parts in panzer4g_parts.py and panzer4g_tracks.py, paint in panzer4g_paint.py), on top of tools/build_panzer3.py. The gun: tools/add_kwk40.py.
