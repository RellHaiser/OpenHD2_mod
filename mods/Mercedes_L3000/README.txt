Mercedes-Benz L 3000: a new vehicle, for missions to place

Models/la_MercL3000.4ds      the three-tonner of the Wehrmacht, grey, with a closed cab and an open bed of boards, after the lorry of the first Hidden & Dangerous: about 49,400 vertices near, then three coarser levels (from 17, 38 and 75 m)
Models/cla_MercL3000.4ds     its wreck: dented and burnt, without panes
Models/DMla_MercL3000.4ds    its hit zones
Models/sla_MercL3000.6ds     its shadow
Maps/la_ml3000b.bmp          cab, bonnet and wings (2048); c: the bed (2048); m: inside, wheels, frame and engine (2048); l: the far levels (2048)
Maps/la_ml3000?_normal.dds, la_ml3000?_specular.dds
                             for the first three: relief and highlights. OpenHD2 shows them with "Normal and specular maps" switched on; without them the lorry looks right too
Maps/cla_ml3000.bmp          the wreck
Test_Range                   Africa 1 with this lorry, see below. For testing only.

Nothing of the game is replaced: this lorry stands only where a mission places it. It needs no tables. In a multiplayer game everyone needs the same files.

What the game gets from it
    The rig is that of the game's open Opel Blitz (La_OpelAf), with the wheels, doors, lamps, seats and eyes moved to where this lorry has them.
    The hit zones are made as large as this cab, bonnet and bed.

Placing one
    python tools/place_vehicle.py actors.bin OUT/actors.bin --car NAME --model la_MercL3000 --set mass=4700 power=115 brake=4700 inertia_yaw=9200 inertia_roll=7000 inertia_pitch=8600 spring0=138 bump0=5800 rebound0=8100 spring1=120 bump1=5900 rebound1=8300
    makes the Opel called NAME in a mission this lorry. It is heavier than the Opel, and the springs go with the weight.

Test_Range
    Missions/AFRICA1 and Scripts/AFRICA1: no enemies, no scripts of the mission. The lorry stands before the team.
    Remove both folders after testing.

The number WH-472 318 is made up.

Built by tools/build_l3000.py (curves in tools/l3000_source.py, parts in l3000_parts.py, paint in l3000_paint.py), on top of tools/build_bedford.py, tools/build_opel.py and tools/build_jeep.py.
