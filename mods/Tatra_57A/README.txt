Tatra 57 A roadster: a new model for the game's own la_tatra_c, a civilian car

Models/la_tatra_c.4ds        the light blue open two-seater with its rumble seat open: about 39,950 vertices near, then three coarser levels (from 14, 28 and 55 m)
Models/cla_tatra_c.4ds       its wreck: buckled and burnt, without glass and hood
Models/DMla_tatra_c.4ds      its hit zones
Models/sla_tatra_c.6ds       its shadow
Maps/la_tatra57b.bmp         body, wings, number plates and lamps (2048); i: the cabin, seats and hood (2048); m: chrome, wheels and what lies below (2048); l: the far levels (2048)
Maps/la_tatra57?_normal.dds, la_tatra57?_specular.dds
                             for the first three: relief and highlights. OpenHD2 shows them with "Normal and specular maps" switched on; without them the car looks right too
Maps/cla_tatra57.bmp         the wreck
Test_Range                   Africa 1 with this car, see below. For testing only.

The game has this car in its data, but no mission uses it. These files take the place of its model, wreck and hit zones; its textures stay. It needs no tables. In a multiplayer
game everyone needs the same files.

What is different from the game's model
    The shape and the measures are those of the real car (wheelbase 2.55 m, 1.30 m high), so wheels, seats, steering wheel, lamps, doors and boxes stand a little elsewhere. It has the
    folded hood behind the seats and the spare wheel in its tail, which the game's model leaves out. The number FL - 306 452 is the game's. Three seats: two in front (the driver on the right) and the rumble seat.
    In the hit zones the two front seats were swapped: a shot at one man hit the other. The fire's effects have the names that the later vehicles use.
    The game's car has no .6ds shadow.

Placing one
    python tools/place_vehicle.py actors.bin OUT/actors.bin --car NAME --model la_tatra_c --like BURGUNDY2/actors.bin:la_citroen --set mass=900 power=25 top_rpm=4000 limit_rpm=4400 brake=750 tank=30 inertia_yaw=2000 inertia_roll=950 inertia_pitch=1700 gear0=27 gear1=27 gear2=15 gear3=9.2 gear4=5.7 spring0=33 bump0=1650 rebound0=2900 spring1=33 bump1=1650 rebound1=2900
    gives the vehicle called NAME in a mission this model and the values of a small, slow car: about 90 km/h.

Test_Range
    Missions/AFRICA1 and Scripts/AFRICA1: no enemies, no scripts of the mission. The car stands before the team.
    Remove both folders after testing.

Built by tools/build_tatra.py (curves in tools/tatra_source.py, parts in tatra_parts.py and tatra_inside.py, paint in tatra_paint.py), on top of the Citroen's curves and seats, tools/build_chariot.py, tools/build_bedford.py, tools/build_opel.py and tools/build_jeep.py.
