Carro Armato M13/40: a new Italian tank, for missions to place

Models/la_M13_40.4ds          the medium tank of the Italian army in North Africa, third series, in worn sand over grey-green: 51,200 vertices near, then three coarser levels
Models/cla_M13_40.4ds         its wreck
Models/DMla_M13_40.4ds        its hit zones
Models/sla_M13_40.6ds         its shadow
Models/la_M13_40_f01_00.5DS, la_M13_40_f02_00.5DS
                              the recoil of the bow machine guns and of the gun
Maps/la_m1340.bmp             hull (2048); t: turret and gun; m: wheels and small things; k: the tracks; h: the tracks' edges, with holes; l: the far levels
Maps/la_m1340*_normal.dds, la_m1340*_specular.dds
                              relief and highlights. OpenHD2 shows them with "Normal and specular maps" switched on; without them the tank looks right too
Maps/cla_m1340.bmp, cla_m1340k.bmp
                              the wreck and its tracks
Test_Range                    Africa 1 with this tank, see below. For testing only.

Nothing of the game is replaced: this tank stands only where a mission places it. It needs no tables. In a multiplayer game everyone needs the same files.

The guns
    They are those of the game's Panzer III, until the 47 mm gun gets an item of its own: the gun is item 51 with its shells 214, the two Breda 8 mm machine guns in the bow fire together as item 48 with its belts 211.
    So a mission that has a Panzer III can have this tank in its place, with the same ammunition in it.

What the game gets from it
    The rig and the seats are those of the game's Panzer III, moved to where this tank has them: driver (0) on the left, the man at the bow machine guns (1) on the right, gunner (2) and commander (3) in the turret.
    The hit zones are as large as this hull and this turret, and thinner than the Panzer III's: a 3.7 cm gun needs about 6 hits in front and 5 at the side, a 5 cm gun 2 and 1.

Placing one
    python tools/place_vehicle.py actors.bin OUT/actors.bin --car NAME --model la_M13_40 --axles 10 --set mass=14000 power=95 gear3=21.5 centre_z=0.482 inertia_yaw=24000 inertia_roll=17000 inertia_pitch=15000 spring1=79 bump1=5500 rebound1=11000 spring2=79 bump2=5500 rebound2=11000 spring3=79 bump3=5500 rebound3=11000 spring4=79 bump4=5500 rebound4=11000 spring5=79 bump5=5500 rebound5=11000 spring6=79 bump6=5500 rebound6=11000 spring7=79 bump7=5500 rebound7=11000 spring8=79 bump8=5500 rebound8=11000
    makes the Panzer III called NAME in a mission this tank, with its weight of 14 tonnes and its weaker engine.

Test_Range
    Missions/AFRICA1 and Scripts/AFRICA1: no enemies, no scripts of the mission. The tank stands before the team.
    Remove both folders after testing.

Insignia
    After tanks in Libya in 1941: a light blue rectangle with two white bars and a white 4 on the turret (second company, second platoon, fourth tank), a white disc on the roof for the airmen, plates of the Royal Army (R.E. in red, black number) before and
    behind. The number 3618 is made up.

Built by tools/build_m1340.py (measures in tools/m1340_source.py, parts in m1340_parts.py and m1340_tracks.py, paint in m1340_paint.py), on top of tools/build_panzer3.py and tools/panzer3j_paint.py.
