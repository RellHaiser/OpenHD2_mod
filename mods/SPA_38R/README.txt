FIAT-SPA 38R with the 20 mm Breda 20/65: a new vehicle, for missions to place

Models/la_Spa38Breda.4ds      the Italian lorry in worn sand, with the Breda Mod. 35 on its bed (Autocannone da 20/65 su FIAT-SPA 38R): about 40,100 vertices near and 15,100 for the gun, then three coarser levels (from 17, 38 and 75 m)
Models/cla_Spa38Breda.4ds     its wreck: dented and burnt, without panes
Models/DMla_Spa38Breda.4ds    its hit zones
Models/sla_Spa38Breda.6ds     its shadow
Models/la_Spa38Breda_f02_00.5DS
                              the gun's recoil
Maps/la_spa38bb.bmp           cab, bonnet and wings (2048); c: the bed (2048); m: inside, wheels and frame (2048); g: the gun (2048); l: the far levels (2048)
Maps/la_spa38b?_normal.dds, la_spa38b?_specular.dds
                              for the first four: relief and highlights. OpenHD2 shows them with "Normal and specular maps" switched on; without them the lorry looks right too
Maps/la_spa38r.bmp, la_spa38ro.bmp
                              the lines in the gunner's sight
Maps/cla_spa38.bmp            the wreck
Test_Range                    Africa 1 with this lorry, see below. For testing only.

Nothing of the game is replaced: this lorry stands only where a mission places it. It needs no tables. In a multiplayer game everyone needs the same files.

The gun
    It is the game's item 46, the 2 cm Flak 38, until the Breda gets an item of its own: 20 rounds a magazine (item 209) and the Flak's sound.

What the game gets from it
    The rig is that of the game's Opel Blitz with the Flak 38 (la_OpelFAf), with the wheels, doors, lamps, seats and eyes moved to where this lorry has them. The driver sits on the right, as in the real one.
    The hit zones are made as large as this cab, bonnet and bed.

Placing one
    python tools/place_vehicle.py actors.bin OUT/actors.bin --car NAME --model la_Spa38Breda
    makes the Opel with the Flak called NAME in a mission this lorry. It keeps the Opel's driving values and the magazines that the mission puts in it.

Test_Range
    Missions/AFRICA1 and Scripts/AFRICA1: no enemies, no scripts of the mission. The lorry stands before the team, in the place of the mission's own Opel with the Flak.
    Remove both folders after testing.

Insignia
    Plates of the Royal Army (R.E. in red, black number) before and behind; the number 57314 is made up. A white disc with a five-pointed star on the tailboard, after a photograph of such a lorry in Libya in 1940; the photograph does not show the star's
    colour. Weight and load on the cab.

Built by tools/build_spa38.py (curves in tools/spa38_source.py, parts in spa38_parts.py, the gun in breda20_parts.py, paint in spa38_paint.py), on top of tools/opel_flak.py, tools/build_bedford.py, tools/build_opel.py and tools/build_jeep.py.
