Opel Admiral of 1937: a new vehicle, for missions to place

Models/la_OpelAdmir.4ds      the black staff car of the first Hidden & Dangerous, a four-door saloon with a flag on each front wing: about 39,950 vertices near, then three coarser levels (from 14, 28 and 55 m)
Models/cla_OpelAdmir.4ds     its wreck: buckled and burnt, without panes
Models/DMla_OpelAdmir.4ds    its hit zones
Models/sla_OpelAdmir.6ds     its shadow
Maps/la_opeladmb.bmp         body, wings, number plates and flags (2048); i: the cabin (2048); m: chrome, wheels and what lies below (2048); l: the far levels (2048)
Maps/la_opeladm?_normal.dds, la_opeladm?_specular.dds
                             for the first three: relief and highlights. OpenHD2 shows them with "Normal and specular maps" switched on; without them the car looks right too
Maps/cla_opeladm.bmp         the wreck
Test_Range                   Africa 1 with this car, see below. For testing only.

Nothing of the game is replaced: this car stands only where a mission places it. It needs no tables. In a multiplayer game everyone needs the same files.

What the game gets from it
    The rig is that of the game's Citroen 11 (la_citroen of Patch.dta), with the wheels, doors, lamps, seats and eyes moved to where this car has them: four seats.
    The hit zones are made as large as this body and bonnet. The two headlamps hang below PROJECTOR00, so that they throw a beam in OpenHD2.

Placing one
    python tools/place_vehicle.py actors.bin OUT/actors.bin --car NAME --model la_OpelAdmir --set mass=1605 power=75 brake=1350 inertia_yaw=5300 inertia_roll=2600 inertia_pitch=4700 centre_z=0.55 gear0=18 gear1=17 gear2=10 gear3=6.4 gear4=4.6 spring0=58 bump0=2900 rebound0=5100 spring1=58 bump1=2900 rebound1=5100
    makes the Citroen called NAME in a mission this car. For another vehicle add --like BURGUNDY2/actors.bin:la_citroen. It is heavier than the Citroen and faster, about 125 km/h.

Test_Range
    Missions/AFRICA1 and Scripts/AFRICA1: no enemies, no scripts of the mission. The car stands before the team.
    Remove both folders after testing.

The number WH-27 518 is made up. The flags show the swastika, as those of such cars did.

Built by tools/build_admiral.py (curves in tools/admiral_source.py, parts in admiral_parts.py and admiral_inside.py, paint in admiral_paint.py), on top of tools/build_citroen.py's steps, tools/build_bedford.py, tools/build_opel.py and tools/build_jeep.py.
